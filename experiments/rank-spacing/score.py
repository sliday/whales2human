"""Frozen scorer for active horizontal rank-spacing regulation in foraging sperm whales (ADEON).

Tests whether a separated clicking neighbour's proximity (d_0 < 900 m) or closing motion predicts
a focal sperm whale's next 1-minute sideways velocity beyond its own prior sideways velocity and
the group's pooled past course.

Usage:
    python3 -I experiments/rank-spacing/score.py --self-test
    python3 -I experiments/rank-spacing/score.py --dev /path/to/adeon3_dev [--inject]
    python3 -I experiments/rank-spacing/score.py [--root .] [--inject] [--json OUT.json]
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

# Frozen physical and model constants (matching experiments/adeon/lander.py and heading.py)
DEPTH_M = {
    "ble": 868.0,
    "sav": 790.0,
    "wil": 460.0,
    "chb": 401.0,
    "jax": 317.0,
    "hat": 291.0,
    "vac": 212.0,
}
STEP_S = 30.0
SPREAD_MPS = 0.7
PRIOR_WEIGHT = 2.16
V_CLIP_MPS = 2.5

# Frozen eligibility and bin constants
H_MIN_M = 250.0
H_MAX_FOCAL_M = 2800.0
H_MAX_NEIGHBOUR_M = 3500.0
MIN_SEP_DEG = 5.0
MIN_DIST_M = 10.0
D_NEAR_M = 900.0
D_WIDE_MAX_M = 2200.0
D_DYN_MAX_M = 1200.0
L_KERNEL_M = 900.0

# Frozen inference constants
N_BOOT = 10000
N_FLIP = 10000
N_STRANGER = 1000
RNG_SEED = 20261223

# Pinned SHA-256 digests of repository input tables
PINNED_SHA256 = {
    "experiments/adeon/heading-windows.csv": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
    "experiments/adeon/heading-pairs.csv": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
    "experiments/adeon/season-windows.csv": "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8",
    "experiments/adeon/season-pairs.csv": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0",
    "experiments/adeon-listener.sha256": "ee7f5215a1c6d12bce6483acbab574eadf6fc68cc41eba87db31443c4e02f3e5",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_pins(root: Path) -> None:
    for rel, expected in PINNED_SHA256.items():
        p = root / rel
        if not p.exists():
            raise FileNotFoundError(f"Missing pinned input: {rel}")
        got = sha256_file(p)
        if got != expected:
            raise ValueError(f"SHA-256 mismatch for {rel}: expected {expected}, got {got}")


def load_pr1060_files(root: Path) -> set[str]:
    names: set[str] = set()
    p = root / "experiments/adeon-listener.sha256"
    if not p.exists():
        return names
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2 and parts[-1].endswith(".flac"):
            names.add(Path(parts[-1]).name)
    return names


def load_season_tables(win_path: Path, pair_path: Path, season_label: str):
    pairs: dict[tuple[str, int, int], float] = {}
    with pair_path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            a, b = int(r["whale_a"]), int(r["whale_b"])
            pairs[(r["recording"], min(a, b), max(a, b))] = float(r["degrees_apart"])

    by_rec: dict[str, dict[int, dict[int, tuple]]] = collections.defaultdict(lambda: collections.defaultdict(dict))
    rec_meta: dict[str, tuple[str, int, str]] = {}
    with win_path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rec = r["recording"]
            day = r["station_day"]
            st = day[:3]
            nw = int(r["windows"])
            rec_meta[rec] = (day, nw, season_label)
            rng_slant = float(r["range"])
            dep = float(r["depth"])
            brg = float(r["bearing"])
            spd = float(r["speed"])
            err = float(r["error"])
            h = math.sqrt(max(rng_slant * rng_slant - (DEPTH_M[st] - dep) ** 2, 0.0))
            by_rec[rec][int(r["whale"])][int(r["window"])] = (
                h * math.cos(brg),
                h * math.sin(brg),
                h,
                brg,
                spd,
                err,
                dep,
                rng_slant,
            )
    return by_rec, rec_meta, pairs


def axis_vec(brg: float) -> np.ndarray:
    return np.array([-math.sin(brg), math.cos(brg)], dtype=np.float64)


def whale_evidence(win_list: list[tuple]) -> tuple[np.ndarray, np.ndarray, int]:
    M = np.zeros((2, 2), dtype=np.float64)
    rhs = np.zeros(2, dtype=np.float64)
    for t in win_list:
        q = axis_vec(t[3])
        w = 1.0 / (t[5] * t[5] + SPREAD_MPS * SPREAD_MPS)
        M += w * np.outer(q, q)
        rhs += w * t[4] * q
    return M, rhs, len(win_list)


def extract_forecasts(
    by_rec: dict,
    rec_meta: dict,
    pairs: dict,
    *,
    step_k: int = 2,
    fut_len: int = 2,
    min_fut: int = 2,
    h_max_focal: float = H_MAX_FOCAL_M,
    min_deg: float = MIN_SEP_DEG,
    exclude_stations: set[str] | None = None,
    exclude_recs: set[str] | None = None,
):
    """Build strictly causal non-overlapping focal whale forecasts and full exclusion counts."""
    ex_st = exclude_stations or set()
    ex_rc = exclude_recs or set()
    excl = collections.Counter()
    rows: list[dict] = []

    for rec in sorted(by_rec):
        day, nw, season = rec_meta[rec]
        st = day[:3]
        if st in ex_st or rec in ex_rc:
            excl["excluded_by_subset"] += 1
            continue
        whales = by_rec[rec]
        wids = sorted(whales.keys())
        if len(wids) < 2:
            excl["single_whale_rec"] += 1
            continue

        for k in range(2, nw - fut_len + 1, step_k):
            # Pooled past group course strictly from windows in [max(0, k-8), k-1]
            M_all = np.eye(2, dtype=np.float64) * PRIOR_WEIGHT
            rhs_all = np.zeros(2, dtype=np.float64)
            for i in wids:
                pi_8 = [whales[i][t] for t in range(max(0, k - 8), k) if t in whales[i]]
                if len(pi_8) >= 2:
                    mi, ri, ni = whale_evidence(pi_8)
                    M_all += mi / ni
                    rhs_all += ri / ni
            U_all = np.linalg.solve(M_all, rhs_all)
            u_norm = float(np.linalg.norm(U_all))

            for b in wids:
                excl["candidate_focal_slots"] += 1
                pb_4 = [whales[b][t] for t in range(max(0, k - 4), k) if t in whales[b]]
                if len(pb_4) < 2:
                    excl["insufficient_past"] += 1
                    continue
                fb = [whales[b][t] for t in range(k, k + fut_len) if t in whales[b]]
                if len(fb) < min_fut:
                    excl["missing_followup"] += 1
                    continue
                hb = float(np.median([x[2] for x in pb_4]))
                if not (H_MIN_M < hb <= h_max_focal):
                    excl["out_of_range_B"] += 1
                    continue

                pb_8 = [whales[b][t] for t in range(max(0, k - 8), k) if t in whales[b]]
                px_b = float(np.median([x[0] for x in pb_4]))
                py_b = float(np.median([x[1] for x in pb_4]))
                brg_b = float(pb_4[-1][3])
                qb = axis_vec(brg_b)
                v_b_last = float(pb_4[-1][4])
                v_b_mean = float(np.mean([x[4] for x in pb_8]))
                v_b_past4 = float(np.mean([x[4] for x in pb_4]))
                v_b_next = float(np.clip(np.mean([x[4] for x in fb]), -V_CLIP_MPS, V_CLIP_MPS))
                err_next = math.sqrt(sum(x[5] * x[5] for x in fb)) / len(fb)
                w_prec = 1.0 / (err_next * err_next + SPREAD_MPS * SPREAD_MPS)
                v_grp_all = float(np.dot(U_all, qb))

                cands = []
                net_vec = np.zeros(2, dtype=np.float64)
                for a in wids:
                    if a == b:
                        continue
                    deg = pairs.get((rec, min(a, b), max(a, b)), -1.0)
                    if deg < min_deg:
                        continue
                    pa_4 = [whales[a][t] for t in range(max(0, k - 4), k) if t in whales[a]]
                    if len(pa_4) < 2:
                        continue
                    ha = float(np.median([x[2] for x in pa_4]))
                    if not (H_MIN_M < ha <= H_MAX_NEIGHBOUR_M):
                        continue
                    px_a = float(np.median([x[0] for x in pa_4]))
                    py_a = float(np.median([x[1] for x in pa_4]))
                    dp = np.array([px_a - px_b, py_a - py_b], dtype=np.float64)
                    d0 = float(np.hypot(dp[0], dp[1]))
                    if d0 < MIN_DIST_M:
                        continue
                    n_ba = dp / d0
                    alpha = float(np.dot(qb, n_ba))
                    qa = axis_vec(float(pa_4[-1][3]))
                    v_a_past = float(np.mean([x[4] for x in pa_4]))
                    dv_a = v_a_past - float(np.dot(U_all, qa))
                    c_a_res = dv_a * float(np.dot(qa, -n_ba))
                    par_a = dv_a * float(np.dot(qa, qb))
                    if u_norm > 0.15:
                        cos2th = math.cos(2.0 * (math.atan2(dp[1], dp[0]) - math.atan2(U_all[1], U_all[0])))
                    else:
                        cos2th = float("nan")
                    cands.append((d0, a, deg, alpha, c_a_res, par_a, cos2th))
                    net_vec += math.exp(-d0 / L_KERNEL_M) * n_ba

                if not cands:
                    excl["no_eligible_neighbour"] += 1
                    continue

                cands.sort(key=lambda x: (x[0], x[1]))
                d0, a0, deg0, alpha0, c_a0, par_a0, cos2th0 = cands[0]
                rows.append(
                    {
                        "season": season,
                        "station": st,
                        "day": day,
                        "rec": rec,
                        "b": b,
                        "a": a0,
                        "k": k,
                        "n_nb": len(cands),
                        "d0": d0,
                        "deg": deg0,
                        "alpha": alpha0,
                        "net_proj": float(np.dot(qb, net_vec)),
                        "c_a_res": c_a0,
                        "par_a": par_a0,
                        "cos2th": cos2th0,
                        "v_b_last": v_b_last,
                        "v_b_mean": v_b_mean,
                        "v_b_past4": v_b_past4,
                        "v_grp_all": v_grp_all,
                        "v_b_next": v_b_next,
                        "w_prec": w_prec,
                        "px_b": px_b,
                        "py_b": py_b,
                        "hb": hb,
                        "brg_b": brg_b,
                    }
                )
    return rows, dict(excl)


def weighted_lodo_fit(rows: list[dict], feat_keys: list[str], target_key: str = "v_b_next"):
    """Precision-weighted Leave-One-Station-Day-Out OLS predictions and residuals."""
    n = len(rows)
    days = np.array([r["day"] for r in rows])
    u_days = sorted(set(days))
    X = np.column_stack([np.ones(n)] + [[r[k] for r in rows] for k in feat_keys])
    y = np.array([r[target_key] for r in rows], dtype=np.float64)
    w = np.array([r["w_prec"] for r in rows], dtype=np.float64)
    sw = np.sqrt(w)
    pred = np.zeros(n, dtype=np.float64)
    for d in u_days:
        tr = days != d
        te = days == d
        beta, *_ = np.linalg.lstsq(X[tr] * sw[tr, None], y[tr] * sw[tr], rcond=None)
        pred[te] = X[te] @ beta
    return y - pred, pred


def cluster_slope_stats(
    days: np.ndarray,
    resid: np.ndarray,
    x: np.ndarray,
    w: np.ndarray,
    mask: np.ndarray,
    *,
    n_boot: int = N_BOOT,
    n_flip: int = N_FLIP,
    seed: int = RNG_SEED,
) -> dict:
    m = mask & np.isfinite(resid) & np.isfinite(x) & np.isfinite(w)
    n_obs = int(m.sum())
    u_days = [str(d) for d in sorted(set(days[m]))]
    n_days = len(u_days)
    if n_obs == 0 or n_days == 0:
        return {"n": 0, "n_days": 0, "est": None}

    num = np.array([(w[m & (days == d)] * resid[m & (days == d)] * x[m & (days == d)]).sum() for d in u_days], dtype=np.float64)
    den = np.array([(w[m & (days == d)] * x[m & (days == d)] ** 2).sum() for d in u_days], dtype=np.float64)
    valid = den > 0.0
    u_days = [d for d, v in zip(u_days, valid) if v]
    num, den = num[valid], den[valid]
    n_days = len(u_days)
    if n_days == 0 or den.sum() <= 0.0:
        return {"n": n_obs, "n_days": 0, "est": None}

    est = float(num.sum() / den.sum())
    day_slopes = num / den
    ge1 = den >= 1.0
    eq_day_mean = float(np.mean(day_slopes[ge1])) if ge1.any() else float(np.mean(day_slopes))
    n_days_ge1 = int(ge1.sum())
    shares = den / den.sum()
    top_idx = int(np.argmax(shares))
    max_day = u_days[top_idx]
    max_share = float(shares[top_idx])

    rng = np.random.default_rng(seed)
    idx = rng.integers(n_days, size=(n_boot, n_days))
    bs = num[idx].sum(1) / den[idx].sum(1)
    ci_lo, ci_hi = [float(v) for v in np.percentile(bs, [2.5, 97.5])]
    se_boot = float(np.std(bs, ddof=1))

    signs = rng.choice([-1.0, 1.0], size=(n_flip, n_days))
    flips = (signs * num[None, :]).sum(1) / den.sum()
    p_flip = float((1 + int((np.abs(flips) >= abs(est)).sum())) / (n_flip + 1))

    # Leave-one-station-day-out influence & drop-heaviest bootstrap CI
    lodo_vals = []
    if n_days >= 2:
        for i in range(n_days):
            lodo_vals.append(float((num.sum() - num[i]) / (den.sum() - den[i])))
        keep = np.arange(n_days) != top_idx
        idx_d = rng.integers(n_days - 1, size=(n_boot, n_days - 1))
        bs_d = num[keep][idx_d].sum(1) / den[keep][idx_d].sum(1)
        drop_max_est = float(num[keep].sum() / den[keep].sum())
        drop_max_ci = [float(v) for v in np.percentile(bs_d, [2.5, 97.5])]
    else:
        drop_max_est = None
        drop_max_ci = [None, None]

    return {
        "n": n_obs,
        "n_days": n_days,
        "sum_w_x2": float(den.sum()),
        "est": est,
        "ci95": [ci_lo, ci_hi],
        "half_width": float(0.5 * (ci_hi - ci_lo)),
        "se_boot": se_boot,
        "p_flip": p_flip,
        "eq_day_mean": eq_day_mean,
        "n_days_ge1": n_days_ge1,
        "pos_days": int((day_slopes > 0).sum()),
        "neg_days": int((day_slopes < 0).sum()),
        "max_day": max_day,
        "max_day_share": max_share,
        "lodo_range": [min(lodo_vals), max(lodo_vals)] if lodo_vals else [None, None],
        "drop_max_est": drop_max_est,
        "drop_max_ci95": drop_max_ci,
        "per_day": [
            {
                "day": d,
                "n": int((m & (days == d)).sum()),
                "sum_w_x2": float(den[i]),
                "share": float(shares[i]),
                "slope": float(day_slopes[i]),
            }
            for i, d in enumerate(u_days)
        ],
    }


def contrast_stats(
    days: np.ndarray,
    resid: np.ndarray,
    x: np.ndarray,
    w: np.ndarray,
    m_near: np.ndarray,
    m_wide: np.ndarray,
    *,
    n_boot: int = N_BOOT,
    n_flip: int = N_FLIP,
    seed: int = RNG_SEED + 1,
) -> dict:
    u_days = sorted(set(days[m_near | m_wide]))
    n_days = len(u_days)
    if n_days < 3:
        return {"n_days": n_days, "est": None}
    nn = np.array([(w[m_near & (days == d)] * resid[m_near & (days == d)] * x[m_near & (days == d)]).sum() for d in u_days])
    dn = np.array([(w[m_near & (days == d)] * x[m_near & (days == d)] ** 2).sum() for d in u_days])
    nw = np.array([(w[m_wide & (days == d)] * resid[m_wide & (days == d)] * x[m_wide & (days == d)]).sum() for d in u_days])
    dw = np.array([(w[m_wide & (days == d)] * x[m_wide & (days == d)] ** 2).sum() for d in u_days])
    if dn.sum() <= 0 or dw.sum() <= 0:
        return {"n_days": n_days, "est": None}
    est = float(nw.sum() / dw.sum() - nn.sum() / dn.sum())
    rng = np.random.default_rng(seed)
    idx = rng.integers(n_days, size=(n_boot, n_days))
    dn_b = dn[idx].sum(1)
    dw_b = dw[idx].sum(1)
    ok = (dn_b > 0) & (dw_b > 0)
    bs = nw[idx][ok].sum(1) / dw_b[ok] - nn[idx][ok].sum(1) / dn_b[ok]
    ci_lo, ci_hi = [float(v) for v in np.percentile(bs, [2.5, 97.5])]
    # Sign-flip of per-day contrast contribution holding denominators fixed
    # Linearized influence per day: nw_d / dw_tot - nn_d / dn_tot
    contrib = nw / dw.sum() - nn / dn.sum()
    signs = rng.choice([-1.0, 1.0], size=(n_flip, n_days))
    flips = (signs * contrib[None, :]).sum(1)
    p_flip = float((1 + int((np.abs(flips) >= abs(est)).sum())) / (n_flip + 1))
    return {"n_days": n_days, "est": est, "ci95": [ci_lo, ci_hi], "p_flip": p_flip}


def stranger_control(
    rows: list[dict],
    resid: np.ndarray,
    d_lo: float,
    d_hi: float,
    obs_est: float,
    *,
    n_draws: int = N_STRANGER,
    seed: int = RNG_SEED + 2,
) -> dict:
    """Pair each focal B (that itself lies in [d_lo, d_hi) in the real data) with a random whale
    position from a DIFFERENT station-day in the same lander frame falling in [d_lo, d_hi)."""
    days = np.array([r["day"] for r in rows])
    d0 = np.array([r["d0"] for r in rows])
    w = np.array([r["w_prec"] for r in rows])
    pts = np.array([[r["px_b"], r["py_b"]] for r in rows], dtype=np.float64)
    brgs = np.array([r["brg_b"] for r in rows], dtype=np.float64)
    qbs = np.stack([-np.sin(brgs), np.cos(brgs)], axis=-1)

    elig_idx = np.flatnonzero((d0 >= d_lo) & (d0 < d_hi))
    cands_per_i = []
    for i in elig_idx:
        other = np.flatnonzero(days != days[i])
        if not len(other):
            continue
        dp = pts[other] - pts[i]
        dist = np.hypot(dp[:, 0], dp[:, 1])
        ok = (dist >= max(d_lo, MIN_DIST_M)) & (dist < d_hi)
        if ok.any():
            alphas = (dp[ok] / dist[ok, None]) @ qbs[i]
            cands_per_i.append((int(i), alphas))

    if not cands_per_i:
        return {"n_elig": 0, "mean": None, "sd": None, "delta": None, "p_two_sided": None}

    rng = np.random.default_rng(seed)
    draws = np.empty(n_draws, dtype=np.float64)
    for t in range(n_draws):
        num = 0.0
        den = 0.0
        for i, alphas in cands_per_i:
            a = float(alphas[rng.integers(len(alphas))])
            num += w[i] * resid[i] * a
            den += w[i] * a * a
        draws[t] = num / den if den > 0 else np.nan
    draws = draws[np.isfinite(draws)]
    mean_s = float(np.mean(draws))
    sd_s = float(np.std(draws, ddof=1))
    delta = float(obs_est - mean_s)
    p_two = float((1 + int((np.abs(draws - mean_s) >= abs(delta)).sum())) / (len(draws) + 1))
    return {
        "n_elig": len(cands_per_i),
        "n_in_bin": int(len(elig_idx)),
        "mean": mean_s,
        "sd": sd_s,
        "delta": delta,
        "p_two_sided": p_two,
    }


def lodo_mse_gain(rows: list[dict]) -> dict:
    """Compare LODO precision-weighted MSE of M0 vs M1 (adding I(d0<900)*alpha and I(900<=d0<2200)*alpha)."""
    days = np.array([r["day"] for r in rows])
    u_days = sorted(set(days))
    n = len(rows)
    d0 = np.array([r["d0"] for r in rows])
    alpha = np.array([r["alpha"] for r in rows])
    y = np.array([r["v_b_next"] for r in rows])
    w = np.array([r["w_prec"] for r in rows])
    sw = np.sqrt(w)

    X0 = np.column_stack([np.ones(n), [r["v_b_last"] for r in rows], [r["v_b_mean"] for r in rows], [r["v_grp_all"] for r in rows]])
    f_near = np.where(d0 < D_NEAR_M, alpha, 0.0)
    f_wide = np.where((d0 >= D_NEAR_M) & (d0 < D_WIDE_MAX_M), alpha, 0.0)
    X1 = np.column_stack([X0, f_near, f_wide])

    e0 = np.zeros(n)
    e1 = np.zeros(n)
    for d in u_days:
        tr, te = days != d, days == d
        b0, *_ = np.linalg.lstsq(X0[tr] * sw[tr, None], y[tr] * sw[tr], rcond=None)
        b1, *_ = np.linalg.lstsq(X1[tr] * sw[tr, None], y[tr] * sw[tr], rcond=None)
        e0[te] = y[te] - X0[te] @ b0
        e1[te] = y[te] - X1[te] @ b1

    mse0 = float(np.sum(w * e0 * e0) / np.sum(w))
    mse1 = float(np.sum(w * e1 * e1) / np.sum(w))
    gain = mse0 - mse1
    # Per-day gain counts
    day_gains = []
    for d in u_days:
        m = days == d
        g = float(np.sum(w[m] * (e0[m] ** 2 - e1[m] ** 2)) / np.sum(w[m]))
        day_gains.append(g)
    return {
        "mse_m0": mse0,
        "mse_m1": mse1,
        "mse_gain": gain,
        "pct_gain": float(100.0 * gain / mse0) if mse0 > 0 else 0.0,
        "days_improved": int(sum(g > 0 for g in day_gains)),
        "n_days": len(u_days),
    }


def evaluate_cohort(rows: list[dict], excl: dict, label: str, *, run_strangers: bool = True) -> dict:
    days = np.array([r["day"] for r in rows])
    d0 = np.array([r["d0"] for r in rows])
    alpha = np.array([r["alpha"] for r in rows])
    net_p = np.array([r["net_proj"] for r in rows])
    c_a = np.array([r["c_a_res"] for r in rows])
    cos2 = np.array([r["cos2th"] for r in rows])
    w = np.array([r["w_prec"] for r in rows])

    res_m0, pred_m0 = weighted_lodo_fit(rows, ["v_b_last", "v_b_mean", "v_grp_all"], "v_b_next")
    res_grp, _ = weighted_lodo_fit(rows, ["v_grp_all"], "v_b_next")
    res_pre, _ = weighted_lodo_fit(rows, ["v_grp_all"], "v_b_past4")
    res_dyn, _ = weighted_lodo_fit(rows, ["v_b_last", "v_b_mean", "v_grp_all", "par_a"], "v_b_next")

    m_near = d0 < D_NEAR_M
    m_wide = (d0 >= D_NEAR_M) & (d0 < D_WIDE_MAX_M)
    m_dyn = d0 < D_DYN_MAX_M

    near_stat = cluster_slope_stats(days, res_m0, alpha, w, m_near, seed=RNG_SEED)
    wide_stat = cluster_slope_stats(days, res_m0, alpha, w, m_wide, seed=RNG_SEED + 10)
    contrast = contrast_stats(days, res_m0, alpha, w, m_near, m_wide, seed=RNG_SEED + 20)
    kernel_stat = cluster_slope_stats(days, res_m0, net_p, w, np.ones(len(rows), bool), seed=RNG_SEED + 30)
    dyn_stat = cluster_slope_stats(days, res_dyn, alpha * c_a, w, m_dyn, seed=RNG_SEED + 40)

    grp_near = cluster_slope_stats(days, res_grp, alpha, w, m_near, seed=RNG_SEED + 50)
    pre_near = cluster_slope_stats(days, res_pre, alpha, w, m_near, seed=RNG_SEED + 60)
    inline_stat = cluster_slope_stats(days, res_m0, alpha, w, (d0 < D_DYN_MAX_M) & (cos2 > 0), seed=RNG_SEED + 70)
    abreast_stat = cluster_slope_stats(days, res_m0, alpha, w, (d0 < D_DYN_MAX_M) & (cos2 < 0), seed=RNG_SEED + 80)

    bins = {}
    for bl, lo, hi in [("<600m", 0.0, 600.0), ("600-900m", 600.0, 900.0), ("900-1500m", 900.0, 1500.0), ("1500-2200m", 1500.0, 2200.0)]:
        bins[bl] = cluster_slope_stats(days, res_m0, alpha, w, (d0 >= lo) & (d0 < hi), seed=RNG_SEED + int(lo))

    stranger = (
        stranger_control(rows, res_m0, MIN_DIST_M, D_NEAR_M, near_stat["est"], seed=RNG_SEED + 90)
        if (run_strangers and near_stat.get("est") is not None)
        else None
    )
    mse = lodo_mse_gain(rows)

    # Top 10 largest residual misses in primary near bin
    misses = []
    near_idx = np.flatnonzero(m_near)
    if len(near_idx):
        order = near_idx[np.argsort(-np.abs(res_m0[near_idx] * alpha[near_idx]))[:10]]
        for i in order:
            r = rows[int(i)]
            misses.append(
                {
                    "day": r["day"],
                    "rec": r["rec"],
                    "b": r["b"],
                    "a": r["a"],
                    "k": r["k"],
                    "d0": round(r["d0"], 1),
                    "alpha": round(r["alpha"], 3),
                    "v_pred": round(float(pred_m0[i]), 3),
                    "v_next": round(r["v_b_next"], 3),
                    "resid": round(float(res_m0[i]), 3),
                }
            )

    return {
        "label": label,
        "n_total": len(rows),
        "n_recs": len({r["rec"] for r in rows}),
        "n_days": len(set(days)),
        "exclusions": excl,
        "m0_rmse": float(math.sqrt(np.sum(w * res_m0 * res_m0) / np.sum(w))),
        "s_near": near_stat,
        "s_wide": wide_stat,
        "contrast_wide_minus_near": contrast,
        "s_kernel": kernel_stat,
        "gamma_dyn_close": dyn_stat,
        "grp_only_near": grp_near,
        "pre_cue_near": pre_near,
        "inline_lt1200": inline_stat,
        "abreast_lt1200": abreast_stat,
        "distance_bins": bins,
        "stranger_near": stranger,
        "lodo_mse": mse,
        "top_near_misses": misses,
    }


def inject_raw_tracks(
    by_rec: dict,
    pairs: dict,
    *,
    mode: str,
    s_rep: float,
    d_rep: float = D_NEAR_M,
    range_noise: float = 0.15,
    seed: int = 0,
):
    """Inject physical steering velocity s_rep (m/s along n_{B->A}) into raw 30-s tracks with
    per-whale multiplicative 15% range noise.
    mode='persistent': adds s_rep to EVERY 30-s window where nearest neighbour is within d_rep.
    mode='reactive': adds s_rep only to windows at even-to-odd forecast target blocks (simulating new onset at k).
    """
    rng = np.random.default_rng(seed)
    out = collections.defaultdict(lambda: collections.defaultdict(dict))
    for rec, whales in by_rec.items():
        wids = sorted(whales.keys())
        r_mult = {w: max(0.5, 1.0 + float(rng.normal(0.0, range_noise))) for w in wids}
        for b in wids:
            for t, tup in whales[b].items():
                pxb, pyb, hb, brgb, spd, err, dep, rsl = tup
                qb = axis_vec(brgb)
                cands = []
                for a in wids:
                    if a == b or pairs.get((rec, min(a, b), max(a, b)), -1.0) < MIN_SEP_DEG:
                        continue
                    atup = whales[a].get(t) or whales[a].get(t - 1)
                    if atup is None:
                        continue
                    dp = np.array([atup[0] - pxb, atup[1] - pyb], dtype=np.float64)
                    dist = float(np.hypot(dp[0], dp[1]))
                    if dist >= MIN_DIST_M:
                        cands.append((dist, dp / dist))
                dv = 0.0
                if cands:
                    cands.sort(key=lambda x: x[0])
                    dist0, n_ba = cands[0]
                    if dist0 < d_rep:
                        if mode == "persistent":
                            dv = s_rep * float(np.dot(qb, n_ba))
                        elif mode == "reactive":
                            # Only affect target half-blocks t % 4 in (2, 3) to test non-carried-over onset
                            if (t % 4) in (2, 3):
                                dv = s_rep * float(np.dot(qb, n_ba))
                new_spd = float(np.clip(spd + dv, -3.5, 3.5))
                out[rec][b][t] = (pxb * r_mult[b], pyb * r_mult[b], hb * r_mult[b], brgb, new_spd, err, dep, rsl * r_mult[b])
    return out


def run_injection_audit(by_rec: dict, rec_meta: dict, pairs: dict, base_est: float, reps: int = 12) -> list[dict]:
    """Real-track planted-force sensitivity under 15% multiplicative per-whale range noise.
    - 'reactive': injects physical steering s_rep * alpha_true into target v_b_next only (new onset at k),
      while perturbing all observed whale positions by 15% per-whale range noise.
    - 'persistent': injects physical steering s_rep * alpha_true into EVERY raw 30-s window (past & future)
      plus 15% range noise, measuring recovery after M0 subtracts B's own past velocity.
    """
    out = []
    # Precompute true unperturbed nearest-neighbour distance & alpha per (rec, b, k)
    base_rows, _ = extract_forecasts(by_rec, rec_meta, pairs)
    true_geom = {(r["rec"], r["b"], r["k"]): (r["d0"], r["alpha"]) for r in base_rows}

    for mode, s_rep in [("reactive", -0.25), ("reactive", +0.25), ("persistent", -0.20), ("persistent", -0.30), ("persistent", -0.40)]:
        deltas = []
        sig_count = 0
        for sd in range(reps):
            if mode == "persistent":
                mod = inject_raw_tracks(by_rec, pairs, mode="persistent", s_rep=s_rep, d_rep=D_NEAR_M, range_noise=0.15, seed=100 + sd)
                rows_m, _ = extract_forecasts(mod, rec_meta, pairs)
            else:
                # Perturb observed positions by 15% range noise (s_rep=0 on past), then inject s_rep on target v_b_next using true geometry
                mod = inject_raw_tracks(by_rec, pairs, mode="persistent", s_rep=0.0, d_rep=D_NEAR_M, range_noise=0.15, seed=100 + sd)
                rows_m, _ = extract_forecasts(mod, rec_meta, pairs)
                for r in rows_m:
                    tg = true_geom.get((r["rec"], r["b"], r["k"]))
                    if tg is not None and tg[0] < D_NEAR_M:
                        r["v_b_next"] = float(np.clip(r["v_b_next"] + s_rep * tg[1], -V_CLIP_MPS, V_CLIP_MPS))
            res_m, _ = weighted_lodo_fit(rows_m, ["v_b_last", "v_b_mean", "v_grp_all"])
            st = cluster_slope_stats(
                np.array([r["day"] for r in rows_m]), res_m,
                np.array([r["alpha"] for r in rows_m]), np.array([r["w_prec"] for r in rows_m]),
                np.array([r["d0"] for r in rows_m]) < D_NEAR_M, n_boot=500, n_flip=500, seed=sd,
            )
            deltas.append(st["est"] - base_est)
            if st["p_flip"] < 0.025:
                sig_count += 1
        out.append(
            {
                "mode": mode,
                "s_rep_mps": s_rep,
                "mean_delta_mps": float(np.mean(deltas)),
                "recovery_pct": float(100.0 * np.mean(deltas) / s_rep),
                "detect_p025_pct": float(100.0 * sig_count / reps),
            }
        )
    return out


def decide_verdict(pooled: dict, s4: dict, s2: dict, inj: list[dict] | None = None) -> tuple[str, list[str]]:
    """Apply frozen pre-registered decision rules strictly without modification."""
    reasons = []
    sn = pooled["s_near"]
    n_days = sn.get("n_days", 0)
    n_obs = sn.get("n", 0)
    hw = sn.get("half_width")
    est = sn.get("est")
    ci = sn.get("ci95")
    pf = sn.get("p_flip")
    stranger = pooled.get("stranger_near")

    # 1. Support floor
    support_ok = (n_days >= 20) and (n_obs >= 200) and (hw is not None) and (hw <= 0.15)
    if not support_ok:
        reasons.append(f"Support floor missed: n_days={n_days} (need>=20), n={n_obs} (need>=200), half_width={hw}")
    if inj is not None:
        r_neg = [x for x in inj if x["mode"] == "reactive" and x["s_rep_mps"] == -0.25]
        p_neg = [x for x in inj if x["mode"] == "persistent" and x["s_rep_mps"] == -0.30]
        if r_neg and r_neg[0]["mean_delta_mps"] > -0.15:
            support_ok = False
            reasons.append(f"Injection validity missed: reactive -0.25 gave {r_neg[0]['mean_delta_mps']:+.3f} (need <= -0.15)")
        if p_neg and p_neg[0]["mean_delta_mps"] > -0.07:
            support_ok = False
            reasons.append(f"Injection validity missed: persistent -0.30 gave {p_neg[0]['mean_delta_mps']:+.3f} (need <= -0.07)")

    if not support_ok:
        return "INCONCLUSIVE (underpowered)", reasons

    # 2. Check PASS criteria
    ci_excl_0 = (ci[0] > 0.0) or (ci[1] < 0.0)
    p_ok = pf < 0.025
    str_ok = (
        stranger is not None
        and stranger.get("delta") is not None
        and abs(stranger["delta"]) > 0.06
        and (stranger["delta"] * est > 0.0)
    )
    e4 = s4["s_near"].get("est")
    e2 = s2["s_near"].get("est")
    seasons_agree = (e4 is not None) and (e2 is not None) and (e4 * e2 > 0.0) and (e4 * est > 0.0)
    dci = sn.get("drop_max_ci95")
    dest = sn.get("drop_max_est")
    drop_ok = (dest is not None) and (dest * est > 0.0) and ((dci[0] > 0.0) or (dci[1] < 0.0))

    if ci_excl_0 and p_ok and str_ok and seasons_agree and drop_ok:
        reasons.append("All frozen PASS criteria met (p_flip<0.025, 95% CI excludes 0, stranger control, season consistency, drop-heaviest-day)")
        return "PASS (active spacing supported)", reasons

    # 3. Check FAIL vs INCONCLUSIVE
    within_band = (ci[0] >= -0.15) and (ci[1] <= 0.15)
    if not ci_excl_0:
        reasons.append(f"95% CI [{ci[0]:+.3f}, {ci[1]:+.3f}] includes 0")
    if not p_ok:
        reasons.append(f"p_flip={pf:.4f} >= 0.025")
    if not str_ok:
        reasons.append(f"Stranger-adjusted delta={stranger['delta'] if stranger else None} fails >0.06 same-sign gate")
    if not seasons_agree:
        reasons.append(f"Seasons do not agree in sign (ADEON4={e4}, ADEON2={e2})")
    if not drop_ok:
        reasons.append(f"Drop-heaviest-day fails ({dest}, CI {dci})")

    if within_band:
        return "FAIL (active spacing not supported; 95% CI inside +-0.15 m/s)", reasons
    return "INCONCLUSIVE (CI extends outside +-0.15 m/s)", reasons


def run_self_test() -> None:
    """Offline synthetic verification of geometry, zero-bias null, and planted-force detection."""
    rng = np.random.default_rng(42)

    def make_synth(s_rep: float):
        by_rec = collections.defaultdict(lambda: collections.defaultdict(dict))
        rec_meta = {}
        pairs = {}
        for d in range(24):
            day = f"ble202501{d+1:02d}"
            for r in range(3):
                rec = f"SYN_{day}_{r}.flac"
                rec_meta[rec] = (day, 16, "SYN")
                U = rng.normal(0, 0.5, 2)
                # Two whales 500 m apart in azimuth at h=1200 m
                base_ang = rng.uniform(-math.pi, math.pi)
                h0 = 1200.0
                pos = np.array([[h0 * math.cos(base_ang), h0 * math.sin(base_ang)],
                                [h0 * math.cos(base_ang + 0.42), h0 * math.sin(base_ang + 0.42)]])
                pairs[(rec, 0, 1)] = 24.0
                for t in range(16):
                    for b in (0, 1):
                        a = 1 - b
                        dp = pos[a] - pos[b]
                        dist = float(np.hypot(dp[0], dp[1]))
                        n_ba = dp / dist
                        brg = math.atan2(pos[b, 1], pos[b, 0])
                        q = axis_vec(brg)
                        # Reactive repulsion on future half-blocks or persistent
                        dv = s_rep * float(np.dot(q, n_ba)) if t >= 6 else 0.0
                        v_side = float(np.dot(U, q)) + float(rng.normal(0, 0.35)) + dv
                        slant = math.hypot(float(np.hypot(pos[b, 0], pos[b, 1])), DEPTH_M["ble"] - 500.0)
                        by_rec[rec][b][t] = (pos[b, 0], pos[b, 1], float(np.hypot(pos[b, 0], pos[b, 1])), brg, v_side, 0.15, 500.0, slant)
        return by_rec, rec_meta, pairs

    # 1. Null world
    b0, m0, p0 = make_synth(0.0)
    rows0, _ = extract_forecasts(b0, m0, p0)
    ev0 = evaluate_cohort(rows0, {}, "SYN_NULL", run_strangers=True)
    assert ev0["s_near"]["n"] > 200, ev0["s_near"]
    assert abs(ev0["s_near"]["est"]) < 0.10, f"Null biased: {ev0['s_near']}"

    # 2. Planted repulsion -0.35 m/s (persistent for t >= 6 -> M0 absorbs ~70%, leaving ~-0.10 m/s at >10 sigma)
    b1, m1, p1 = make_synth(-0.35)
    rows1, _ = extract_forecasts(b1, m1, p1)
    ev1 = evaluate_cohort(rows1, {}, "SYN_REP", run_strangers=False)
    assert ev1["s_near"]["est"] < -0.07 and ev1["s_near"]["p_flip"] < 0.005 and ev1["s_near"]["neg_days"] >= 22, f"Planted rep missed: {ev1['s_near']}"

    # 3. Planted attraction +0.35 m/s
    b2, m2, p2 = make_synth(+0.35)
    rows2, _ = extract_forecasts(b2, m2, p2)
    ev2 = evaluate_cohort(rows2, {}, "SYN_ATT", run_strangers=False)
    assert ev2["s_near"]["est"] > +0.07 and ev2["s_near"]["p_flip"] < 0.005 and ev2["s_near"]["pos_days"] >= 22, f"Planted att missed: {ev2['s_near']}"

    print(
        f"SELF-TEST PASS: null={ev0['s_near']['est']:+.3f} (p={ev0['s_near']['p_flip']:.3f}), "
        f"rep(-0.35)={ev1['s_near']['est']:+.3f} (p={ev1['s_near']['p_flip']:.4f}), "
        f"att(+0.35)={ev2['s_near']['est']:+.3f} (p={ev2['s_near']['p_flip']:.4f})"
    )


def print_summary(res: dict) -> None:
    sn = res["s_near"]
    sw = res["s_wide"]
    ct = res["contrast_wide_minus_near"]
    sk = res["s_kernel"]
    gd = res["gamma_dyn_close"]
    st = res["stranger_near"]
    ms = res["lodo_mse"]
    print(f"\n=== {res['label']} ===")
    print(f"Total focal 1-min forecasts: {res['n_total']} across {res['n_recs']} recs, {res['n_days']} station-days | M0 RMSE={res['m0_rmse']:.4f} m/s")
    print(f"Exclusions: {res['exclusions']}")
    if sn.get("est") is not None:
        print(
            f"PRIMARY s_near (d<900m): {sn['est']:+.4f} m/s  95% CI [{sn['ci95'][0]:+.4f}, {sn['ci95'][1]:+.4f}] "
            f"p_flip={sn['p_flip']:.4f} | n={sn['n']}, {sn['n_days']}d (pos={sn['pos_days']}, neg={sn['neg_days']}), "
            f"eq_day={sn['eq_day_mean']:+.4f}, max_day={sn['max_day']} ({sn['max_day_share']:.1%}), "
            f"drop_max={sn['drop_max_est']:+.4f} [{sn['drop_max_ci95'][0]:+.4f}, {sn['drop_max_ci95'][1]:+.4f}]"
        )
    if st and st.get("mean") is not None:
        print(f"Stranger control (d<900m): mean={st['mean']:+.4f} (sd={st['sd']:.4f}, n={st['n_elig']}/{st['n_in_bin']}) -> delta={st['delta']:+.4f}, p_stranger={st['p_two_sided']:.4f}")
    if sw.get("est") is not None:
        print(f"s_wide (900-2200m):      {sw['est']:+.4f} m/s  95% CI [{sw['ci95'][0]:+.4f}, {sw['ci95'][1]:+.4f}] p_flip={sw['p_flip']:.4f} (n={sw['n']}, {sw['n_days']}d)")
    if ct.get("est") is not None:
        print(f"Contrast (wide - near):  {ct['est']:+.4f} m/s  95% CI [{ct['ci95'][0]:+.4f}, {ct['ci95'][1]:+.4f}] p_flip={ct['p_flip']:.4f}")
    if sk.get("est") is not None:
        print(f"Net kernel (L=900m):     {sk['est']:+.4f} m/s  95% CI [{sk['ci95'][0]:+.4f}, {sk['ci95'][1]:+.4f}] p_flip={sk['p_flip']:.4f}")
    if gd.get("est") is not None:
        print(f"Dynamic A-closing:       {gd['est']:+.4f}      95% CI [{gd['ci95'][0]:+.4f}, {gd['ci95'][1]:+.4f}] p_flip={gd['p_flip']:.4f} (n={gd['n']}, {gd['n_days']}d)")
    if res["grp_only_near"].get("est") is not None and res["pre_cue_near"].get("est") is not None:
        g, p = res["grp_only_near"], res["pre_cue_near"]
        print(f"Course-only near:        future={g['est']:+.4f} [{g['ci95'][0]:+.4f},{g['ci95'][1]:+.4f}] | pre-cue={p['est']:+.4f} [{p['ci95'][0]:+.4f},{p['ci95'][1]:+.4f}]")
    if res["inline_lt1200"].get("est") is not None and res["abreast_lt1200"].get("est") is not None:
        il, ab = res["inline_lt1200"], res["abreast_lt1200"]
        print(f"Rank geometry (d<1200m): inline={il['est']:+.4f} (n={il['n']}, {il['n_days']}d, p={il['p_flip']:.3f}) | abreast={ab['est']:+.4f} (n={ab['n']}, {ab['n_days']}d, p={ab['p_flip']:.3f})")
    print(f"LODO weighted MSE:       M0={ms['mse_m0']:.5f} -> M1={ms['mse_m1']:.5f} (gain={ms['mse_gain']:+.5f}, {ms['pct_gain']:+.2f}%, {ms['days_improved']}/{ms['n_days']} days improved)")
    print("Distance bins (M0_res):", " | ".join(
        f"{k}: {v['est']:+.3f} (n={v['n']})" if v.get("est") is not None else f"{k}: n=0"
        for k, v in res["distance_bins"].items()
    ))


def main() -> int:
    ap = argparse.ArgumentParser(description="Frozen scorer for ADEON sperm whale horizontal rank-spacing regulation.")
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--dev", type=Path, default=None, help="Directory with dev-windows.csv and dev-pairs.csv (ADEON3 dev only)")
    ap.add_argument("--inject", action="store_true", help="Run raw-track planted-force sensitivity audit")
    ap.add_argument("--json", type=Path, default=None, help="Write full structured output JSON outside checkout")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    if args.dev is not None:
        by_rec, rec_meta, pairs = load_season_tables(args.dev / "dev-windows.csv", args.dev / "dev-pairs.csv", "ADEON3_DEV")
        rows, excl = extract_forecasts(by_rec, rec_meta, pairs)
        res = evaluate_cohort(rows, excl, "ADEON3 (2018-2019 BLE DEV)")
        print_summary(res)
        if args.inject:
            inj = run_injection_audit(by_rec, rec_meta, pairs, res["s_near"]["est"])
            print("\nPlanted-force audit (ADEON3 DEV, 15% range noise):")
            for item in inj:
                print(f"  {item['mode']:10s} s={item['s_rep_mps']:+.2f} -> delta={item['mean_delta_mps']:+.4f} ({item['recovery_pct']:.1f}%), p<0.025 in {item['detect_p025_pct']:.0f}%")
            res["injection"] = inj
        if args.json:
            args.json.write_text(json.dumps(res, indent=2), encoding="utf-8")
        return 0

    root = args.root.resolve()
    verify_pins(root)
    pr1060_recs = load_pr1060_files(root)

    by4, m4, p4 = load_season_tables(root / "experiments/adeon/heading-windows.csv", root / "experiments/adeon/heading-pairs.csv", "ADEON4_2019_2020")
    by2, m2, p2 = load_season_tables(root / "experiments/adeon/season-windows.csv", root / "experiments/adeon/season-pairs.csv", "ADEON2_2017_2018")

    # Merge seasons (distinct recording filenames & station-days verified explicitly)
    overlap_recs = set(by4) & set(by2)
    overlap_days = {v[0] for v in m4.values()} & {v[0] for v in m2.values()}
    assert not overlap_recs and not overlap_days, f"Season overlap: {overlap_recs} {overlap_days}"
    by_all = {**by4, **by2}
    m_all = {**m4, **m2}
    p_all = {**p4, **p2}

    rows4, ex4 = extract_forecasts(by4, m4, p4)
    rows2, ex2 = extract_forecasts(by2, m2, p2)
    rows_all, ex_all = extract_forecasts(by_all, m_all, p_all)

    res_all = evaluate_cohort(rows_all, ex_all, "POOLED HOLDOUT (ADEON4 2019-2020 + ADEON2 2017-2018)")
    res4 = evaluate_cohort(rows4, ex4, "ADEON4 (2019-2020)")
    res2 = evaluate_cohort(rows2, ex2, "ADEON2 (2017-2018)")

    # Pre-registered sensitivity checks on pooled holdout
    sens = {}
    for sname, kw in [
        ("strict_15deg", dict(min_deg=15.0)),
        ("exclude_chb", dict(exclude_stations={"chb"})),
        ("exclude_pr1060", dict(exclude_recs=pr1060_recs)),
        ("horizon_2min", dict(step_k=4, fut_len=4, min_fut=2)),
        ("full_range_3500m", dict(h_max_focal=3500.0)),
    ]:
        rs, exs = extract_forecasts(by_all, m_all, p_all, **kw)
        ev = evaluate_cohort(rs, exs, f"SENSITIVITY: {sname}", run_strangers=False)
        sens[sname] = {
            "n_total": ev["n_total"],
            "n_days": ev["n_days"],
            "s_near": {k: ev["s_near"].get(k) for k in ("n", "n_days", "est", "ci95", "p_flip", "eq_day_mean")},
            "s_wide": {k: ev["s_wide"].get(k) for k in ("n", "n_days", "est", "ci95", "p_flip")},
            "contrast": ev["contrast_wide_minus_near"],
        }

    inj = run_injection_audit(by_all, m_all, p_all, res_all["s_near"]["est"]) if args.inject else None
    verdict, reasons = decide_verdict(res_all, res4, res2, inj)

    print_summary(res_all)
    print_summary(res4)
    print_summary(res2)

    print("\n=== SENSITIVITY CHECKS (POOLED HOLDOUT) ===")
    for sname, sv in sens.items():
        sn = sv["s_near"]
        print(
            f"  {sname:18s}: s_near={sn['est']:+.4f} [{sn['ci95'][0]:+.4f},{sn['ci95'][1]:+.4f}] "
            f"p={sn['p_flip']:.4f} (n={sn['n']}, {sn['n_days']}d) | contrast={sv['contrast']['est']:+.4f}"
        )

    if inj is not None:
        print("\n=== PLANTED-FORCE AUDIT (POOLED HOLDOUT, 15% RANGE NOISE) ===")
        for item in inj:
            print(f"  {item['mode']:10s} s={item['s_rep_mps']:+.2f} -> delta={item['mean_delta_mps']:+.4f} ({item['recovery_pct']:.1f}%), p<0.025 in {item['detect_p025_pct']:.0f}%")

    print(f"\nVERDICT: {verdict}")
    for r in reasons:
        print(f"  - {r}")

    if args.json:
        payload = {
            "verdict": verdict,
            "reasons": reasons,
            "pooled": res_all,
            "adeon4": res4,
            "adeon2": res2,
            "sensitivities": sens,
            "injection": inj,
        }
        args.json.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
