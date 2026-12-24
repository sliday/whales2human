#!/usr/bin/env python3
"""Independent verifier for T-2472 (S299R search-to-buzz LODO forecast).

Zero shared code with score.py; parses S299R with pure Python csv and fits L2
logistic regression via scipy.optimize.minimize (L-BFGS-B), verifying SHA-256,
counts, and all LODO LL / dLL values to < 1e-6.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

EXPECTED_SHA256 = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
KIN = ["depth_last", "vspeed_mean", "pitch_mean", "odba_rms", "fluken", "ln_dur"]
AC = ["ln_ici_med", "ln_accel", "zpeak0"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


SONAR_TYPES = {"CAS", "HPS", "MPS"}


def load_rows(path: Path) -> list[dict]:
    # First pass: find earliest active sonar exposure (CAS, HPS, MPS) per tag
    first_sonar: dict[str, float] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("ExposureType") or "").strip() in SONAR_TYPES:
                ind = (r.get("ind") or "").strip()
                try:
                    s = float(r["sfromtot"])
                except (ValueError, KeyError):
                    continue
                if math.isfinite(s) and (ind not in first_sonar or s < first_sonar[ind]):
                    first_sonar[ind] = s

    out = []
    req = ["depth_last", "vspeed_mean", "pitch_mean", "odba_rms", "fluken", "duration", "ICI_med", "ICI_first", "zpeak0"]
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if (r.get("ExposureType") or "").strip() != "BP":
                continue
            ind = (r.get("ind") or "").strip()
            try:
                s = float(r["sfromtot"])
            except (ValueError, KeyError):
                continue
            if not math.isfinite(s) or s >= first_sonar.get(ind, float("inf")):
                continue
            if (r.get("label") or "").strip() != "RC":
                continue
            nl = (r.get("nextLabel") or "").strip()
            if nl not in ("BUZZ", "RC"):
                continue
            vals = {}
            ok = True
            for c in req:
                try:
                    v = float(r[c])
                except (ValueError, KeyError):
                    ok = False
                    break
                if not math.isfinite(v):
                    ok = False
                    break
                vals[c] = v
            if not ok:
                continue
            if not (0.20 <= vals["ICI_med"] <= 2.50 and 0.20 <= vals["ICI_first"] <= 2.50 and vals["duration"] > 0.0):
                continue
            vals["ln_dur"] = math.log(vals["duration"])
            vals["ln_ici_med"] = math.log(vals["ICI_med"])
            vals["ln_accel"] = math.log(vals["ICI_first"]) - vals["ln_ici_med"]
            vals["y"] = 1.0 if nl == "BUZZ" else 0.0
            vals["cluster"] = ind.rstrip("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
            out.append(vals)
    return out


def fit_lbfgs(X: np.ndarray, y: np.ndarray, lam: float = 1.0) -> np.ndarray:
    n, p = X.shape
    Xb = np.column_stack([np.ones(n), X])

    def obj_grad(w: np.ndarray):
        z = Xb @ w
        # stable log(1 + exp(z))
        loss = np.sum(np.logaddexp(0.0, z) - y * z) + 0.5 * lam * np.sum(w[1:] ** 2)
        pr = 1.0 / (1.0 + np.exp(-np.clip(z, -40.0, 40.0)))
        g = Xb.T @ (pr - y)
        g[1:] += lam * w[1:]
        return float(loss), g

    res = minimize(obj_grad, np.zeros(p + 1), jac=True, method="L-BFGS-B", options={"ftol": 1e-14, "gtol": 1e-10})
    assert res.success, f"L-BFGS-B failed: {res.message}"
    return res.x


def eval_lodo(rows: list[dict], base_cols: list[str], full_cols: list[str]) -> tuple[float, float, float]:
    clusters = sorted({r["cluster"] for r in rows})
    ll0s, ll1s = [], []
    for cl in clusters:
        tr = [r for r in rows if r["cluster"] != cl]
        te = [r for r in rows if r["cluster"] == cl]
        y_tr = np.array([r["y"] for r in tr], dtype=float)
        y_te = np.array([r["y"] for r in te], dtype=float)

        def run(cols):
            Xtr = np.array([[r[c] for c in cols] for r in tr], dtype=float)
            Xte = np.array([[r[c] for c in cols] for r in te], dtype=float)
            mu = Xtr.mean(axis=0)
            sd = Xtr.std(axis=0)
            sd = np.where(sd == 0.0, 1.0, sd)
            w = fit_lbfgs((Xtr - mu) / sd, y_tr, 1.0)
            z = np.column_stack([np.ones(len(Xte)), (Xte - mu) / sd]) @ w
            pr = np.clip(1.0 / (1.0 + np.exp(-np.clip(z, -40.0, 40.0))), 1e-15, 1.0 - 1e-15)
            return float(-np.mean(y_te * np.log(pr) + (1.0 - y_te) * np.log(1.0 - pr)))

        ll0s.append(run(base_cols))
        ll1s.append(run(full_cols))
    m0 = sum(ll0s) / len(ll0s)
    m1 = sum(ll1s) / len(ll1s)
    return m0, m1, m0 - m1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    pri = json.loads(args.primary_json.read_text(encoding="utf-8"))
    p = args.data_dir / "s299r_supplement.csv"
    if not p.exists():
        p = args.data_dir / "Supplement_data.csv"
    assert sha256(p) == EXPECTED_SHA256, "S299R SHA-256 mismatch"

    rows = load_rows(p)
    assert len(rows) == pri["counts"]["n_trains"]
    assert int(sum(r["y"] for r in rows)) == pri["counts"]["n_buzz"]

    checks = [
        ("primary_kin_vs_full", KIN, KIN + AC),
        ("guard_timing_only", KIN, KIN + ["ln_ici_med", "ln_accel"]),
        ("ablation_pace_only", KIN, KIN + ["ln_ici_med"]),
        ("ablation_accel_only", KIN, KIN + ["ln_accel"]),
        ("ablation_level_only", KIN, KIN + ["zpeak0"]),
        ("guard_no_duration_timing", KIN[:-1], KIN[:-1] + ["ln_ici_med", "ln_accel"]),
    ]

    max_diff = 0.0
    for name, bcols, fcols in checks:
        m0, m1, dll = eval_lodo(rows, bcols, fcols)
        pr = pri[name]
        for v_chk, v_pri in [(m0, pr["equal_day_ll_base"]), (m1, pr["equal_day_ll_full"]), (dll, pr["equal_day_dll"])]:
            d = abs(v_chk - v_pri)
            max_diff = max(max_diff, d)
            assert d < 1e-6, f"{name} diff {d} >= 1e-6"

    print(f"INDEPENDENT_CHECK PASS (max_abs_diff={max_diff:.3e} < 1e-6 across all 6 LODO models)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
