#!/usr/bin/env python3
"""Independent verifier for T-2473 (S744A Azores 2017 transfer of T-2472).

Zero shared code with score.py; uses bisect + pure Python train extraction and
scipy.optimize.minimize (L-BFGS-B) to verify SHA-256, counts, LODO LL/dLL, and
model-free delta_accel to < 1e-6.
"""

from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize

EXPECTED_SHA256 = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"
KIN = ["depth_last", "vspeed_mean", "pitch_mean", "ln_dur"]
ENV = ["bottom_dist_mean", "echo_frac"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def extract_trains(path: Path) -> list[dict]:
    w = loadmat(path, squeeze_me=True, struct_as_record=False)["whale"]
    out = []
    for k in range(len(w)):
        dv = int(w[k].dive_no)
        rt = w[k].CLreg
        rz = w[k].CLreg_depth
        if not hasattr(rt, "__len__") or not hasattr(rz, "__len__") or len(rt) < 10:
            continue
        td = [float(x) for x in rt]
        zd = [float(x) for x in rz]
        tc = [float(x) for x in np.atleast_1d(w[k].CLclean)]
        pc = [float(x) for x in np.atleast_1d(w[k].pitch_per_click)]
        bc = [float(x) for x in np.atleast_1d(w[k].bottom_dist)]
        ec = [float(x) for x in np.atleast_1d(w[k].echo_per_click)]
        bs = [float(x) for x in np.atleast_1d(w[k].buzz_start) if math.isfinite(float(x))]

        p_reg, b_reg, e_reg = [], [], []
        for t in td:
            pos = bisect.bisect_left(tc, t)
            cand = []
            if pos < len(tc):
                cand.append((abs(tc[pos] - t), pos))
            if pos > 0:
                cand.append((abs(tc[pos - 1] - t), pos - 1))
            err, idx = min(cand)
            if err <= 0.01:
                p_reg.append(pc[idx] if len(pc) == len(tc) else float("nan"))
                b_reg.append(bc[idx] if len(bc) == len(tc) else float("nan"))
                e_reg.append(ec[idx] if len(ec) == len(tc) else float("nan"))
            else:
                p_reg.append(float("nan"))
                b_reg.append(float("nan"))
                e_reg.append(float("nan"))

        start = 0
        for i in range(len(td) - 1):
            t0, t1 = td[i], td[i + 1]
            has_buzz = any(t0 <= b <= t1 for b in bs)
            if has_buzz or (t1 - t0 > 2.50):
                end = i + 1
                if end - start >= 5:
                    icis = [td[j + 1] - td[j] for j in range(start, end - 1)]
                    ici_f = icis[0]
                    ici_m = statistics.median(icis)
                    dur = td[end - 1] - td[start]
                    ps = [x for x in p_reg[start:end] if math.isfinite(x)]
                    if dur > 0.0 and 0.20 <= ici_f <= 2.50 and 0.20 <= ici_m <= 2.50 and ps:
                        bs_seg = [x for x in b_reg[start:end] if math.isfinite(x)]
                        es_seg = e_reg[start:end]
                        out.append(
                            {
                                "dive": dv,
                                "depth_last": zd[end - 1],
                                "vspeed_mean": (zd[end - 1] - zd[start]) / dur,
                                "pitch_mean": sum(ps) / len(ps),
                                "ln_dur": math.log(dur),
                                "ln_ici_med": math.log(ici_m),
                                "ln_accel": math.log(ici_f) - math.log(ici_m),
                                "bottom_dist_mean": (sum(bs_seg) / len(bs_seg)) if bs_seg else None,
                                "echo_frac": sum(1 for x in es_seg if math.isfinite(x) and x > 0.0) / len(es_seg),
                                "y": 1.0 if has_buzz else 0.0,
                            }
                        )
                start = i + 1
    return out


def fit_lbfgs(X: np.ndarray, y: np.ndarray, lam: float = 1.0) -> np.ndarray:
    n, p = X.shape
    Xb = np.column_stack([np.ones(n), X])

    def fg(w: np.ndarray):
        z = Xb @ w
        loss = np.sum(np.logaddexp(0.0, z) - y * z) + 0.5 * lam * np.sum(w[1:] ** 2)
        pr = 1.0 / (1.0 + np.exp(-np.clip(z, -40.0, 40.0)))
        g = Xb.T @ (pr - y)
        g[1:] += lam * w[1:]
        return float(loss), g

    res = minimize(fg, np.zeros(p + 1), jac=True, method="L-BFGS-B", options={"ftol": 1e-12, "gtol": 1e-9})
    assert res.success or float(np.max(np.abs(res.jac))) < 1e-7, f"L-BFGS-B failed: {res.message}"
    return res.x


def lodo(rows: list[dict], bcols: list[str], fcols: list[str]):
    sub = [r for r in rows if all(r[c] is not None and math.isfinite(r[c]) for c in fcols)]
    by_d = defaultdict(list)
    for r in sub:
        by_d[r["dive"]].append(r)
    valid = sorted(d for d, rs in by_d.items() if any(x["y"] == 1.0 for x in rs) and any(x["y"] == 0.0 for x in rs))
    sub = [r for r in sub if r["dive"] in valid]

    ll0s, ll1s = [], []
    for dv in valid:
        tr = [r for r in sub if r["dive"] != dv]
        te = [r for r in sub if r["dive"] == dv]
        ytr = np.array([r["y"] for r in tr], dtype=float)
        yte = np.array([r["y"] for r in te], dtype=float)

        def run(cols):
            Xtr = np.array([[r[c] for c in cols] for r in tr], dtype=float)
            Xte = np.array([[r[c] for c in cols] for r in te], dtype=float)
            mu = Xtr.mean(axis=0)
            sd = np.where(Xtr.std(axis=0) == 0.0, 1.0, Xtr.std(axis=0))
            w = fit_lbfgs((Xtr - mu) / sd, ytr, 1.0)
            z = np.column_stack([np.ones(len(Xte)), (Xte - mu) / sd]) @ w
            pr = np.clip(1.0 / (1.0 + np.exp(-np.clip(z, -40.0, 40.0))), 1e-15, 1.0 - 1e-15)
            return float(-np.mean(yte * np.log(pr) + (1.0 - yte) * np.log(1.0 - pr)))

        ll0s.append(run(bcols))
        ll1s.append(run(fcols))
    m0 = sum(ll0s) / len(ll0s)
    m1 = sum(ll1s) / len(ll1s)
    return len(valid), len(sub), m0, m1, m0 - m1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    pri = json.loads(args.primary_json.read_text(encoding="utf-8"))
    p = args.data_dir / "sw17_196a_data.mat"
    assert sha256(p) == EXPECTED_SHA256, "S744A SHA-256 mismatch"

    rows = extract_trains(p)
    assert len(rows) == pri["counts"]["n_trains_all"]
    assert int(sum(r["y"] for r in rows)) == pri["counts"]["n_buzz_all"]

    max_diff = 0.0
    for name, bcols, fcols in [
        ("primary1_kin_plus_accel", KIN, KIN + ["ln_accel"]),
        ("primary2_kin_env_plus_accel", KIN + ENV, KIN + ENV + ["ln_accel"]),
        ("ref_kin_plus_pace", KIN, KIN + ["ln_ici_med"]),
    ]:
        nd, nt, m0, m1, dll = lodo(rows, bcols, fcols)
        pr = pri[name]
        assert nd == pr["n_dives"] and nt == pr["n_trains"]
        for a, b in [(m0, pr["equal_dive_ll_base"]), (m1, pr["equal_dive_ll_full"]), (dll, pr["equal_dive_dll"])]:
            d = abs(a - b)
            max_diff = max(max_diff, d)
            assert d < 1e-6, f"{name} diff {d} >= 1e-6"

    # Model-free delta_accel check
    by_d = defaultdict(list)
    for r in rows:
        by_d[r["dive"]].append(r)
    diffs = []
    for dv in sorted(by_d):
        b = [r["ln_accel"] for r in by_d[dv] if r["y"] == 1.0]
        rc = [r["ln_accel"] for r in by_d[dv] if r["y"] == 0.0]
        if b and rc:
            diffs.append(sum(b) / len(b) - sum(rc) / len(rc))
    d_mean = sum(diffs) / len(diffs)
    max_diff = max(max_diff, abs(d_mean - pri["secondary_model_free_delta_accel"]["mean_delta"]))
    assert max_diff < 1e-6

    print(f"INDEPENDENT_CHECK PASS (max_abs_diff={max_diff:.3e} < 1e-6 across all 4 checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
