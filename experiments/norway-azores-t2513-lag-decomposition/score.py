"""Decompose T-2513 even-lag contrast, zero-dead-zone phase continuity, and r1..r6 shape
across Norway (S243C) amplitude strata/CV controls and Azores (sw17_196a).
"""
import argparse
import hashlib
import io
import json
import os
import re
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

for _v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np
from scipy.io import loadmat

S243C_DIGESTS = (
    "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
)
AZ_DIGEST = "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2"
S243C_FIELDS = ("sfromtot", "ppeak", "sel90", "clipped")
ECHO_4 = frozenset(("sw09_142a", "sw09_153a", "sw09_160a", "sw16_136a"))
SEED = 20261224
N_FLIPS = 999
N_BOOT_S243C = 10_000
N_BOOT_AZ = 2_000
RIDGE_LAMBDA = 1e-6
QUANTILES = np.array([1, 2, 3, 4, 5], dtype=float) / 6.0

DESIGN = np.column_stack((np.ones(16), np.arange(16, dtype=float)))
Q16 = np.eye(16) - DESIGN @ np.linalg.pinv(DESIGN)
PARITY = np.tile([1.0, -1.0], 8)
CONTRAST = np.array([1.0, -4.0, 6.0, -4.0, 1.0]) / 16.0
METRIC_NAMES = (
    "primary",
    "cross_half_sign_nodz",
    "cross_half_prod",
    "lag_contrast",
    "r1",
    "r2",
    "r3",
    "r4",
    "r5",
    "r6",
)


def sha256_file(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fast(gaps: np.ndarray) -> bool:
    return bool(np.all((gaps >= 0.012) & (gaps <= 0.100)))


def parity_level(level: np.ndarray) -> float:
    return float(abs(level[::2].mean() - level[1::2].mean()))


def metrics_for_window(gaps: np.ndarray) -> np.ndarray:
    """Return 10 metrics for a 33-gap window using exact T-2513 halves (0..15, 17..32)."""
    logs = np.log(gaps)
    halves = np.stack((logs[:16], logs[17:]), axis=1)  # (16, 2)
    resid = Q16 @ halves
    r1, r2 = resid[:, 0], resid[:, 1]
    d1 = float((PARITY @ r1) / 8.0)
    d2 = float(-(PARITY @ r2) / 8.0)
    s1 = 0 if abs(d1) <= 0.005 else (1 if d1 > 0 else -1)
    s2 = 0 if abs(d2) <= 0.005 else (1 if d2 > 0 else -1)
    primary = float(s1 * s2)
    sign_nodz = float((1 if d1 > 0 else (-1 if d1 < 0 else 0)) * (1 if d2 > 0 else (-1 if d2 < 0 else 0)))
    v1 = float(np.mean(r1 * r1))
    v2 = float(np.mean(r2 * r2))
    cross_prod = float((d1 * d2) / (4.0 * np.sqrt(v1 * v2))) if (v1 > 1e-20 and v2 > 1e-20) else 0.0
    r_lags = np.zeros(6, dtype=float)
    for lag in range(1, 7):
        a1 = float(np.mean(r1[:-lag] * r1[lag:]) / v1) if v1 > 1e-20 else 0.0
        a2 = float(np.mean(r2[:-lag] * r2[lag:]) / v2) if v2 > 1e-20 else 0.0
        r_lags[lag - 1] = 0.5 * (a1 + a2)
    lag_contrast = float(CONTRAST @ r_lags[1:])
    return np.array([primary, sign_nodz, cross_prod, lag_contrast, *r_lags], dtype=float)


def metrics_batch(gaps_mat: np.ndarray) -> np.ndarray:
    """Vectorized metrics for shape (N, 33) gaps -> (N, 10) metrics."""
    logs = np.log(gaps_mat)
    h1 = logs[:, :16] @ Q16.T  # (N, 16)
    h2 = logs[:, 17:] @ Q16.T
    d1 = (h1 @ PARITY) / 8.0
    d2 = -(h2 @ PARITY) / 8.0
    s1 = np.where(np.abs(d1) <= 0.005, 0.0, np.sign(d1))
    s2 = np.where(np.abs(d2) <= 0.005, 0.0, np.sign(d2))
    primary = s1 * s2
    sign_nodz = np.sign(d1) * np.sign(d2)
    v1 = np.mean(h1 * h1, axis=1)
    v2 = np.mean(h2 * h2, axis=1)
    ok_both = (v1 > 1e-20) & (v2 > 1e-20)
    cross_prod = np.zeros(len(gaps_mat), dtype=float)
    cross_prod[ok_both] = (d1[ok_both] * d2[ok_both]) / (4.0 * np.sqrt(v1[ok_both] * v2[ok_both]))
    ok1 = v1 > 1e-20
    ok2 = v2 > 1e-20
    r_lags = np.zeros((len(gaps_mat), 6), dtype=float)
    for lag in range(1, 7):
        a1 = np.zeros(len(gaps_mat), dtype=float)
        a2 = np.zeros(len(gaps_mat), dtype=float)
        a1[ok1] = np.mean(h1[ok1, :-lag] * h1[ok1, lag:], axis=1) / v1[ok1]
        a2[ok2] = np.mean(h2[ok2, :-lag] * h2[ok2, lag:], axis=1) / v2[ok2]
        r_lags[:, lag - 1] = 0.5 * (a1 + a2)
    lag_contrast = r_lags[:, 1:] @ CONTRAST
    return np.column_stack((primary, sign_nodz, cross_prod, lag_contrast, r_lags))


def calibrate_extended() -> tuple[dict, bool]:
    """Extended G4 synthetic calibration covering unchanged, delete, add, alternating, local_reset, period4."""
    rng = np.random.default_rng(SEED)
    x = np.linspace(-1.0, 1.0, 40)
    trend = 0.040 * np.exp(0.30 * x + 0.15 * x * x)
    cases = ("unchanged", "delete", "add", "alternating", "local_reset", "period4")
    out = {}
    all_pass = True
    for case in cases:
        rows = []
        for _ in range(2_000):
            if case == "alternating":
                gaps = trend * np.exp(0.12 * (-1.0) ** (np.arange(40) + rng.integers(2)))
            elif case == "local_reset":
                p1 = rng.integers(2)
                p2 = rng.integers(2)
                mult = np.empty(40, dtype=float)
                mult[:16] = np.exp(0.12 * (-1.0) ** (np.arange(16) + p1))
                mult[16] = 1.0
                mult[17:] = np.exp(0.12 * (-1.0) ** (np.arange(23) + p2))
                gaps = trend * mult
            elif case == "period4":
                phi = rng.choice([0.0, 0.5 * np.pi, np.pi, 1.5 * np.pi])
                gaps = trend * np.exp(0.12 * np.cos(0.5 * np.pi * np.arange(40) + phi))
            else:
                gaps = trend
            times = np.r_[0.0, np.cumsum(gaps)] + rng.uniform(-0.001, 0.001, 41)
            index = int(rng.integers(7, 26))
            if case == "delete":
                times = np.delete(times, index)
            elif case == "add":
                times = np.insert(times, index + 1, times[index] + 0.4 * (times[index + 1] - times[index]))
            observed = np.diff(times[:34])
            if fast(observed):
                rows.append(metrics_for_window(observed))
        arr = np.asarray(rows, dtype=float)
        mean = arr.mean(axis=0)
        d = {name: float(mean[i]) for i, name in enumerate(METRIC_NAMES)}
        d["n_valid"] = int(len(arr))
        if case in ("unchanged", "delete", "add"):
            ok = len(arr) >= 1_000 and abs(d["primary"]) <= 0.10 and abs(d["lag_contrast"]) <= 0.025
        elif case == "alternating":
            ok = len(arr) >= 1_000 and d["primary"] >= 0.85 and d["lag_contrast"] >= 0.80
        elif case == "local_reset":
            ok = len(arr) >= 1_000 and abs(d["primary"]) <= 0.10 and d["lag_contrast"] >= 0.80
        else:  # period4
            ok = len(arr) >= 1_000 and d["r4"] > 0.0 and d["r2"] < 0.0
        d["pass"] = bool(ok)
        all_pass = all_pass and ok
        out[case] = d
    return out, bool(all_pass)


def fit_predict_6x6_cv(
    gaps_mat: np.ndarray,
    p_lead: np.ndarray,
    s_lead: np.ndarray,
    p_trail: np.ndarray,
    s_trail: np.ndarray,
    run_ids: np.ndarray,
    ridge_lambda: float = RIDGE_LAMBDA,
) -> tuple[np.ndarray, dict]:
    """5-fold run-grouped CV using 6x6 even-quantile lead+trail indicators (72 cols) in additive ms."""
    n_win = len(gaps_mat)
    # Build two 16-gap halves per window: shape (n_win, 2, 16)
    h_gaps = np.stack((gaps_mat[:, :16], gaps_mat[:, 17:]), axis=1)
    h_pl = np.stack((p_lead[:, :16], p_lead[:, 17:]), axis=1)
    h_sl = np.stack((s_lead[:, :16], s_lead[:, 17:]), axis=1)
    h_pt = np.stack((p_trail[:, :16], p_trail[:, 17:]), axis=1)
    h_st = np.stack((s_trail[:, :16], s_trail[:, 17:]), axis=1)

    # Center predictors and linearly detrend gaps (additive ms) inside each 16-gap half
    pl_c = h_pl - h_pl.mean(axis=2, keepdims=True)
    sl_c = h_sl - h_sl.mean(axis=2, keepdims=True)
    pt_c = h_pt - h_pt.mean(axis=2, keepdims=True)
    st_c = h_st - h_st.mean(axis=2, keepdims=True)
    y_ms = 1000.0 * np.einsum("ij,wnj->wni", Q16, h_gaps)

    unique_runs = np.unique(run_ids)
    run_to_fold = {int(r): i % 5 for i, r in enumerate(unique_runs)}
    win_folds = np.array([run_to_fold[int(r)] for r in run_ids], dtype=np.int32)

    pred_ms = np.zeros_like(y_ms)
    n_folds_used = 0
    for fold in range(5):
        te = win_folds == fold
        tr = ~te
        if not np.any(te) or not np.any(tr):
            continue
        n_folds_used += 1
        e_pl = np.quantile(pl_c[tr].ravel(), QUANTILES)
        e_sl = np.quantile(sl_c[tr].ravel(), QUANTILES)
        e_pt = np.quantile(pt_c[tr].ravel(), QUANTILES)
        e_st = np.quantile(st_c[tr].ravel(), QUANTILES)

        def bin_ids(plc, slc, ptc, stc):
            bpl = np.clip(np.searchsorted(e_pl, plc, side="right"), 0, 5)
            bsl = np.clip(np.searchsorted(e_sl, slc, side="right"), 0, 5)
            bpt = np.clip(np.searchsorted(e_pt, ptc, side="right"), 0, 5)
            bst = np.clip(np.searchsorted(e_st, stc, side="right"), 0, 5)
            lead_idx = 6 * bpl + bsl  # 0..35
            trail_idx = 36 + 6 * bpt + bst  # 36..71
            return lead_idx, trail_idx

        l_tr, t_tr = bin_ids(pl_c[tr].ravel(), sl_c[tr].ravel(), pt_c[tr].ravel(), st_c[tr].ravel())
        y_tr = y_ms[tr].ravel()
        xtx = np.zeros((72, 72), dtype=float)
        xtx[np.arange(36), np.arange(36)] = np.bincount(l_tr, minlength=36)
        xtx[36 + np.arange(36), 36 + np.arange(36)] = np.bincount(t_tr - 36, minlength=36)
        cross = np.bincount(l_tr * 36 + (t_tr - 36), minlength=36 * 36).reshape(36, 36)
        xtx[:36, 36:] = cross
        xtx[36:, :36] = cross.T
        xty = np.zeros(72, dtype=float)
        xty[:36] = np.bincount(l_tr, weights=y_tr, minlength=36)
        xty[36:] = np.bincount(t_tr - 36, weights=y_tr, minlength=36)
        beta = np.linalg.solve(xtx + ridge_lambda * np.eye(72), xty)

        l_te, t_te = bin_ids(pl_c[te].ravel(), sl_c[te].ravel(), pt_c[te].ravel(), st_c[te].ravel())
        pred_ms[te] = (beta[l_te] + beta[t_te]).reshape(pred_ms[te].shape)

    gaps_adj = gaps_mat.copy()
    gaps_adj[:, :16] = np.maximum(h_gaps[:, 0, :] - 0.001 * pred_ms[:, 0, :], 1e-4)
    gaps_adj[:, 17:] = np.maximum(h_gaps[:, 1, :] - 0.001 * pred_ms[:, 1, :], 1e-4)
    diag = {"n_folds": int(n_folds_used), "pred_ms_sd": float(np.std(pred_ms))}
    return gaps_adj, diag


def read_s243c(sheet2: Path, sheet3: Path):
    for p, expected in zip((sheet2, sheet3), S243C_DIGESTS, strict=True):
        if sha256_file(p) != expected:
            raise ValueError(f"Checksum mismatch: {p.name}")
    gaps_list, pl_list, sl_list, pt_list, st_list = [], [], [], [], []
    tags_list, run_starts_list, m_amp_list = [], [], []
    excluded = defaultdict(int)
    for path in (sheet2, sheet3):
        with ZipFile(path) as zf:
            for name in sorted(zf.namelist()):
                tag = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)[1]
                mat = loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=S243C_FIELDS)
                times, peak, energy, clipped = (np.asarray(mat[f]) for f in S243C_FIELDS)
                if times.ndim != 1 or any(a.shape != times.shape for a in (peak, energy, clipped)):
                    raise ValueError(f"Malformed arrays: {tag}")
                gaps = np.diff(times)
                cuts = np.r_[0, np.flatnonzero((gaps <= 0) | (gaps > 0.200)) + 1, len(times)]
                good = (clipped == 0) & np.isfinite(peak) & np.isfinite(energy)
                excluded["marks"] += len(times)
                excluded["run_cuts"] += len(cuts) - 2
                for start, stop in zip(cuts[:-1], cuts[1:]):
                    if stop - start < 73 or times[stop - 1] - times[start] < 3.0:
                        excluded["short_runs"] += 1
                        continue
                    first, end = np.searchsorted(times[start:stop], [times[start] + 0.500, times[stop - 1] - 0.500]) + start
                    excluded["edge_marks"] += int((first - start) + (stop - end))
                    excluded["tail_marks"] += int((end - first) % 34)
                    for idx in range(int(first), int(end) - 33, 34):
                        w = slice(idx, idx + 34)
                        lg = gaps[idx:idx + 33]
                        if not good[w].all():
                            excluded["level_or_clipping"] += 1
                            continue
                        if not fast(lg):
                            excluded["gap_gate"] += 1
                            continue
                        pw = peak[w].astype(float)
                        sw = energy[w].astype(float)
                        gaps_list.append(lg.astype(float))
                        pl_list.append(pw[:-1])
                        sl_list.append(sw[:-1])
                        pt_list.append(pw[1:])
                        st_list.append(sw[1:])
                        tags_list.append(tag)
                        run_starts_list.append(int(start))
                        m_amp_list.append(max(parity_level(pw), parity_level(sw)))
    return {
        "gaps": np.asarray(gaps_list, dtype=float),
        "p_lead": np.asarray(pl_list, dtype=float),
        "s_lead": np.asarray(sl_list, dtype=float),
        "p_trail": np.asarray(pt_list, dtype=float),
        "s_trail": np.asarray(st_list, dtype=float),
        "tags": np.asarray(tags_list),
        "run_starts": np.asarray(run_starts_list, dtype=np.int64),
        "m_amp": np.asarray(m_amp_list, dtype=float),
        "excluded": dict(excluded),
    }


def summarize_s243c_subset(
    metrics: np.ndarray,
    tags: np.ndarray,
    run_starts: np.ndarray,
    mask: np.ndarray,
    min_runs_per_day: int = 10,
    min_wins_per_day: int = 20,
    seed: int = SEED,
) -> dict:
    """Exact T-2513 day/tag/run/window hierarchy with field-year bootstrap, LOYO, LODO, and run-wise flips."""
    idx_all = np.flatnonzero(mask)
    if len(idx_all) == 0:
        return {"n_windows": 0, "n_runs": 0, "n_days": 0, "n_years": 0}
    runs = defaultdict(list)
    for i in idx_all:
        runs[(str(tags[i]), int(run_starts[i]))].append(i)
    by_day = defaultdict(list)
    for key in sorted(runs):
        by_day[key[0][:8]].append(key)
    days = [
        d for d, keys in sorted(by_day.items())
        if len(keys) >= min_runs_per_day and sum(len(runs[k]) for k in keys) >= min_wins_per_day
    ]
    years = sorted({d[:4] for d in days})
    if not days:
        return {
            "n_windows": 0,
            "n_windows_raw": int(len(idx_all)),
            "n_runs_raw": int(len(runs)),
            "n_days": 0,
            "n_years": 0,
        }
    daily = []
    weighted_runs = []
    n_win_ret = 0
    n_runs_ret = 0
    for d in days:
        keys = by_day[d]
        dtags = {k[0] for k in keys}
        per_tag = {t: sum(k[0] == t for k in keys) for t in dtags}
        agg = np.zeros(len(METRIC_NAMES), dtype=float)
        for k in keys:
            rows = metrics[runs[k]]
            w = 1.0 / (len(dtags) * per_tag[k[0]])
            contrib = rows.mean(axis=0) * w
            agg += contrib
            weighted_runs.append(contrib / len(days))
            n_win_ret += len(rows)
            n_runs_ret += 1
        daily.append(agg)
    daily = np.asarray(daily, dtype=float)  # (n_days, 10)
    weighted_runs = np.asarray(weighted_runs, dtype=float)  # (n_runs_ret, 10)
    means = daily.mean(axis=0)

    # Field-year bootstrap
    buckets = [daily[[d.startswith(y) for d in days]] for y in years]
    sizes = np.array([len(b) for b in buckets], dtype=float)
    totals = np.array([b.sum(axis=0) for b in buckets], dtype=float)  # (n_years, 10)
    choices = np.random.default_rng(seed).integers(len(years), size=(N_BOOT_S243C, len(years)))
    boot = totals[choices].sum(axis=1) / sizes[choices].sum(axis=1)[:, None]  # (N_BOOT, 10)
    lo = np.percentile(boot, 2.5, axis=0)
    hi = np.percentile(boot, 97.5, axis=0)

    # LOYO & LODO
    loyo_min = np.full(len(METRIC_NAMES), np.nan)
    loyo_max = np.full(len(METRIC_NAMES), np.nan)
    if len(years) >= 2:
        loyo = (totals.sum(axis=0)[None, :] - totals) / (sizes.sum() - sizes)[:, None]
        loyo_min = loyo.min(axis=0)
        loyo_max = loyo.max(axis=0)
    lodo_min = np.full(len(METRIC_NAMES), np.nan)
    lodo_max = np.full(len(METRIC_NAMES), np.nan)
    if len(days) >= 2:
        lodo = (daily.sum(axis=0)[None, :] - daily) / (len(days) - 1)
        lodo_min = lodo.min(axis=0)
        lodo_max = lodo.max(axis=0)

    # Run-wise random sign flips around 0 (exact T-2513 convention)
    flips = np.random.default_rng(seed).choice([-1.0, 1.0], size=(N_FLIPS, len(weighted_runs)))
    null = flips @ weighted_runs  # (N_FLIPS, 10)
    p_up = (1 + np.count_nonzero(null >= means[None, :] - 1e-12, axis=0)) / (N_FLIPS + 1)
    p_2s = (1 + np.count_nonzero(np.abs(null) >= np.abs(means[None, :]) - 1e-12, axis=0)) / (N_FLIPS + 1)
    days_pos = np.count_nonzero(daily > 0, axis=0)
    days_neg = np.count_nonzero(daily < 0, axis=0)

    out_metrics = {}
    for j, name in enumerate(METRIC_NAMES):
        out_metrics[name] = {
            "mean": float(means[j]),
            "pooled_mean": float(metrics[idx_all, j].mean()),
            "ci95": [float(lo[j]), float(hi[j])],
            "p_sym_upper": float(p_up[j]),
            "p_sym_2s": float(p_2s[j]),
            "loyo_range": [float(loyo_min[j]), float(loyo_max[j])],
            "lodo_range": [float(lodo_min[j]), float(lodo_max[j])],
            "days_pos": int(days_pos[j]),
            "days_neg": int(days_neg[j]),
        }
    return {
        "n_windows": int(n_win_ret),
        "n_windows_raw": int(len(idx_all)),
        "n_runs": int(n_runs_ret),
        "n_days": int(len(days)),
        "n_years": int(len(years)),
        "metrics": out_metrics,
    }


def read_azores(buzz_mat: Path, field: str):
    if sha256_file(buzz_mat) != AZ_DIGEST:
        raise ValueError(f"Checksum mismatch: {buzz_mat.name}")
    mat = loadmat(str(buzz_mat), squeeze_me=True, struct_as_record=False)
    buzzes = mat["buzz"]
    gaps_list, dives_list, run_ids_list, bdist_list = [], [], [], []
    run_id = 0
    for b in buzzes:
        times = np.atleast_1d(np.asarray(getattr(b, field), dtype=float)).ravel()
        dive = int(getattr(b, "dive_no"))
        bdist = float(getattr(b, "bottom_dist"))
        if len(times) < 73:
            continue
        gaps = np.diff(times)
        cuts = np.r_[0, np.flatnonzero((gaps <= 0) | (gaps > 0.200)) + 1, len(times)]
        for start, stop in zip(cuts[:-1], cuts[1:]):
            if stop - start < 73 or times[stop - 1] - times[start] < 3.0:
                continue
            first, end = np.searchsorted(times[start:stop], [times[start] + 0.500, times[stop - 1] - 0.500]) + start
            added = False
            for idx in range(int(first), int(end) - 33, 34):
                lg = gaps[idx:idx + 33]
                if not fast(lg):
                    continue
                gaps_list.append(lg)
                dives_list.append(dive)
                run_ids_list.append(run_id)
                bdist_list.append(bdist)
                added = True
            if added:
                run_id += 1
    return {
        "gaps": np.asarray(gaps_list, dtype=float),
        "dives": np.asarray(dives_list, dtype=np.int64),
        "run_ids": np.asarray(run_ids_list, dtype=np.int64),
        "bottom_dist": np.asarray(bdist_list, dtype=float),
    }


def summarize_azores_subset(
    metrics: np.ndarray,
    dives: np.ndarray,
    run_ids: np.ndarray,
    mask: np.ndarray,
    seed: int = SEED,
) -> dict:
    idx_all = np.flatnonzero(mask)
    runs = defaultdict(list)
    for i in idx_all:
        runs[(int(dives[i]), int(run_ids[i]))].append(i)
    by_dive = defaultdict(list)
    for key in sorted(runs):
        by_dive[key[0]].append(key)
    dive_keys = sorted(by_dive)
    dive_vals = []
    weighted_runs = []
    for dv in dive_keys:
        keys = by_dive[dv]
        w = 1.0 / len(keys)
        agg = np.zeros(len(METRIC_NAMES), dtype=float)
        for k in keys:
            c = metrics[runs[k]].mean(axis=0) * w
            agg += c
            weighted_runs.append(c / len(dive_keys))
        dive_vals.append(agg)
    dive_vals = np.asarray(dive_vals, dtype=float)
    weighted_runs = np.asarray(weighted_runs, dtype=float)
    means = dive_vals.mean(axis=0)

    choices = np.random.default_rng(seed).integers(len(dive_keys), size=(N_BOOT_AZ, len(dive_keys)))
    boot = dive_vals[choices].mean(axis=1)
    lo = np.percentile(boot, 2.5, axis=0)
    hi = np.percentile(boot, 97.5, axis=0)
    lodo = (dive_vals.sum(axis=0)[None, :] - dive_vals) / (len(dive_keys) - 1)
    flips = np.random.default_rng(seed).choice([-1.0, 1.0], size=(N_FLIPS, len(weighted_runs)))
    null = flips @ weighted_runs
    p_up = (1 + np.count_nonzero(null >= means[None, :] - 1e-12, axis=0)) / (N_FLIPS + 1)
    p_2s = (1 + np.count_nonzero(np.abs(null) >= np.abs(means[None, :]) - 1e-12, axis=0)) / (N_FLIPS + 1)

    out_metrics = {}
    for j, name in enumerate(METRIC_NAMES):
        out_metrics[name] = {
            "mean": float(means[j]),
            "pooled_mean": float(metrics[idx_all, j].mean()),
            "ci95": [float(lo[j]), float(hi[j])],
            "p_sym_upper": float(p_up[j]),
            "p_sym_2s": float(p_2s[j]),
            "lodo_range": [float(lodo[:, j].min()), float(lodo[:, j].max())],
            "dives_pos": int(np.count_nonzero(dive_vals[:, j] > 0)),
            "dives_neg": int(np.count_nonzero(dive_vals[:, j] < 0)),
        }
    return {
        "n_windows": int(len(idx_all)),
        "n_runs": int(len(runs)),
        "n_dives": int(len(dive_keys)),
        "metrics": out_metrics,
    }


def is_alt_shape(adj_r2_to_r6: list[float]) -> bool:
    return (
        adj_r2_to_r6[0] > 0.0
        and adj_r2_to_r6[1] < 0.0
        and adj_r2_to_r6[2] > 0.0
        and adj_r2_to_r6[3] < 0.0
        and adj_r2_to_r6[4] > 0.0
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet2", type=Path, required=True)
    parser.add_argument("--sheet3", type=Path, required=True)
    parser.add_argument("--buzz-mat", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    g4, g4_pass = calibrate_extended()
    null_r = np.array([g4["unchanged"][f"r{k}"] for k in range(2, 7)], dtype=float)

    # S243C
    s = read_s243c(args.sheet2, args.sheet3)
    m_raw = metrics_batch(s["gaps"])
    tags, rstarts, m_amp = s["tags"], s["run_starts"], s["m_amp"]
    is_echo4 = np.isin(tags, list(ECHO_4))
    is_other24 = ~is_echo4

    # Assign unique integer run IDs for CV
    run_keys = {}
    run_ids_all = np.empty(len(tags), dtype=np.int64)
    for i in range(len(tags)):
        k = (str(tags[i]), int(rstarts[i]))
        if k not in run_keys:
            run_keys[k] = len(run_keys)
        run_ids_all[i] = run_keys[k]

    def run_cv_group(gmask: np.ndarray):
        idx = np.flatnonzero(gmask)
        adj_gaps, diag = fit_predict_6x6_cv(
            s["gaps"][idx], s["p_lead"][idx], s["s_lead"][idx],
            s["p_trail"][idx], s["s_trail"][idx], run_ids_all[idx],
        )
        m_adj = metrics_batch(adj_gaps)
        res = summarize_s243c_subset(m_adj, tags[idx], rstarts[idx], np.ones(len(idx), dtype=bool))
        res["cv_diag"] = diag
        return res

    s243c_out = {
        "excluded": s["excluded"],
        "all28_raw": summarize_s243c_subset(m_raw, tags, rstarts, np.ones(len(tags), dtype=bool)),
        "other24_raw": summarize_s243c_subset(m_raw, tags, rstarts, is_other24),
        "echo4_raw": summarize_s243c_subset(m_raw, tags, rstarts, is_echo4, min_runs_per_day=1, min_wins_per_day=1),
        "all28_cv6x6": run_cv_group(np.ones(len(tags), dtype=bool)),
        "other24_cv6x6": run_cv_group(is_other24),
        "dose_all28": {
            "flat_015": summarize_s243c_subset(m_raw, tags, rstarts, m_amp <= 0.15),
            "amp_015_025": summarize_s243c_subset(m_raw, tags, rstarts, (m_amp > 0.15) & (m_amp <= 0.25)),
            "amp_025_050": summarize_s243c_subset(m_raw, tags, rstarts, (m_amp > 0.25) & (m_amp <= 0.50)),
            "amp_gt_050": summarize_s243c_subset(m_raw, tags, rstarts, m_amp > 0.50),
        },
        "dose_other24": {
            "flat_015": summarize_s243c_subset(m_raw, tags, rstarts, is_other24 & (m_amp <= 0.15)),
            "amp_015_025": summarize_s243c_subset(m_raw, tags, rstarts, is_other24 & (m_amp > 0.15) & (m_amp <= 0.25)),
            "amp_025_050": summarize_s243c_subset(m_raw, tags, rstarts, is_other24 & (m_amp > 0.25) & (m_amp <= 0.50)),
            "amp_gt_050": summarize_s243c_subset(m_raw, tags, rstarts, is_other24 & (m_amp > 0.50)),
        },
        "flat_015_echo4": summarize_s243c_subset(
            m_raw, tags, rstarts, is_echo4 & (m_amp <= 0.15), min_runs_per_day=1, min_wins_per_day=1
        ),
    }

    # Azores
    az_clbz = read_azores(args.buzz_mat, "CLbz")
    m_az_clbz = metrics_batch(az_clbz["gaps"])
    bd = az_clbz["bottom_dist"]
    fin_bd = np.isfinite(bd)
    bd_med = float(np.median(bd[fin_bd]))

    az_clbz60 = read_azores(args.buzz_mat, "CLbz60")
    m_az_clbz60 = metrics_batch(az_clbz60["gaps"])

    az_out = {
        "clbz": summarize_azores_subset(m_az_clbz, az_clbz["dives"], az_clbz["run_ids"], np.ones(len(bd), dtype=bool)),
        "clbz_near_bottom": summarize_azores_subset(
            m_az_clbz, az_clbz["dives"], az_clbz["run_ids"], fin_bd & (bd < bd_med)
        ),
        "clbz_off_bottom": summarize_azores_subset(
            m_az_clbz, az_clbz["dives"], az_clbz["run_ids"], fin_bd & (bd >= bd_med)
        ),
        "clbz_bottom_dist_median": bd_med,
        "clbz60": summarize_azores_subset(
            m_az_clbz60, az_clbz60["dives"], az_clbz60["run_ids"], np.ones(len(m_az_clbz60), dtype=bool)
        ),
    }

    # Frozen Axis A & Axis B verdicts
    fl = s243c_out["dose_all28"]["flat_015"]["metrics"]["lag_contrast"]
    if fl["mean"] >= 0.020 and fl["ci95"][0] > 0 and fl["p_sym_upper"] <= 0.01 and fl["loyo_range"][0] > 0:
        verdict_axis_a = "LAG_SURVIVES_FLAT_AMP"
    elif fl["mean"] <= 0.008 or fl["p_sym_upper"] > 0.05 or fl["ci95"][0] <= 0:
        verdict_axis_a = "LAG_COLLAPSES_IN_FLAT_AMP"
    else:
        verdict_axis_a = "LAG_PARTIAL_OR_MARGINAL"

    src_key = "flat_015" if verdict_axis_a == "LAG_SURVIVES_FLAT_AMP" else "all28_raw"
    s_src = (
        s243c_out["dose_all28"]["flat_015"]["metrics"]
        if src_key == "flat_015"
        else s243c_out["all28_raw"]["metrics"]
    )
    a_src = az_out["clbz"]["metrics"]
    s_adj = [float(s_src[f"r{k}"]["mean"] - null_r[k - 2]) for k in range(2, 7)]
    a_adj = [float(a_src[f"r{k}"]["mean"] - null_r[k - 2]) for k in range(2, 7)]
    s_alt = is_alt_shape(s_adj)
    a_alt = is_alt_shape(a_adj)
    s_p4 = s_adj[2] > 0 and s_adj[2] > 2.0 * max(s_adj[0], 0.0)
    a_p4 = a_adj[2] > 0 and a_adj[2] > 2.0 * max(a_adj[0], 0.0)
    if s_alt and a_alt and not s_p4 and not a_p4:
        verdict_axis_b = "SHARED_PERIOD2_SHAPE"
    elif s_p4 or a_p4 or (not s_alt) or (not a_alt):
        verdict_axis_b = "PERIOD4_OR_NON_PERIOD2"
    else:
        verdict_axis_b = "MIXED_SHAPE"

    out = {
        "verdict_axis_a": verdict_axis_a,
        "verdict_axis_b": verdict_axis_b,
        "axis_b_s243c_source": src_key,
        "null_r2_to_r6_unchanged": [float(v) for v in null_r],
        "s243c_null_adj_r2_to_r6": s_adj,
        "az_clbz_null_adj_r2_to_r6": a_adj,
        "g4_pass": g4_pass,
        "g4_calibration": g4,
        "checksums": {
            "data_sheet_2.zip": S243C_DIGESTS[0],
            "data_sheet_3.zip": S243C_DIGESTS[1],
            "sw17_196a_buzz.mat": AZ_DIGEST,
        },
        "s243c": s243c_out,
        "azores": az_out,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT_AXIS_A: {verdict_axis_a} | VERDICT_AXIS_B: {verdict_axis_b} (g4_pass={g4_pass})")
    for label, blk in (
        ("S243C ALL_28 raw", s243c_out["all28_raw"]),
        ("S243C OTHER_24 raw", s243c_out["other24_raw"]),
        ("S243C FLAT_015 ALL_28", s243c_out["dose_all28"]["flat_015"]),
        ("S243C FLAT_015 OTHER_24", s243c_out["dose_other24"]["flat_015"]),
        ("S243C AMP>0.50 ALL_28", s243c_out["dose_all28"]["amp_gt_050"]),
        ("S243C ALL_28 cv6x6", s243c_out["all28_cv6x6"]),
        ("S243C OTHER_24 cv6x6", s243c_out["other24_cv6x6"]),
        ("AZ CLbz", az_out["clbz"]),
        ("AZ CLbz60", az_out["clbz60"]),
    ):
        m = blk["metrics"]
        print(
            f"{label:24s} n={blk['n_windows']:5d} "
            f"prim={m['primary']['mean']:+.5f} "
            f"nodz={m['cross_half_sign_nodz']['mean']:+.5f} "
            f"xprod={m['cross_half_prod']['mean']:+.5f} "
            f"lag={m['lag_contrast']['mean']:+.5f} (p={m['lag_contrast']['p_sym_upper']:.3f}) "
            f"r1..6=[{','.join(f'{m[f'r{k}']['mean']:+.3f}' for k in range(1,7))}]"
        )


if __name__ == "__main__":
    main()
