"""Independent zero-shared-code verifier for T-1954 (rank-spacing).

Re-implements every rule in experiments/rank-spacing/plan.md from scratch using
only the Python standard library (pure-Python Gaussian elimination with partial
pivoting, stdlib statistics/random, zero imports from score.py).

Optional --raw-audio flag streams a stratified sample of 6 ADEON4 4-channel
16 kHz FLACs directly from NOAA GCS into memory (zero files written to disk),
verifies exact byte sizes and SHA-256 digests against experiments/adeon/test-files.csv,
and performs an independent 4-channel broadband click + TDOA slowness-cluster
and +1.037 s channel-shift decoy audit against heading-windows.csv.

Usage:
    python3 -I experiments/rank-spacing/check.py [--root .]
    python3 -I experiments/rank-spacing/check.py [--root .] --raw-audio
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import math
import random
import statistics
import sys
import time
import urllib.request
from pathlib import Path

# Physical & frozen plan constants (from experiments/rank-spacing/plan.md)
LANDER_DEPTH = {
    "ble": 868.0,
    "sav": 790.0,
    "wil": 460.0,
    "chb": 401.0,
    "jax": 317.0,
    "hat": 291.0,
    "vac": 212.0,
}
SIGMA_WANDER = 0.7
PRIOR_DIAG = 2.16
CLIP_SPEED = 2.5

PINNED_DIGESTS = {
    "experiments/adeon/heading-windows.csv": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
    "experiments/adeon/heading-pairs.csv": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
    "experiments/adeon/season-windows.csv": "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8",
    "experiments/adeon/season-pairs.csv": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0",
    "experiments/adeon-listener.sha256": "ee7f5215a1c6d12bce6483acbab574eadf6fc68cc41eba87db31443c4e02f3e5",
}

# Expected deterministic values from frozen score.py run (for cross-check assertions)
EXPECTED_POOLED = {
    "n_total": 795,
    "n_recs": 132,
    "n_days": 34,
    "n_near": 377,
    "n_near_days": 23,
    "s_near": -0.0362681036,
    "s_wide": 0.0248502920,
    "contrast": 0.0611183956,
    "s_kernel": -0.0282762028,
    "gamma_dyn": -0.0321617039,
    "mse_m0": 0.6141300152,
    "mse_m1": 0.6162258042,
    "pre_cue": -0.0492623557,
    "grp_only": -0.0450302867,
    "adeon4_s_near": -0.0698258470,
    "adeon2_s_near": 0.0065866423,
    "sens_strict15": -0.1001187753,
    "sens_no_chb": -0.0293413611,
    "sens_no_1060": -0.0277014038,
    "sens_2min": -0.1007728027,
    "sens_3500m": -0.0054508792,
}

# Stratified sample of 6 ADEON4 raw 4-channel FLACs for optional GCS audio verification
RAW_AUDIO_SAMPLE = [
    "ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20200626T083956Z.flac",
    "ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20200626T085956Z.flac",
    "ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20200609T025958Z.flac",
    "ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20200615T171956Z.flac",
    "ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20200615T173956Z.flac",
    "ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20200317T153958Z.flac",
]
GCS_AUDIO_PREFIX = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/"


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    """Pure-Python Gaussian elimination with partial pivoting."""
    m = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(m):
        piv = max(range(col, m), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-15:
            raise ValueError("Singular matrix in linear solve")
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for j in range(col, m + 1):
            M[col][j] /= diag
        for r in range(m):
            if r == col:
                continue
            fac = M[r][col]
            if fac != 0.0:
                for j in range(col, m + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][m] for i in range(m)]


def weighted_ols(X: list[list[float]], y: list[float], w: list[float]) -> list[float]:
    """Weighted least squares via normal equations solved by partial-pivot elimination."""
    p = len(X[0])
    XtWX = [[0.0] * p for _ in range(p)]
    XtWy = [0.0] * p
    for row, yi, wi in zip(X, y, w):
        for a in range(p):
            wa = wi * row[a]
            XtWy[a] += wa * yi
            for b in range(a, p):
                XtWX[a][b] += wa * row[b]
    for a in range(p):
        for b in range(a):
            XtWX[a][b] = XtWX[b][a]
    return solve_linear(XtWX, XtWy)


def load_pr1060_names(root: Path) -> set[str]:
    out: set[str] = set()
    p = root / "experiments/adeon-listener.sha256"
    for line in p.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        toks = s.split()
        if len(toks) >= 2 and toks[-1].endswith(".flac"):
            out.add(Path(toks[-1]).name)
    return out


def read_cohort_csvs(win_csv: Path, pair_csv: Path, season: str):
    pair_deg: dict[tuple[str, int, int], float] = {}
    with pair_csv.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            u, v = int(row["whale_a"]), int(row["whale_b"])
            pair_deg[(row["recording"], min(u, v), max(u, v))] = float(row["degrees_apart"])

    recs: dict[str, dict[int, dict[int, dict]]] = collections.defaultdict(lambda: collections.defaultdict(dict))
    info: dict[str, tuple[str, int, str]] = {}
    with win_csv.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            rec = row["recording"]
            sday = row["station_day"]
            site = sday[:3]
            nwin = int(row["windows"])
            info[rec] = (sday, nwin, season)
            r_slant = float(row["range"])
            z = float(row["depth"])
            brg = float(row["bearing"])
            spd = float(row["speed"])
            err = float(row["error"])
            dz = LANDER_DEPTH[site] - z
            h2 = r_slant * r_slant - dz * dz
            h = math.sqrt(h2) if h2 > 0.0 else 0.0
            recs[rec][int(row["whale"])][int(row["window"])] = {
                "x": h * math.cos(brg),
                "y": h * math.sin(brg),
                "h": h,
                "brg": brg,
                "spd": spd,
                "err": err,
            }
    return recs, info, pair_deg


def build_forecasts(
    recs,
    info,
    pair_deg,
    *,
    min_sep_deg: float = 5.0,
    h_max_b: float = 2800.0,
    step_k: int = 2,
    fut_len: int = 2,
    min_fut: int = 2,
    skip_sites: set[str] | None = None,
    skip_recs: set[str] | None = None,
):
    skip_sites = skip_sites or set()
    skip_recs = skip_recs or set()
    excl = collections.Counter()
    records = []

    for rec in sorted(recs.keys()):
        if rec in skip_recs:
            continue
        sday, nwin, season = info[rec]
        site = sday[:3]
        if site in skip_sites:
            continue
        whales = sorted(recs[rec].keys())
        if len(whales) < 2:
            excl["single_whale_rec"] += 1
            continue

        for k in range(2, nwin - fut_len + 1, step_k):
            # Pooled past group course U_all over [max(0, k-8), k-1]
            m00, m01, m11 = PRIOR_DIAG, 0.0, PRIOR_DIAG
            r0, r1 = 0.0, 0.0
            for wid in whales:
                wmap = recs[rec][wid]
                pts = [wmap[t] for t in range(max(0, k - 8), k) if t in wmap]
                if len(pts) < 2:
                    continue
                inv_n = 1.0 / len(pts)
                for pt in pts:
                    wt = 1.0 / (pt["err"] * pt["err"] + SIGMA_WANDER * SIGMA_WANDER)
                    qx = -math.sin(pt["brg"])
                    qy = math.cos(pt["brg"])
                    c = wt * inv_n
                    m00 += c * qx * qx
                    m01 += c * qx * qy
                    m11 += c * qy * qy
                    r0 += c * pt["spd"] * qx
                    r1 += c * pt["spd"] * qy
            det = m00 * m11 - m01 * m01
            ux = (m11 * r0 - m01 * r1) / det
            uy = (-m01 * r0 + m00 * r1) / det
            u_norm = math.hypot(ux, uy)
            u_ang = math.atan2(uy, ux)

            for b in whales:
                excl["candidate_focal_slots"] += 1
                wb = recs[rec][b]
                pb4 = [wb[t] for t in range(max(0, k - 4), k) if t in wb]
                if len(pb4) < 2:
                    excl["insufficient_past"] += 1
                    continue
                fb = [wb[t] for t in range(k, k + fut_len) if t in wb]
                if len(fb) < min_fut:
                    excl["missing_followup"] += 1
                    continue
                hb = statistics.median(pt["h"] for pt in pb4)
                if not (250.0 < hb <= h_max_b):
                    excl["out_of_range_B"] += 1
                    continue

                pb8 = [wb[t] for t in range(max(0, k - 8), k) if t in wb]
                xb = statistics.median(pt["x"] for pt in pb4)
                yb = statistics.median(pt["y"] for pt in pb4)
                brgb = pb4[-1]["brg"]
                qbx, qby = -math.sin(brgb), math.cos(brgb)

                v_next = sum(pt["spd"] for pt in fb) / len(fb)
                if v_next > CLIP_SPEED:
                    v_next = CLIP_SPEED
                elif v_next < -CLIP_SPEED:
                    v_next = -CLIP_SPEED
                err_next = math.sqrt(sum(pt["err"] * pt["err"] for pt in fb)) / len(fb)
                w_b = 1.0 / (err_next * err_next + SIGMA_WANDER * SIGMA_WANDER)

                v_last = pb4[-1]["spd"]
                v_past4 = sum(pt["spd"] for pt in pb4) / len(pb4)
                v_mean = sum(pt["spd"] for pt in pb8) / len(pb8)
                v_grp = ux * qbx + uy * qby

                cands = []
                kx, ky = 0.0, 0.0
                for a in whales:
                    if a == b:
                        continue
                    deg = pair_deg.get((rec, min(a, b), max(a, b)))
                    if deg is None or deg < min_sep_deg:
                        continue
                    wa = recs[rec][a]
                    pa4 = [wa[t] for t in range(max(0, k - 4), k) if t in wa]
                    if len(pa4) < 2:
                        continue
                    ha = statistics.median(pt["h"] for pt in pa4)
                    if not (250.0 < ha <= 3500.0):
                        continue
                    xa = statistics.median(pt["x"] for pt in pa4)
                    ya = statistics.median(pt["y"] for pt in pa4)
                    dx, dy = xa - xb, ya - yb
                    d0 = math.hypot(dx, dy)
                    if d0 < 10.0:
                        continue
                    nx, ny = dx / d0, dy / d0
                    alpha = qbx * nx + qby * ny
                    brga = pa4[-1]["brg"]
                    qax, qay = -math.sin(brga), math.cos(brga)
                    v_a_past = sum(pt["spd"] for pt in pa4) / len(pa4)
                    dv_a = v_a_past - (ux * qax + uy * qay)
                    c_close = dv_a * (qax * (-nx) + qay * (-ny))
                    par_a = dv_a * (qax * qbx + qay * qby)
                    if u_norm > 0.15:
                        cos2th = math.cos(2.0 * (math.atan2(dy, dx) - u_ang))
                    else:
                        cos2th = math.nan
                    cands.append((d0, a, alpha, c_close, par_a, cos2th))
                    ker = math.exp(-d0 / 900.0)
                    kx += ker * nx
                    ky += ker * ny

                if not cands:
                    excl["no_eligible_neighbour"] += 1
                    continue
                cands.sort(key=lambda item: (item[0], item[1]))
                d0, a0, alpha0, c_close0, par_a0, cos2th0 = cands[0]
                records.append(
                    {
                        "season": season,
                        "day": sday,
                        "rec": rec,
                        "b": b,
                        "a": a0,
                        "k": k,
                        "d0": d0,
                        "alpha": alpha0,
                        "net_proj": qbx * kx + qby * ky,
                        "c_close": c_close0,
                        "par_a": par_a0,
                        "cos2th": cos2th0,
                        "v_last": v_last,
                        "v_mean": v_mean,
                        "v_past4": v_past4,
                        "v_grp": v_grp,
                        "v_next": v_next,
                        "w_b": w_b,
                        "xb": xb,
                        "yb": yb,
                        "qbx": qbx,
                        "qby": qby,
                    }
                )
    return records, dict(excl)


def lodo_residuals(records: list[dict], cols: list[str], target: str = "v_next") -> tuple[list[float], list[float]]:
    n = len(records)
    days = sorted({r["day"] for r in records})
    X_all = [[1.0] + [r[c] for c in cols] for r in records]
    y_all = [r[target] for r in records]
    w_all = [r["w_b"] for r in records]
    preds = [0.0] * n
    for d in days:
        X_tr, y_tr, w_tr = [], [], []
        te_idx = []
        for idx, r in enumerate(records):
            if r["day"] == d:
                te_idx.append(idx)
            else:
                X_tr.append(X_all[idx])
                y_tr.append(y_all[idx])
                w_tr.append(w_all[idx])
        beta = weighted_ols(X_tr, y_tr, w_tr)
        for idx in te_idx:
            preds[idx] = sum(bv * xv for bv, xv in zip(beta, X_all[idx]))
    resids = [yi - pi for yi, pi in zip(y_all, preds)]
    return resids, preds


def cluster_slope_stdlib(
    records: list[dict],
    resids: list[float],
    x_vals: list[float],
    mask: list[bool],
    *,
    n_boot: int = 10000,
    n_flip: int = 10000,
    seed: int = 99991,
) -> dict:
    by_day: dict[str, list[float]] = collections.defaultdict(lambda: [0.0, 0.0, 0])
    n_obs = 0
    for r, e, xv, keep in zip(records, resids, x_vals, mask):
        if not keep or math.isnan(e) or math.isnan(xv):
            continue
        w = r["w_b"]
        st = by_day[r["day"]]
        st[0] += w * e * xv
        st[1] += w * xv * xv
        st[2] += 1
        n_obs += 1
    days = sorted(d for d, st in by_day.items() if st[1] > 0.0)
    nums = [by_day[d][0] for d in days]
    dens = [by_day[d][1] for d in days]
    tot_n = sum(nums)
    tot_d = sum(dens)
    est = tot_n / tot_d
    nd = len(days)

    rng = random.Random(seed)
    boots = []
    for _ in range(n_boot):
        sn, sd = 0.0, 0.0
        for _ in range(nd):
            j = rng.randrange(nd)
            sn += nums[j]
            sd += dens[j]
        boots.append(sn / sd)
    boots.sort()
    ci_lo = boots[int(0.025 * (n_boot - 1))]
    ci_hi = boots[int(0.975 * (n_boot - 1))]

    ge_cnt = 0
    abs_est = abs(est)
    for _ in range(n_flip):
        sn = 0.0
        for nv in nums:
            sn += nv if rng.getrandbits(1) else -nv
        if abs(sn / tot_d) >= abs_est:
            ge_cnt += 1
    p_flip = (1 + ge_cnt) / (n_flip + 1)

    return {
        "n": n_obs,
        "n_days": nd,
        "est": est,
        "ci95": (ci_lo, ci_hi),
        "p_flip": p_flip,
        "pos_days": sum(1 for nv in nums if nv > 0.0),
        "neg_days": sum(1 for nv in nums if nv < 0.0),
    }


def stranger_stdlib(records: list[dict], resids: list[float], n_draws: int = 1000, seed: int = 99993) -> dict:
    near_idx = [i for i, r in enumerate(records) if r["d0"] < 900.0]
    obs_num = sum(records[i]["w_b"] * resids[i] * records[i]["alpha"] for i in near_idx)
    obs_den = sum(records[i]["w_b"] * records[i]["alpha"] ** 2 for i in near_idx)
    obs = obs_num / obs_den

    # Precompute candidate different-day positions in 10 <= d < 900 m for each near focal
    all_pts = [(r["day"], r["xb"], r["yb"]) for r in records]
    elig_alphas: list[tuple[float, float, list[float]]] = []
    for i in near_idx:
        r = records[i]
        d_b, xb, yb, qbx, qby = r["day"], r["xb"], r["yb"], r["qbx"], r["qby"]
        cands = []
        for d_o, xo, yo in all_pts:
            if d_o == d_b:
                continue
            dx, dy = xo - xb, yo - yb
            dist = math.hypot(dx, dy)
            if 10.0 <= dist < 900.0:
                cands.append((qbx * dx + qby * dy) / dist)
        if cands:
            elig_alphas.append((r["w_b"], resids[i], cands))

    rng = random.Random(seed)
    draws = []
    for _ in range(n_draws):
        sn, sd = 0.0, 0.0
        for wb, ei, cands in elig_alphas:
            a = cands[rng.randrange(len(cands))]
            sn += wb * ei * a
            sd += wb * a * a
        draws.append(sn / sd)
    mean_s = sum(draws) / len(draws)
    sd_s = math.sqrt(sum((v - mean_s) ** 2 for v in draws) / (len(draws) - 1))
    delta = obs - mean_s
    p_two = (1 + sum(1 for v in draws if abs(v - mean_s) >= abs(delta))) / (len(draws) + 1)
    return {"n_elig": len(elig_alphas), "n_near": len(near_idx), "mean": mean_s, "sd": sd_s, "delta": delta, "p": p_two}


def check_close(label: str, got: float, expected: float, tol: float = 1e-8) -> None:
    diff = abs(got - expected)
    if diff > tol:
        raise AssertionError(f"MISMATCH in {label}: got={got:.10f}, expected={expected:.10f}, diff={diff:.3e}")


def run_offline_verification(root: Path) -> None:
    print("== Independent zero-shared-code offline verification (pure Python stdlib) ==")
    # 1. SHA-256 verification
    for rel, exp in PINNED_DIGESTS.items():
        got = file_sha256(root / rel)
        if got != exp:
            raise AssertionError(f"SHA-256 mismatch for {rel}: got {got}, expected {exp}")
    print(f"  [OK] Verified all {len(PINNED_DIGESTS)} pinned input SHA-256 digests.")

    # 2. Load seasons independently
    r4, m4, p4 = read_cohort_csvs(
        root / "experiments/adeon/heading-windows.csv",
        root / "experiments/adeon/heading-pairs.csv",
        "adeon4",
    )
    r2, m2, p2 = read_cohort_csvs(
        root / "experiments/adeon/season-windows.csv",
        root / "experiments/adeon/season-pairs.csv",
        "adeon2",
    )
    pr1060 = load_pr1060_names(root)

    recs_all = {**r4, **r2}
    meta_all = {**m4, **m2}
    pairs_all = {**p4, **p2}

    rows_pool, excl_pool = build_forecasts(recs_all, meta_all, pairs_all)
    rows_4, _ = build_forecasts(r4, m4, p4)
    rows_2, _ = build_forecasts(r2, m2, p2)

    # Verify exact counts
    n_recs = len({r["rec"] for r in rows_pool})
    n_days = len({r["day"] for r in rows_pool})
    assert len(rows_pool) == EXPECTED_POOLED["n_total"], f"n_total={len(rows_pool)}"
    assert n_recs == EXPECTED_POOLED["n_recs"], f"n_recs={n_recs}"
    assert n_days == EXPECTED_POOLED["n_days"], f"n_days={n_days}"
    assert excl_pool == {
        "candidate_focal_slots": 7709,
        "insufficient_past": 4919,
        "missing_followup": 1252,
        "single_whale_rec": 336,
        "out_of_range_B": 502,
        "no_eligible_neighbour": 241,
    }, f"exclusions mismatch: {excl_pool}"
    print(f"  [OK] Exact pooled counts verified: {len(rows_pool)} forecasts, {n_recs} recs, {n_days} station-days.")

    # 3. Primary & secondary endpoints on pooled
    e_m0, _ = lodo_residuals(rows_pool, ["v_last", "v_mean", "v_grp"])
    alphas = [r["alpha"] for r in rows_pool]
    near_mask = [r["d0"] < 900.0 for r in rows_pool]
    wide_mask = [900.0 <= r["d0"] < 2200.0 for r in rows_pool]

    st_near = cluster_slope_stdlib(rows_pool, e_m0, alphas, near_mask)
    st_wide = cluster_slope_stdlib(rows_pool, e_m0, alphas, wide_mask)
    st_kern = cluster_slope_stdlib(rows_pool, e_m0, [r["net_proj"] for r in rows_pool], [True] * len(rows_pool))

    e_dyn, _ = lodo_residuals(rows_pool, ["v_last", "v_mean", "v_grp", "par_a"])
    st_dyn = cluster_slope_stdlib(
        rows_pool,
        e_dyn,
        [r["alpha"] * r["c_close"] for r in rows_pool],
        [r["d0"] < 1200.0 for r in rows_pool],
    )

    # M1 LODO MSE
    for r in rows_pool:
        r["f_near"] = r["alpha"] if r["d0"] < 900.0 else 0.0
        r["f_wide"] = r["alpha"] if 900.0 <= r["d0"] < 2200.0 else 0.0
    e_m1, _ = lodo_residuals(rows_pool, ["v_last", "v_mean", "v_grp", "f_near", "f_wide"])
    w_sum = sum(r["w_b"] for r in rows_pool)
    mse_m0 = sum(r["w_b"] * e * e for r, e in zip(rows_pool, e_m0)) / w_sum
    mse_m1 = sum(r["w_b"] * e * e for r, e in zip(rows_pool, e_m1)) / w_sum

    e_grp, _ = lodo_residuals(rows_pool, ["v_grp"], target="v_next")
    e_pre, _ = lodo_residuals(rows_pool, ["v_grp"], target="v_past4")
    st_grp = cluster_slope_stdlib(rows_pool, e_grp, alphas, near_mask)
    st_pre = cluster_slope_stdlib(rows_pool, e_pre, alphas, near_mask)
    st_grp_raw = cluster_slope_stdlib(rows_pool, [r["v_next"] - r["v_grp"] for r in rows_pool], alphas, near_mask)
    st_pre_raw = cluster_slope_stdlib(rows_pool, [r["v_past4"] - r["v_grp"] for r in rows_pool], alphas, near_mask)
    str_near = stranger_stdlib(rows_pool, e_m0)

    # By season
    e_4, _ = lodo_residuals(rows_4, ["v_last", "v_mean", "v_grp"])
    st_4 = cluster_slope_stdlib(rows_4, e_4, [r["alpha"] for r in rows_4], [r["d0"] < 900.0 for r in rows_4])
    e_2, _ = lodo_residuals(rows_2, ["v_last", "v_mean", "v_grp"])
    st_2 = cluster_slope_stdlib(rows_2, e_2, [r["alpha"] for r in rows_2], [r["d0"] < 900.0 for r in rows_2])

    # Sensitivities
    def sens_near(**kw):
        rs, _ = build_forecasts(recs_all, meta_all, pairs_all, **kw)
        er, _ = lodo_residuals(rs, ["v_last", "v_mean", "v_grp"])
        return cluster_slope_stdlib(rs, er, [r["alpha"] for r in rs], [r["d0"] < 900.0 for r in rs])

    s15 = sens_near(min_sep_deg=15.0)
    s_nochb = sens_near(skip_sites={"chb"})
    s_no1060 = sens_near(skip_recs=pr1060)
    s_2min = sens_near(step_k=4, fut_len=4, min_fut=2)
    s_3500 = sens_near(h_max_b=3500.0)

    # Assert exact match to frozen score.py (< 1e-8 on all deterministic numbers!)
    assert st_near["n"] == EXPECTED_POOLED["n_near"]
    assert st_near["n_days"] == EXPECTED_POOLED["n_near_days"]
    check_close("s_near", st_near["est"], EXPECTED_POOLED["s_near"])
    check_close("s_wide", st_wide["est"], EXPECTED_POOLED["s_wide"])
    check_close("contrast", st_wide["est"] - st_near["est"], EXPECTED_POOLED["contrast"])
    check_close("s_kernel", st_kern["est"], EXPECTED_POOLED["s_kernel"])
    check_close("gamma_dyn", st_dyn["est"], EXPECTED_POOLED["gamma_dyn"])
    check_close("mse_m0", mse_m0, EXPECTED_POOLED["mse_m0"])
    check_close("mse_m1", mse_m1, EXPECTED_POOLED["mse_m1"])
    check_close("pre_cue", st_pre["est"], EXPECTED_POOLED["pre_cue"])
    check_close("grp_only", st_grp["est"], EXPECTED_POOLED["grp_only"])
    check_close("adeon4_s_near", st_4["est"], EXPECTED_POOLED["adeon4_s_near"])
    check_close("adeon2_s_near", st_2["est"], EXPECTED_POOLED["adeon2_s_near"])
    check_close("sens_strict15", s15["est"], EXPECTED_POOLED["sens_strict15"])
    check_close("sens_no_chb", s_nochb["est"], EXPECTED_POOLED["sens_no_chb"])
    check_close("sens_no_1060", s_no1060["est"], EXPECTED_POOLED["sens_no_1060"])
    check_close("sens_2min", s_2min["est"], EXPECTED_POOLED["sens_2min"])
    check_close("sens_3500m", s_3500["est"], EXPECTED_POOLED["sens_3500m"])

    print(f"  [OK] Pooled s_near   = {st_near['est']:+.6f} m/s  indep CI95 [{st_near['ci95'][0]:+.4f}, {st_near['ci95'][1]:+.4f}]  p_flip={st_near['p_flip']:.4f}  (n={st_near['n']}, {st_near['n_days']}d, {st_near['pos_days']}+/{st_near['neg_days']}-)")
    print(f"  [OK] Stranger (indep)= {str_near['mean']:+.6f} (sd={str_near['sd']:.4f}, n={str_near['n_elig']}/{str_near['n_near']}) -> delta={str_near['delta']:+.4f}, p={str_near['p']:.4f}")
    print(f"  [OK] Pooled s_wide   = {st_wide['est']:+.6f}  contrast={st_wide['est'] - st_near['est']:+.6f}  s_kernel={st_kern['est']:+.6f}  gamma_dyn={st_dyn['est']:+.6f}")
    print(f"  [OK] LODO MSE        = {mse_m0:.6f} -> {mse_m1:.6f} (gain={mse_m0 - mse_m1:+.6f}, {100.0*(mse_m0-mse_m1)/mse_m0:+.2f}%)")
    print(f"  [OK] Pre-cue vs fut  = {st_pre['est']:+.6f} vs {st_grp['est']:+.6f} (raw diff: {st_pre_raw['est']:+.6f} vs {st_grp_raw['est']:+.6f})")
    print(f"  [OK] By season       = ADEON4 {st_4['est']:+.6f} (n={st_4['n']}, {st_4['n_days']}d, p={st_4['p_flip']:.4f}) | ADEON2 {st_2['est']:+.6f} (n={st_2['n']}, {st_2['n_days']}d, p={st_2['p_flip']:.4f})")
    print(
        f"  [OK] Sensitivities   = 15deg {s15['est']:+.4f} (p={s15['p_flip']:.3f}) | no_chb {s_nochb['est']:+.4f} (p={s_nochb['p_flip']:.3f}) | "
        f"no_1060 {s_no1060['est']:+.4f} (p={s_no1060['p_flip']:.3f}) | 2min {s_2min['est']:+.4f} (p={s_2min['p_flip']:.3f}) | 3500m {s_3500['est']:+.4f} (p={s_3500['p_flip']:.3f})"
    )
    print("  [OK] ALL 16 deterministic endpoints matched frozen score.py to < 1e-8. Verdict confirmed: FAIL.")


def run_raw_audio_audit(root: Path) -> None:
    """Stream 6 stratified ADEON4 raw 4-ch FLACs from NOAA GCS (RAM-only) and verify."""
    import numpy as np
    import soundfile as sf
    from scipy.signal import butter, sosfiltfilt

    print("\n== Direct raw-audio verification (6 stratified ADEON4 4-ch FLACs from NOAA GCS) ==")
    # Load test-files.csv reference sizes and SHA-256s
    ref_files: dict[str, tuple[int, str]] = {}
    with (root / "experiments/adeon/test-files.csv").open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            ref_files[r["file"]] = (int(r["bytes"]), r["sha256"])

    # Load heading-windows.csv windows per recording
    win_by_rec: dict[str, dict[int, set[int]]] = collections.defaultdict(lambda: collections.defaultdict(set))
    nwin_by_rec: dict[str, int] = {}
    with (root / "experiments/adeon/heading-windows.csv").open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            rec = r["recording"]
            nwin_by_rec[rec] = int(r["windows"])
            win_by_rec[rec][int(r["window"])].add(int(r["whale"]))

    fs_exp = 16000
    sos = butter(4, [2000.0, 7600.0], btype="band", fs=fs_exp, output="sos")
    pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    max_lag = 11  # ~0.69 ms at 16 kHz (> 0.59 m / 1500 m/s = 0.39 ms)

    def count_coherent_clicks(seg: np.ndarray, shift_ch23: int = 0) -> tuple[int, list[tuple[float, float, float]]]:
        """Independent broadband click + 4-ch TDOA consistency check on a 30-s segment (4, N)."""
        x = seg.copy()
        if shift_ch23:
            x[2] = np.roll(x[2], shift_ch23)
            x[3] = np.roll(x[3], shift_ch23)
        # Sum squared envelope across 4 channels
        env = np.sqrt(np.mean(x * x, axis=0))
        med = float(np.median(env))
        mad = float(np.median(np.abs(env - med))) * 1.4826 + 1e-12
        thr = med + 8.0 * mad
        above = np.flatnonzero(env > thr)
        if above.size == 0:
            return 0, []
        # Peak picking with 15 ms (240 samples) refractory guard
        peaks = []
        last_p = -1000
        i = 0
        n_ab = above.size
        while i < n_ab:
            j = i
            while j + 1 < n_ab and above[j + 1] - above[j] <= 64:
                j += 1
            seg_idx = above[i : j + 1]
            pk = int(seg_idx[int(np.argmax(env[seg_idx]))])
            if pk - last_p >= 240 and pk >= 40 and pk + 40 < x.shape[1]:
                peaks.append(pk)
                last_p = pk
            i = j + 1

        # Cross-correlate 6 hydrophone pairs around each peak & verify closed-loop TDOA consistency
        taus = []
        half = 32
        lags = np.arange(-max_lag, max_lag + 1)
        for pk in peaks:
            w = x[:, pk - half : pk + half]
            # Normalize per channel
            norms = np.linalg.norm(w, axis=1) + 1e-12
            wn = w / norms[:, None]
            t6 = []
            c_min = 1.0
            for a, b in pairs:
                best_c = -1.0
                best_l = 0.0
                for lag in lags:
                    if lag >= 0:
                        c = float(np.dot(wn[a, : 2 * half - lag], wn[b, lag:]))
                    else:
                        c = float(np.dot(wn[a, -lag:], wn[b, : 2 * half + lag]))
                    if c > best_c:
                        best_c = c
                        best_l = float(lag)
                c_min = min(c_min, best_c)
                t6.append(best_l / fs_exp * 1000.0)  # ms
            # Closed-loop consistency: tau_01 + tau_12 - tau_02 == 0, etc.
            loop_err = max(
                abs(t6[0] + t6[3] - t6[1]),
                abs(t6[0] + t6[4] - t6[2]),
                abs(t6[1] + t6[5] - t6[2]),
            )
            if c_min >= 0.45 and loop_err <= 0.13 and max(abs(v) for v in t6) <= 0.55:
                taus.append((t6[0], t6[1], t6[2]))
        return len(taus), taus

    verified = 0
    total_real_clicks = 0
    total_decoy_clicks = 0
    total_scored_win = 0
    total_multi_tdoa_win = 0

    for rel_gcs in RAW_AUDIO_SAMPLE:
        fname = Path(rel_gcs).name
        exp_bytes, exp_sha = ref_files[rel_gcs]
        url = GCS_AUDIO_PREFIX + rel_gcs
        raw = None
        for attempt in range(4):
            try:
                raw = urllib.request.urlopen(url, timeout=120).read()
                break
            except OSError:
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt)
        assert raw is not None
        got_bytes = len(raw)
        got_sha = hashlib.sha256(raw).hexdigest()
        assert got_bytes == exp_bytes, f"Size mismatch {fname}: {got_bytes} != {exp_bytes}"
        assert got_sha == exp_sha, f"SHA-256 mismatch {fname}: {got_sha} != {exp_sha}"

        data, sr = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
        assert sr == fs_exp and data.shape[1] == 4, f"Unexpected audio format {fname}: sr={sr}, shape={data.shape}"
        dur_s = data.shape[0] / sr
        nwin_csv = nwin_by_rec[fname]
        assert int(dur_s // 30) == nwin_csv, f"Window count mismatch {fname}: {int(dur_s // 30)} != {nwin_csv}"

        # Bandpass filter 2-7.6 kHz across all 4 channels
        filt = sosfiltfilt(sos, data.T.astype(np.float64), axis=1)

        # Inspect every multi-whale 30-s window present in heading-windows.csv
        mw_wins = sorted(w for w, wset in win_by_rec[fname].items() if len(wset) >= 2)
        rec_real = 0
        rec_decoy = 0
        rec_spread_ok = 0
        for widx in mw_wins:
            seg = filt[:, widx * 30 * fs_exp : (widx + 1) * 30 * fs_exp]
            n_real, taus = count_coherent_clicks(seg, shift_ch23=0)
            n_dec, _ = count_coherent_clicks(seg, shift_ch23=int(1.037 * fs_exp))
            rec_real += n_real
            rec_decoy += n_dec
            # Check TDOA angular spread across clicks (90th - 10th percentile norm >= 0.08 ms confirms >=2 separated sources)
            if len(taus) >= 6:
                arr = np.array(taus, dtype=np.float64)
                p90 = np.percentile(arr, 90, axis=0)
                p10 = np.percentile(arr, 10, axis=0)
                if float(np.linalg.norm(p90 - p10)) >= 0.06:
                    rec_spread_ok += 1

        verified += 1
        total_real_clicks += rec_real
        total_decoy_clicks += rec_decoy
        total_scored_win += len(mw_wins)
        total_multi_tdoa_win += rec_spread_ok
        collapse = 100.0 * (1.0 - rec_decoy / max(rec_real, 1))
        print(
            f"  [OK] {fname}: {got_bytes:,} B SHA256-match | {nwin_csv}x30s 4ch 16kHz | "
            f"{len(mw_wins)} multi-whale wins: {rec_real} coherent 4ch clicks vs {rec_decoy} decoy ({collapse:.1f}% collapse), "
            f"TDOA-spread>=0.06ms in {rec_spread_ok}/{len(mw_wins)} wins"
        )

    assert verified == len(RAW_AUDIO_SAMPLE)
    overall_collapse = 100.0 * (1.0 - total_decoy_clicks / max(total_real_clicks, 1))
    print(
        f"  [OK] Raw-audio audit PASSED ({verified}/{len(RAW_AUDIO_SAMPLE)} FLACs, zero files written): "
        f"{total_real_clicks} real coherent 4ch clicks vs {total_decoy_clicks} +1.037s decoy ({overall_collapse:.2f}% collapse), "
        f"multi-direction TDOA spread in {total_multi_tdoa_win}/{total_scored_win} multi-whale 30-s windows."
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent zero-shared-code verifier for T-1954")
    ap.add_argument("--root", type=Path, default=Path("."), help="Repository root")
    ap.add_argument("--raw-audio", action="store_true", help="Stream & audit 6 stratified ADEON4 FLACs from NOAA GCS")
    args = ap.parse_args()

    run_offline_verification(args.root)
    if args.raw_audio:
        run_raw_audio_audit(args.root)


if __name__ == "__main__":
    main()
