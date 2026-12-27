#!/usr/bin/env python3
"""Independent-ocean transfer test of T-2513 short-long buzz phase continuity
on Azores sperm whale sw17_196a (S-AZORES-ECHO / S744A, Dryad v1 CC0 1.0).

Implements experiments/azores-t2513-phase-transfer/plan.md verbatim.
Derived summaries only; zero raw rows or source locators printed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from collections import defaultdict
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np
import scipy.io

SHA_BUZZ = "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2"
SEED = 20261226
N_BOOT = 2000
N_FLIPS = 999

DESIGN_16 = np.column_stack((np.ones(16), np.arange(16, dtype=float)))
Q16 = np.eye(16) - DESIGN_16 @ np.linalg.pinv(DESIGN_16)
PARITY_16 = np.tile([1.0, -1.0], 8) / 8.0
CONTRAST = np.array([1.0, -4.0, 6.0, -4.0, 1.0]) / 16.0


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def estimate_window(gaps: np.ndarray) -> tuple[tuple[int, int], float, float]:
    """Exact T-2513 estimator on 33 gaps -> ((s1, s2), product, lag_contrast)."""
    logs = np.log(gaps)
    r1 = Q16 @ logs[:16]
    r2 = Q16 @ logs[17:33]
    d1 = float(r1 @ PARITY_16)
    d2 = float(-(r2 @ PARITY_16))
    s1 = 0 if abs(d1) <= 0.005 else (1 if d1 > 0.0 else -1)
    s2 = 0 if abs(d2) <= 0.005 else (1 if d2 > 0.0 else -1)

    v1 = float(np.mean(r1 * r1))
    v2 = float(np.mean(r2 * r2))
    p1 = np.array([float(np.mean(r1[:-lg] * r1[lg:])) for lg in range(2, 7)])
    p2 = np.array([float(np.mean(r2[:-lg] * r2[lg:])) for lg in range(2, 7)])
    n1 = p1 / v1 if v1 > 1e-20 else np.zeros(5)
    n2 = p2 / v2 if v2 > 1e-20 else np.zeros(5)
    lag = 0.5 * float(CONTRAST @ n1 + CONTRAST @ n2)
    return (s1, s2), float(s1 * s2), lag


def has_omission(gaps: np.ndarray) -> bool:
    for i in range(2, len(gaps) - 2):
        nb = np.array([gaps[i - 2], gaps[i - 1], gaps[i + 1], gaps[i + 2]], float)
        if float(nb.max() / nb.min()) <= 1.20:
            ratio = float(gaps[i] / np.median(nb))
            if 1.85 <= ratio <= 2.15:
                return True
    return False


def echo_delay_errors(gaps: np.ndarray, signs: tuple[int, int]) -> tuple[float, float, float] | None:
    if signs[0] * signs[1] != 1:
        return None
    h1, h2 = gaps[:16], gaps[17:33]
    sp = int(signs[0] > 0)
    d1 = float(np.median(h1[sp::2]))
    d2 = float(np.median(h2[1 - sp :: 2]))
    p1 = float(np.median(h1.reshape(-1, 2).sum(axis=1)))
    p2 = float(np.median(h2.reshape(-1, 2).sum(axis=1)))
    if max(p1, p2) / min(p1, p2) < 1.15:
        return None
    ldr = math.log(d2 / d1)
    ef = abs(ldr)
    ep = abs(ldr - math.log(p2 / p1))
    return ef, ep, ep - ef  # positive => fixed-delay echo wins


def calibrate() -> tuple[dict, bool]:
    rng = np.random.default_rng(SEED)
    x = np.linspace(-1.0, 1.0, 40)
    trend = 0.040 * np.exp(0.30 * x + 0.15 * x * x)
    out = {}
    ok = True
    for case in ("unchanged", "delete", "add", "alternating"):
        scs = []
        for _ in range(2000):
            g = trend
            if case == "alternating":
                g = trend * np.exp(0.12 * (-1.0) ** (np.arange(40) + int(rng.integers(2))))
            t = np.r_[0.0, np.cumsum(g)] + rng.uniform(-0.001, 0.001, 41)
            idx = int(rng.integers(7, 26))
            if case == "delete":
                t = np.delete(t, idx)
            elif case == "add":
                t = np.insert(t, idx + 1, t[idx] + 0.4 * (t[idx + 1] - t[idx]))
            obs = np.diff(t[:34])
            if np.all((obs >= 0.012) & (obs <= 0.100)):
                scs.append(estimate_window(obs)[1])
        mn = float(np.mean(scs))
        passed = len(scs) >= 1000 and (mn >= 0.85 if case == "alternating" else abs(mn) <= 0.10)
        ok = ok and passed
        out[case] = {"n_valid": len(scs), "mean": mn, "pass": passed}
    return out, ok


def collect_stream(bz: np.ndarray, field: str) -> tuple[list[dict], dict[str, int]]:
    windows: list[dict] = []
    cov = defaultdict(int)
    for b_idx, b in enumerate(bz):
        cl = np.asarray(b[field], float).ravel()
        cov["buzzes"] += 1
        cov["marks"] += len(cl)
        if cl.ndim != 1 or len(cl) < 73 or not np.isfinite(cl).all():
            cov["short_or_invalid_buzz"] += 1
            continue
        dive = int(np.asarray(b["dive_no"]).ravel()[0])
        diurnal = str(np.asarray(b["diurnal"]).ravel()[0]).strip() if np.size(b["diurnal"]) else ""
        depth = float(np.asarray(b["depth"]).ravel()[0]) if np.size(b["depth"]) else math.nan
        bot = float(np.asarray(b["bottom_dist"]).ravel()[0]) if np.size(b["bottom_dist"]) else math.nan

        gaps = np.diff(cl)
        cuts = np.r_[0, np.flatnonzero((gaps <= 0.0) | (gaps > 0.200)) + 1, len(cl)]
        cov["run_cuts"] += max(0, len(cuts) - 2)
        for st, en in zip(cuts[:-1], cuts[1:]):
            if en - st < 73 or cl[en - 1] - cl[st] < 3.0:
                cov["short_runs"] += 1
                continue
            fi, ei = np.searchsorted(cl[st:en], [cl[st] + 0.500, cl[en - 1] - 0.500]) + st
            cov["edge_marks"] += int((fi - st) + (en - ei))
            cov["tail_marks"] += int((ei - fi) % 34)
            for w0 in range(fi, ei - 33, 34):
                lg = gaps[w0 : w0 + 33]
                if not np.all((lg >= 0.012) & (lg <= 0.100)):
                    cov["gap_gate"] += 1
                    continue
                signs, prod, lag = estimate_window(lg)
                omit_pass = not has_omission(lg)
                derr = echo_delay_errors(lg, signs)
                windows.append({
                    "dive": dive,
                    "run": (b_idx, int(st)),
                    "prod": prod,
                    "lag": lag,
                    "omit_pass": omit_pass,
                    "ef": derr[0] if derr is not None else math.nan,
                    "ep": derr[1] if derr is not None else math.nan,
                    "dfp": derr[2] if derr is not None else math.nan,
                    "med_ici": float(np.median(lg)),
                    "depth": depth,
                    "bottom_dist": bot,
                    "diurnal": diurnal,
                })
    return windows, dict(cov)


def aggregate_dive_level(rows: list[dict], key: str = "prod", rng_seed: int = SEED) -> dict:
    valid = [r for r in rows if math.isfinite(float(r[key]))]
    if not valid:
        return {"n_windows": 0, "n_runs": 0, "n_dives": 0}
    by_run: dict[tuple[int, int, int], list[float]] = defaultdict(list)
    for r in valid:
        by_run[(int(r["dive"]), int(r["run"][0]), int(r["run"][1]))].append(float(r[key]))
    by_dive: dict[int, list[tuple[int, int, int]]] = defaultdict(list)
    for rk in sorted(by_run):
        by_dive[rk[0]].append(rk)
    dives = sorted(by_dive)
    dive_means = []
    w_runs = []
    sign_counts = [0, 0, 0]
    for d in dives:
        rks = by_dive[d]
        agg = 0.0
        for rk in rks:
            arr = np.asarray(by_run[rk], float)
            w = 1.0 / len(rks)
            c = float(arr.mean()) * w
            w_runs.append(c / len(dives))
            agg += c
            if key == "prod":
                for i, sgn in enumerate((-1.0, 0.0, 1.0)):
                    sign_counts[i] += int(np.count_nonzero(arr == sgn))
        dive_means.append(agg)

    dm_arr = np.asarray(dive_means, float)
    wr_arr = np.asarray(w_runs, float)
    obs = float(dm_arr.mean())
    pooled = float(np.mean([float(r[key]) for r in valid]))

    rng = np.random.default_rng(rng_seed)
    boot = rng.choice(dm_arr, size=(N_BOOT, len(dm_arr)), replace=True).mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    rng_f = np.random.default_rng(rng_seed)
    flips = rng_f.choice((-1.0, 1.0), size=(N_FLIPS, len(wr_arr))) @ wr_arr
    p_up = float((1 + np.count_nonzero(flips >= obs - 1e-12)) / (N_FLIPS + 1))
    p_2s = float((1 + np.count_nonzero(np.abs(flips) >= abs(obs) - 1e-12)) / (N_FLIPS + 1))
    lodo = [float(np.delete(dm_arr, i).mean()) for i in range(len(dm_arr))] if len(dm_arr) > 1 else [obs]

    out = {
        "n_windows": len(valid),
        "n_runs": len(by_run),
        "n_dives": len(dives),
        "mean": obs,
        "pooled_mean": pooled,
        "ci95": [float(lo), float(hi)],
        "p_flip_upper": p_up,
        "p_flip_2s": p_2s,
        "dives_pos": int(np.sum(dm_arr > 0.0)),
        "dives_neg": int(np.sum(dm_arr < 0.0)),
        "lodo_range": [min(lodo), max(lodo)],
    }
    if key == "prod":
        out["sign_counts_neg_zero_pos"] = sign_counts
    return out


def compute_verdict(prim: dict, lag: dict) -> str:
    sc = prim["mean"]
    lo, hi = prim["ci95"]
    pu = prim["p_flip_upper"]
    if sc >= 0.030 and lo > 0.0 and pu <= 0.01 and lag["mean"] > 0.0 and min(prim["lodo_range"]) > 0.0:
        return "TRANSFERS_TO_AZORES"
    if sc > 0.0 and pu <= 0.05:
        return "WEAK_OR_MARGINAL_TRANSFER"
    if sc <= 0.010 or pu > 0.05 or lo <= 0.0:
        return "NOT_REPLICATED_IN_AZORES"
    return "INCONCLUSIVE_MIXED"


def run_all(buzz_mat: Path) -> dict:
    if sha256_file(buzz_mat) != SHA_BUZZ:
        raise ValueError(f"SHA-256 mismatch for {buzz_mat.name}")
    g4, g4_pass = calibrate()
    bz = scipy.io.loadmat(str(buzz_mat), simplify_cells=True)["buzz"]

    clbz_w, clbz_cov = collect_stream(bz, "CLbz")
    clbz60_w, clbz60_cov = collect_stream(bz, "CLbz60")

    clbz_prod = aggregate_dive_level(clbz_w, "prod")
    clbz_lag = aggregate_dive_level(clbz_w, "lag")
    clbz_omit = aggregate_dive_level([r for r in clbz_w if r["omit_pass"]], "prod")

    # Strict >= 10 windows/dive floor
    dive_cnt = defaultdict(int)
    for r in clbz_w:
        dive_cnt[r["dive"]] += 1
    clbz_ge10 = aggregate_dive_level([r for r in clbz_w if dive_cnt[r["dive"]] >= 10], "prod")

    delay = {
        "err_fixed": aggregate_dive_level(clbz_w, "ef"),
        "err_prop": aggregate_dive_level(clbz_w, "ep"),
        "diff_fp": aggregate_dive_level(clbz_w, "dfp"),
    }

    # Context splits on CLbz
    splits = {}
    for field, label_lo, label_hi in (
        ("bottom_dist", "near_bottom", "off_bottom"),
        ("depth", "shallow", "deep"),
        ("med_ici", "fast_ici", "slow_ici"),
    ):
        vals = [r[field] for r in clbz_w if math.isfinite(r[field])]
        if vals:
            med = float(np.median(vals))
            splits[field] = {
                "median": med,
                label_lo: aggregate_dive_level([r for r in clbz_w if math.isfinite(r[field]) and r[field] < med], "prod"),
                label_hi: aggregate_dive_level([r for r in clbz_w if math.isfinite(r[field]) and r[field] >= med], "prod"),
            }
    diu_vals = sorted({r["diurnal"] for r in clbz_w if r["diurnal"]})
    diu_out = {}
    for dv in diu_vals:
        sub = [r for r in clbz_w if r["diurnal"] == dv]
        if len({r["dive"] for r in sub}) >= 5:
            diu_out[dv] = aggregate_dive_level(sub, "prod")
    if len(diu_out) >= 2:
        splits["diurnal"] = diu_out

    clbz60_prod = aggregate_dive_level(clbz60_w, "prod")
    clbz60_lag = aggregate_dive_level(clbz60_w, "lag")
    clbz60_delay = aggregate_dive_level(clbz60_w, "dfp")

    verdict = compute_verdict(clbz_prod, clbz_lag)
    below_s243c = clbz_prod["ci95"][1] < 0.030

    return {
        "verdict": verdict,
        "below_s243c_effect": bool(below_s243c),
        "checksums": {"sw17_196a_buzz.mat": SHA_BUZZ},
        "g4_calibration": g4,
        "g4_pass": g4_pass,
        "clbz": {
            "coverage": clbz_cov,
            "primary": clbz_prod,
            "lag": clbz_lag,
            "omission_clean": clbz_omit,
            "strict_ge10_win_dives": clbz_ge10,
            "delay": delay,
            "context_splits": splits,
        },
        "clbz60": {
            "coverage": clbz60_cov,
            "primary": clbz60_prod,
            "lag": clbz60_lag,
            "diff_fp": clbz60_delay,
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--buzz-mat", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    res = run_all(args.buzz_mat)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    p = res["clbz"]["primary"]
    lg = res["clbz"]["lag"]
    om = res["clbz"]["omission_clean"]
    df = res["clbz"]["delay"]["diff_fp"]
    p60 = res["clbz60"]["primary"]
    print(f"VERDICT: {res['verdict']} (below_s243c={res['below_s243c_effect']}, g4_pass={res['g4_pass']})")
    print(f"CLbz primary ({p['n_windows']}w/{p['n_dives']}d): {p['mean']:+.6f} [{p['ci95'][0]:+.6f}, {p['ci95'][1]:+.6f}] pooled={p['pooled_mean']:+.6f} p_up={p['p_flip_upper']:.4f} lag={lg['mean']:+.6f} dives+={p['dives_pos']}/{p['n_dives']}")
    print(f"CLbz omit    ({om['n_windows']}w/{om['n_dives']}d): {om['mean']:+.6f} p_up={om['p_flip_upper']:.4f}")
    print(f"CLbz diff_fp ({df.get('n_windows',0)}w/{df.get('n_dives',0)}d): {df.get('mean', float('nan')):+.6f}")
    print(f"CLbz60       ({p60['n_windows']}w/{p60['n_dives']}d): {p60['mean']:+.6f} [{p60['ci95'][0]:+.6f}, {p60['ci95'][1]:+.6f}] p_up={p60['p_flip_upper']:.4f}")


if __name__ == "__main__":
    main()
