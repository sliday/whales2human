#!/usr/bin/env python3
"""Does a companion's 30 s foraging pause forecast a paired whale's next pause? (S429C)

Implements experiments/s429c-paired-pause-synchrony/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"

# Exact canonical clocks from experiments/next_click.py::EXACT + known()
EXACT = {
    ("sw14_119a", "sw14_119b"): 1870.17,
    ("sw15_061b", "sw15_061c"): 3833.84,
    ("sw15_078a", "sw15_078b"): 1224.22,
    ("sw15_078a", "sw15_078c"): 2466.84,
    ("sw15_078b", "sw15_078c"): 1242.62,
    ("sw15_078c2", "sw15_078d"): 586.55,
    ("sw15_090a", "sw15_090b"): 1449.72,
    ("sw15_091a", "sw15_091b"): 2011.47,
    ("sw18_140a", "sw18_140b"): 2093.46,
    ("sw19_241a", "sw19_241b"): 4230.11,
    ("sw21_215a", "sw21_215b"): 13570.05,
}
SKIP_078C = 16346.25
BIN_S = 30.0


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def usual_mask(t: np.ndarray) -> np.ndarray:
    g = np.diff(t)
    return (np.r_[9.0, g] > 0.2) & (np.r_[g, 9.0] > 0.2)


def shared_mask(x: np.ndarray, y: np.ndarray, run: int = 4, tol: float = 0.002, near: float = 2.5) -> np.ndarray:
    gx = np.diff(x)
    gy = np.diff(y)
    hit = np.zeros(len(x), dtype=bool)
    if len(gx) < run or len(gy) < run:
        return hit
    i = np.arange(len(gx) - run + 1)
    first = np.searchsorted(y, x[i])
    for step in range(-9, 10):
        j = first + step
        ok = (j >= 0) & (j + run <= len(gy))
        a, b = i[ok], j[ok]
        m = np.abs(x[a] - y[b]) < near
        for q in range(run):
            m &= np.abs(gx[a + q] - gy[b + q]) < tol
        for q in range(run + 1):
            hit[a[m] + q] = True
    return hit


def load_paired_tags(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    needed = set()
    for a, b in EXACT:
        needed.add("sw15_078c" if a == "sw15_078c2" else a)
        needed.add("sw15_078c" if b == "sw15_078c2" else b)

    raw_t: dict[str, list[float]] = {k: [] for k in needed}
    raw_z: dict[str, list[float]] = {k: [] for k in needed}
    with path.open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            p = line.split()
            if len(p) < 4:
                continue
            tag = p[2].strip('"')
            if tag not in raw_t:
                continue
            if p[1] == "NA" or p[3] == "NA":
                continue
            tv = float(p[1])
            zv = float(p[3])
            if math.isfinite(tv) and math.isfinite(zv):
                raw_t[tag].append(tv)
                raw_z[tag].append(zv)

    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for tag in sorted(raw_t):
        t = np.asarray(raw_t[tag], dtype=np.float64)
        z = np.asarray(raw_z[tag], dtype=np.float64)
        order = np.argsort(t, kind="mergesort")
        t = t[order]
        z = z[order]
        # Deduplicate exact duplicate timestamps keeping first
        if len(t) > 1:
            keep = np.r_[True, np.diff(t) > 0.0]
            t, z = t[keep], z[keep]
        out[tag] = (t, z)

    # Split sw15_078c at SKIP_078C as in next_click.py::known()
    tc, zc = out["sw15_078c"]
    m1 = tc <= SKIP_078C
    m2 = tc > SKIP_078C
    out["sw15_078c"] = (tc[m1], zc[m1])
    out["sw15_078c2"] = (tc[m2], zc[m2])
    return out


def compute_bins(t: np.ndarray, z: np.ndarray, t0: float, n_bins: int) -> list[dict]:
    """Compute per-30s-bin pause fraction, pace, depth, vz, click count, and active flag."""
    # Precompute pause intervals (> 2.5 s)
    g = np.diff(t)
    p_idx = np.where(g > 2.5)[0]
    p_starts = t[p_idx]
    p_ends = t[p_idx + 1]

    bins = []
    for k in range(n_bins):
        b0 = t0 + k * BIN_S
        b1 = b0 + BIN_S
        # Pause fraction
        lo_p = int(np.searchsorted(p_ends, b0, side="right"))
        hi_p = int(np.searchsorted(p_starts, b1, side="left"))
        pause_dur = 0.0
        for idx in range(lo_p, hi_p):
            ov = min(b1, float(p_ends[idx])) - max(b0, float(p_starts[idx]))
            if ov > 0.0:
                pause_dur += ov
        pause_frac = pause_dur / BIN_S

        # Clicks inside [b0, b1)
        i0 = int(np.searchsorted(t, b0, side="left"))
        i1 = int(np.searchsorted(t, b1, side="left"))
        n_clk = i1 - i0
        if n_clk >= 1:
            depth_m = float(z[i0:i1].mean())
            if n_clk >= 2:
                dt = float(t[i1 - 1] - t[i0])
                vz = float(z[i1 - 1] - z[i0]) / max(dt, 1.0)
            else:
                vz = 0.0
        else:
            # Linear interpolation of depth at bin midpoint
            mid = 0.5 * (b0 + b1)
            j = int(np.searchsorted(t, mid))
            if 0 < j < len(t):
                frac = (mid - float(t[j - 1])) / float(t[j] - t[j - 1])
                depth_m = float(z[j - 1]) + frac * float(z[j] - z[j - 1])
            elif j == 0:
                depth_m = float(z[0])
            else:
                depth_m = float(z[-1])
            vz = 0.0

        # Valid regular intervals (0.20 < ICI <= 2.50 s) starting in [b0, b1)
        reg_icis = []
        for idx in range(i0, min(i1, len(t) - 1)):
            ici = float(t[idx + 1] - t[idx])
            if 0.20 < ici <= 2.50:
                reg_icis.append(ici)
        n_reg = len(reg_icis)
        pace = float(np.median(np.log(np.asarray(reg_icis, dtype=np.float64)))) if n_reg >= 3 else math.nan

        # Active within +-60 s of [b0, b1]
        a0 = int(np.searchsorted(t, b0 - 60.0, side="left"))
        a1 = int(np.searchsorted(t, b1 + 60.0, side="right"))
        has_near = (a1 - a0) >= 1

        bins.append({
            "pause": pause_frac,
            "pace": pace,
            "n_reg": n_reg,
            "depth_m": depth_m,
            "depth_km": depth_m / 1000.0,
            "vz": vz,
            "has_near": has_near,
        })
    return bins


def build_dataset(tags_data: dict[str, tuple[np.ndarray, np.ndarray]]) -> list[dict]:
    rows = []
    for (tag1, tag2), off in sorted(EXACT.items()):
        t1_raw, z1_raw = tags_data[tag1]
        t2_raw, z2_raw = tags_data[tag2]
        t2_al = t2_raw + off

        # Apply usual() uniformly
        m1 = usual_mask(t1_raw)
        m2 = usual_mask(t2_al)
        t1, z1 = t1_raw[m1], z1_raw[m1]
        t2, z2 = t2_al[m2], z2_raw[m2]

        # Remove exact-run shared clicks
        sh1 = shared_mask(t1, t2, run=4, tol=0.002, near=2.5)
        sh2 = shared_mask(t2, t1, run=4, tol=0.002, near=2.5)
        t1, z1 = t1[~sh1], z1[~sh1]
        t2, z2 = t2[~sh2], z2[~sh2]

        if len(t1) < 10 or len(t2) < 10:
            continue
        t_start = max(float(t1[0]), float(t2[0]))
        t_end = min(float(t1[-1]), float(t2[-1]))
        n_bins = int(math.floor((t_end - t_start) / BIN_S))
        if n_bins < 4:
            continue

        b1 = compute_bins(t1, z1, t_start, n_bins)
        b2 = compute_bins(t2, z2, t_start, n_bins)
        date = tag1[:8]

        for dir_id, (bA, bB) in ((f"{tag1}->{tag2}", (b1, b2)), (f"{tag2}->{tag1}", (b2, b1))):
            for k in range(n_bins - 2):
                a_k, a_k1, a_k2 = bA[k], bA[k + 1], bA[k + 2]
                bk, bk1 = bB[k], bB[k + 1]
                if not (a_k["depth_m"] >= 100.0 and bk["depth_m"] >= 100.0 and bk1["depth_m"] >= 100.0):
                    continue
                if not (a_k1["has_near"] and bk1["has_near"]):
                    continue
                if math.isnan(bk["pace"]):
                    continue
                rows.append({
                    "date": date,
                    "dir_id": dir_id,
                    "k": k,
                    "x0": [bk["pause"], bk["pace"], bk["depth_km"], bk["vz"]],
                    "y": bk1["pause"],
                    "cue_k": a_k["pause"],
                    "cue_k1": a_k1["pause"],
                    "cue_k2": a_k2["pause"],
                    "a_nreg": a_k["n_reg"],
                })
    return rows


def fit_ridge_predict(
    X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = 1.0
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0, ddof=1)
    sd_safe = np.where(sd > 0.0, sd, 1.0)
    Z_tr = (X_tr - mu) / sd_safe
    Z_te = (X_te - mu) / sd_safe
    ym = float(y_tr.mean())
    yc = y_tr - ym
    p = Z_tr.shape[1]
    A = Z_tr.T @ Z_tr + lam * np.eye(p, dtype=np.float64)
    beta = np.linalg.solve(A, Z_tr.T @ yc)
    return ym + Z_te @ beta, beta, sd_safe


def lodo_eval(rows: list[dict], cue_arr: np.ndarray, lam: float = 1.0) -> dict:
    dates = sorted({r["date"] for r in rows})
    X0 = np.asarray([r["x0"] for r in rows], dtype=np.float64)
    X1 = np.column_stack([X0, cue_arr])
    y = np.asarray([r["y"] for r in rows], dtype=np.float64)
    d_arr = np.asarray([r["date"] for r in rows])

    m0s, m1s, dms, rels, betas = [], [], [], [], []
    se0_all, se1_all = [], []
    for dt in dates:
        te = d_arr == dt
        tr = ~te
        p0, _, _ = fit_ridge_predict(X0[tr], y[tr], X0[te], lam=lam)
        p1, b1, sd1 = fit_ridge_predict(X1[tr], y[tr], X1[te], lam=lam)
        se0 = (y[te] - p0) ** 2
        se1 = (y[te] - p1) ** 2
        m0 = float(se0.mean())
        m1 = float(se1.mean())
        dm = m0 - m1
        rg = 100.0 * dm / m0 if m0 > 0.0 else 0.0
        m0s.append(m0)
        m1s.append(m1)
        dms.append(dm)
        rels.append(rg)
        betas.append(float(b1[-1] / sd1[-1]))
        se0_all.append(se0)
        se1_all.append(se1)

    pm0 = float(np.concatenate(se0_all).mean())
    pm1 = float(np.concatenate(se1_all).mean())
    prel = 100.0 * (pm0 - pm1) / pm0 if pm0 > 0.0 else 0.0

    return {
        "n_bins": len(rows),
        "n_dates": len(dates),
        "dates": dates,
        "eq_mse0": float(np.mean(m0s)),
        "eq_mse1": float(np.mean(m1s)),
        "eq_dmse": float(np.mean(dms)),
        "eq_rel_gain": float(np.mean(rels)),
        "pooled_rel_gain": prel,
        "pos_dates": int(sum(1 for d in dms if d > 0.0)),
        "mean_beta_raw": float(np.mean(betas)),
        "date_dmse": dms,
        "date_rel": rels,
    }


def exact_sign_flip(vals: list[float]) -> float:
    c = len(vals)
    obs = abs(sum(vals) / c)
    tot = 1 << c
    cnt = 0
    for mask in range(tot):
        s = 0.0
        for i in range(c):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / c) >= obs - 1e-15:
            cnt += 1
    return cnt / tot


def full_eval(rows: list[dict], cue_key: str, n_shifts: int = 500, seed: int = 20261224) -> dict:
    cue = np.asarray([r[cue_key] for r in rows], dtype=np.float64)
    res = lodo_eval(rows, cue, lam=1.0)
    res["p_date"] = exact_sign_flip(res["date_dmse"])
    rng = np.random.default_rng(seed)
    arr = np.asarray(res["date_rel"], dtype=np.float64)
    idx = rng.integers(0, len(arr), size=(2000, len(arr)))
    lo, hi = np.quantile(arr[idx].mean(axis=1), [0.025, 0.975], method="linear")
    res["ci_lo"] = float(lo)
    res["ci_hi"] = float(hi)

    # 500-shift circular shift within each directed pair
    dir_idxs: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        dir_idxs[r["dir_id"]].append(i)
    groups = [np.asarray(dir_idxs[k], dtype=np.int64) for k in sorted(dir_idxs)]

    rng_s = np.random.default_rng(seed)
    null_g = np.empty(n_shifts, dtype=np.float64)
    for s in range(n_shifts):
        sh = cue.copy()
        for g in groups:
            if len(g) > 1:
                off = int(rng_s.integers(1, len(g)))
                sh[g] = np.roll(cue[g], off)
        null_g[s] = lodo_eval(rows, sh, lam=1.0)["eq_rel_gain"]
    res["p_shift"] = float((1 + np.sum(null_g >= res["eq_rel_gain"] - 1e-15)) / (n_shifts + 1))
    res["shift_mean"] = float(null_g.mean())
    res["shift_sd"] = float(null_g.std(ddof=1))
    return res


def decide_verdict(p_k: dict, p_k1: dict, p_k2: dict) -> str:
    gk = p_k["eq_rel_gain"]
    gk1 = p_k1["eq_rel_gain"]
    gk2 = p_k2["eq_rel_gain"]
    if (
        gk >= 1.0
        and p_k["p_date"] <= 0.02
        and p_k["p_shift"] <= 0.01
        and p_k["pos_dates"] >= 6
        and gk > gk2
        and gk > 0.5 * gk1
    ):
        return "CAUSAL_PAUSE_COUPLING"
    if gk > 0.0 and p_k["p_shift"] <= 0.05 and (gk2 >= gk or gk1 >= 2.0 * gk):
        return "CONFOUNDED_SHARED_STATE"
    if gk <= 0.0 or p_k["p_date"] > 0.05 or p_k["p_shift"] > 0.05:
        return "NOT_SUPPORTED"
    return "INCONCLUSIVE"


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(20261224)
    rows_null = []
    rows_causal = []
    for d in range(8):
        dt = f"sw20_{100+d:03d}"
        n = 150
        a = np.zeros(n)
        b_null = np.zeros(n)
        b_c = np.zeros(n)
        for i in range(1, n):
            a[i] = 0.5 * a[i - 1] + rng.normal(0.0, 0.2)
            b_null[i] = 0.5 * b_null[i - 1] + rng.normal(0.0, 0.2)
            b_c[i] = 0.4 * b_c[i - 1] + 0.45 * a[i - 1] + rng.normal(0.0, 0.2)
        for k in range(n - 2):
            x_n = [float(b_null[k]), -0.4, 0.5, 0.0]
            x_c = [float(b_c[k]), -0.4, 0.5, 0.0]
            rows_null.append({"date": dt, "dir_id": dt, "x0": x_n, "y": float(b_null[k + 1]), "cue_k": float(a[k]), "cue_k1": float(a[k + 1]), "cue_k2": float(a[k + 2])})
            rows_causal.append({"date": dt, "dir_id": dt, "x0": x_c, "y": float(b_c[k + 1]), "cue_k": float(a[k]), "cue_k1": float(a[k + 1]), "cue_k2": float(a[k + 2])})

    rn = full_eval(rows_null, "cue_k", n_shifts=100, seed=101)
    rc = full_eval(rows_causal, "cue_k", n_shifts=100, seed=102)
    rc_f = full_eval(rows_causal, "cue_k2", n_shifts=100, seed=103)
    print(f"  [AR(1) null]    rel={rn['eq_rel_gain']:+.3f}%, p_date={rn['p_date']:.4f}, p_shift={rn['p_shift']:.4f}")
    print(f"  [Planted lag-1] rel(k)={rc['eq_rel_gain']:+.3f}% vs fut(k+2)={rc_f['eq_rel_gain']:+.3f}%, p_shift={rc['p_shift']:.4f}")
    assert rn["eq_rel_gain"] <= 1.0, f"Null fired: {rn['eq_rel_gain']}"
    assert rc["eq_rel_gain"] > 5.0 and rc["eq_rel_gain"] > rc_f["eq_rel_gain"] and rc["p_shift"] < 0.02
    print("Self-test PASSED.")


def fmt(label: str, r: dict) -> str:
    return (
        f"{label:26s} | n={r['n_bins']:5d} d={r['n_dates']} | "
        f"M0={r['eq_mse0']:.6f} M1={r['eq_mse1']:.6f} | "
        f"rel={r['eq_rel_gain']:+.3f}% (pool {r['pooled_rel_gain']:+.3f}%) "
        f"pos={r['pos_dates']}/{r['n_dates']} | beta={r['mean_beta_raw']:+.4f} | "
        f"p_d={r['p_date']:.4f} p_sh={r['p_shift']:.4f} CI=[{r['ci_lo']:+.3f}%, {r['ci_hi']:+.3f}%]"
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json-out", type=str, default="")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    tags = load_paired_tags(Path(args.data_dir) / "clall.txt")
    rows = build_dataset(tags)
    rows_g1 = [r for r in rows if r["a_nreg"] >= 3]
    rows_no_sonar = [r for r in rows if r["date"] != "sw19_241"]
    n_sonar_bins = len(rows) - len(rows_no_sonar)

    p_k = full_eval(rows, "cue_k")
    p_k1 = full_eval(rows, "cue_k1")
    p_k2 = full_eval(rows, "cue_k2")
    g1_k = full_eval(rows_g1, "cue_k")

    # Post hoc: exclude sonar-exposed date sw19_241
    ns_k = full_eval(rows_no_sonar, "cue_k")
    ns_k1 = full_eval(rows_no_sonar, "cue_k1")
    ns_k2 = full_eval(rows_no_sonar, "cue_k2")

    verdict = decide_verdict(p_k, p_k1, p_k2)

    print("=== S429C PAIRED 30 s FORAGING-PAUSE FORECAST (LODO Ridge, lambda=1.0) ===")
    print(f"Total bins: {len(rows)} (sw19_241 sonar-exposed pair contributes {n_sonar_bins} bins)")
    print(fmt("Primary: pause_A(k)", p_k))
    print(fmt("Placebo: conc pause_A(k+1)", p_k1))
    print(fmt("Placebo: fut pause_A(k+2)", p_k2))
    print(fmt("Guard G1: A>=3 reg clicks", g1_k))
    print("\n=== POST HOC: EXCLUDING SONAR-EXPOSED PAIR sw19_241 (7 dates) ===")
    print(fmt("Post hoc no-sonar: A(k)", ns_k))
    print(fmt("Post hoc no-sonar: A(k+1)", ns_k1))
    print(fmt("Post hoc no-sonar: A(k+2)", ns_k2))
    print(f"\nVERDICT: {verdict}")

    out = {
        "n_sonar_bins": n_sonar_bins,
        "primary_k": p_k,
        "placebo_k1": p_k1,
        "placebo_k2": p_k2,
        "guard_g1": g1_k,
        "posthoc_no_sonar_k": ns_k,
        "posthoc_no_sonar_k1": ns_k1,
        "posthoc_no_sonar_k2": ns_k2,
        "verdict": verdict,
    }
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(out, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
