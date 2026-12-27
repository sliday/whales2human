"""Quadratic-detrended Nyquist (f = 0.5) DFT spectrum across Norway (S243C) and Azores (sw17_196a)."""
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

X16 = np.linspace(-1.0, 1.0, 16)
DESIGN_LIN = np.column_stack((np.ones(16), X16))
DESIGN_QUAD = np.column_stack((np.ones(16), X16, X16 * X16))
Q16_LIN = np.eye(16) - DESIGN_LIN @ np.linalg.pinv(DESIGN_LIN)
Q16_QUAD = np.eye(16) - DESIGN_QUAD @ np.linalg.pinv(DESIGN_QUAD)
PARITY = np.tile([1.0, -1.0], 8)
CONTRAST = np.array([1.0, -4.0, 6.0, -4.0, 1.0]) / 16.0
METRIC_NAMES = (
    "lin_lag_contrast",
    "quad_primary",
    "quad_cross_prod",
    "quad_lag_contrast",
    "s1",
    "s2",
    "s3",
    "s4",
    "s5",
    "s6",
    "s7",
    "s8",
    "nyquist_spike",
    "nyquist_spike_excess",
)


def sha256_file(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fast(gaps: np.ndarray) -> bool:
    return bool(np.all((gaps >= 0.012) & (gaps <= 0.100)))


def parity_level(level: np.ndarray) -> float:
    return float(abs(level[::2].mean() - level[1::2].mean()))


def psd_density_batch(r: np.ndarray) -> np.ndarray:
    """One-sided df-normalized DFT power density S_1..S_8 for shape (N, 16) zero-mean rows."""
    x = np.fft.rfft(r, axis=1)[:, 1:]  # (N, 8), k = 1..8
    p = x.real * x.real + x.imag * x.imag
    denom = 2.0 * p[:, :7].sum(axis=1) + p[:, 7]
    out = np.zeros_like(p)
    ok = denom > 1e-20
    out[ok] = 15.0 * p[ok] / denom[ok, None]
    return out


def lag_contrast_batch(r1: np.ndarray, r2: np.ndarray) -> np.ndarray:
    v1 = np.mean(r1 * r1, axis=1)
    v2 = np.mean(r2 * r2, axis=1)
    ok1 = v1 > 1e-20
    ok2 = v2 > 1e-20
    n = len(r1)
    lags = np.zeros((n, 5), dtype=float)
    for j, lag in enumerate(range(2, 7)):
        a1 = np.zeros(n, dtype=float)
        a2 = np.zeros(n, dtype=float)
        a1[ok1] = np.mean(r1[ok1, :-lag] * r1[ok1, lag:], axis=1) / v1[ok1]
        a2[ok2] = np.mean(r2[ok2, :-lag] * r2[ok2, lag:], axis=1) / v2[ok2]
        lags[:, j] = 0.5 * (a1 + a2)
    return lags @ CONTRAST


def metrics_batch(gaps_mat: np.ndarray, null_spike: float = 0.0) -> np.ndarray:
    """Compute all 14 metrics for shape (N, 33) gaps."""
    logs = np.log(gaps_mat)
    g1, g2 = logs[:, :16], logs[:, 17:]

    # Linear-detrended lag contrast (baseline comparison)
    lin1 = g1 @ Q16_LIN.T
    lin2 = g2 @ Q16_LIN.T
    lin_lag = lag_contrast_batch(lin1, lin2)

    # Quadratic-detrended metrics & 8-bin DFT spectrum
    q1 = g1 @ Q16_QUAD.T
    q2 = g2 @ Q16_QUAD.T
    d1 = (q1 @ PARITY) / 8.0
    d2 = -(q2 @ PARITY) / 8.0
    s1 = np.where(np.abs(d1) <= 0.005, 0.0, np.sign(d1))
    s2 = np.where(np.abs(d2) <= 0.005, 0.0, np.sign(d2))
    q_prim = s1 * s2
    v1 = np.mean(q1 * q1, axis=1)
    v2 = np.mean(q2 * q2, axis=1)
    ok_both = (v1 > 1e-20) & (v2 > 1e-20)
    q_xprod = np.zeros(len(gaps_mat), dtype=float)
    q_xprod[ok_both] = (d1[ok_both] * d2[ok_both]) / (4.0 * np.sqrt(v1[ok_both] * v2[ok_both]))
    q_lag = lag_contrast_batch(q1, q2)
    spec = 0.5 * (psd_density_batch(q1) + psd_density_batch(q2))  # (N, 8)
    nyq_spike = spec[:, 7] - spec[:, 6]
    nyq_excess = nyq_spike - null_spike
    return np.column_stack((lin_lag, q_prim, q_xprod, q_lag, spec, nyq_spike, nyq_excess))


def calibrate_spectral() -> tuple[dict, float, bool]:
    rng = np.random.default_rng(SEED)
    x = np.linspace(-1.0, 1.0, 40)
    trend = 0.040 * np.exp(0.30 * x + 0.15 * x * x)
    cases = ("unchanged", "white_noise", "slow_curve", "alternating", "period4")
    raw_res = {}
    null_spike = 0.0
    for case in cases:
        mats = []
        for _ in range(2_000):
            if case == "alternating":
                gaps = trend * np.exp(0.12 * (-1.0) ** (np.arange(40) + rng.integers(2)))
                times = np.r_[0.0, np.cumsum(gaps)] + rng.uniform(-0.001, 0.001, 41)
                obs = np.diff(times[:34])
            elif case == "white_noise":
                obs = trend[:33] * np.exp(rng.normal(0.0, 0.04, 33))
            elif case == "slow_curve":
                phi = rng.uniform(0.0, 2.0 * np.pi)
                gaps = trend * np.exp(0.08 * np.sin(2.0 * np.pi * np.arange(40) / 16.0 + phi))
                times = np.r_[0.0, np.cumsum(gaps)] + rng.uniform(-0.001, 0.001, 41)
                obs = np.diff(times[:34])
            elif case == "period4":
                phi = rng.choice([0.0, 0.5 * np.pi, np.pi, 1.5 * np.pi])
                gaps = trend * np.exp(0.12 * np.cos(0.5 * np.pi * np.arange(40) + phi))
                times = np.r_[0.0, np.cumsum(gaps)] + rng.uniform(-0.001, 0.001, 41)
                obs = np.diff(times[:34])
            else:
                times = np.r_[0.0, np.cumsum(trend)] + rng.uniform(-0.001, 0.001, 41)
                obs = np.diff(times[:34])
            if fast(obs):
                mats.append(obs)
        arr = np.asarray(mats, dtype=float)
        m = metrics_batch(arr, null_spike=0.0).mean(axis=0)
        d = {name: float(m[i]) for i, name in enumerate(METRIC_NAMES[:-1])}
        d["n_valid"] = int(len(arr))
        if case == "unchanged":
            null_spike = d["nyquist_spike"]
        raw_res[case] = d

    all_pass = True
    for case, d in raw_res.items():
        if case == "unchanged":
            ok = d["n_valid"] >= 1_000 and abs(d["quad_primary"]) <= 0.10
        elif case == "white_noise":
            ok = d["n_valid"] >= 1_000 and abs(d["nyquist_spike"]) <= 0.15 and 0.75 <= d["s8"] <= 1.25
        elif case == "slow_curve":
            ok = d["n_valid"] >= 1_000 and d["nyquist_spike"] <= null_spike + 0.15
        elif case == "alternating":
            ok = d["n_valid"] >= 1_000 and d["nyquist_spike"] >= 10.0
        else:  # period4 (max interior bin S_4 = 15/2 = 7.5)
            ok = d["n_valid"] >= 1_000 and d["s4"] >= 6.0 and d["nyquist_spike"] <= 0.15
        d["pass"] = bool(ok)
        all_pass = all_pass and ok
    return raw_res, float(null_spike), bool(all_pass)


def fit_predict_6x6_cv(
    gaps_mat: np.ndarray,
    p_lead: np.ndarray,
    s_lead: np.ndarray,
    p_trail: np.ndarray,
    s_trail: np.ndarray,
    run_ids: np.ndarray,
    ridge_lambda: float = RIDGE_LAMBDA,
) -> tuple[np.ndarray, dict]:
    h_gaps = np.stack((gaps_mat[:, :16], gaps_mat[:, 17:]), axis=1)
    h_pl = np.stack((p_lead[:, :16], p_lead[:, 17:]), axis=1)
    h_sl = np.stack((s_lead[:, :16], s_lead[:, 17:]), axis=1)
    h_pt = np.stack((p_trail[:, :16], p_trail[:, 17:]), axis=1)
    h_st = np.stack((s_trail[:, :16], s_trail[:, 17:]), axis=1)

    pl_c = h_pl - h_pl.mean(axis=2, keepdims=True)
    sl_c = h_sl - h_sl.mean(axis=2, keepdims=True)
    pt_c = h_pt - h_pt.mean(axis=2, keepdims=True)
    st_c = h_st - h_st.mean(axis=2, keepdims=True)
    y_ms = 1000.0 * np.einsum("ij,wnj->wni", Q16_LIN, h_gaps)

    unique_runs = np.unique(run_ids)
    run_to_fold = {int(r): i % 5 for i, r in enumerate(unique_runs)}
    win_folds = np.array([run_to_fold[int(r)] for r in run_ids], dtype=np.int32)

    pred_ms = np.zeros_like(y_ms)
    for fold in range(5):
        te = win_folds == fold
        tr = ~te
        e_pl = np.quantile(pl_c[tr].ravel(), QUANTILES)
        e_sl = np.quantile(sl_c[tr].ravel(), QUANTILES)
        e_pt = np.quantile(pt_c[tr].ravel(), QUANTILES)
        e_st = np.quantile(st_c[tr].ravel(), QUANTILES)

        def bin_ids(plc, slc, ptc, stc):
            bpl = np.clip(np.searchsorted(e_pl, plc, side="right"), 0, 5)
            bsl = np.clip(np.searchsorted(e_sl, slc, side="right"), 0, 5)
            bpt = np.clip(np.searchsorted(e_pt, ptc, side="right"), 0, 5)
            bst = np.clip(np.searchsorted(e_st, stc, side="right"), 0, 5)
            return 6 * bpl + bsl, 36 + 6 * bpt + bst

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
    return gaps_adj, {"n_folds": 5, "pred_ms_sd": float(np.std(pred_ms))}


def read_s243c(sheet2: Path, sheet3: Path):
    for p, expected in zip((sheet2, sheet3), S243C_DIGESTS, strict=True):
        if sha256_file(p) != expected:
            raise ValueError(f"Checksum mismatch: {p.name}")
    gaps_list, pl_list, sl_list, pt_list, st_list = [], [], [], [], []
    tags_list, run_starts_list, m_amp_list = [], [], []
    for path in (sheet2, sheet3):
        with ZipFile(path) as zf:
            for name in sorted(zf.namelist()):
                tag = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)[1]
                mat = loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=S243C_FIELDS)
                times, peak, energy, clipped = (np.asarray(mat[f]) for f in S243C_FIELDS)
                gaps = np.diff(times)
                cuts = np.r_[0, np.flatnonzero((gaps <= 0) | (gaps > 0.200)) + 1, len(times)]
                good = (clipped == 0) & np.isfinite(peak) & np.isfinite(energy)
                for start, stop in zip(cuts[:-1], cuts[1:]):
                    if stop - start < 73 or times[stop - 1] - times[start] < 3.0:
                        continue
                    first, end = np.searchsorted(times[start:stop], [times[start] + 0.500, times[stop - 1] - 0.500]) + start
                    for idx in range(int(first), int(end) - 33, 34):
                        w = slice(idx, idx + 34)
                        lg = gaps[idx:idx + 33]
                        if not good[w].all() or not fast(lg):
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
    }


def summarize_s243c_subset(
    metrics: np.ndarray,
    tags: np.ndarray,
    run_starts: np.ndarray,
    mask: np.ndarray,
    min_runs: int = 10,
    min_wins: int = 20,
) -> dict:
    idx_all = np.flatnonzero(mask)
    runs = defaultdict(list)
    for i in idx_all:
        runs[(str(tags[i]), int(run_starts[i]))].append(i)
    by_day = defaultdict(list)
    for k in sorted(runs):
        by_day[k[0][:8]].append(k)
    days = [d for d in sorted(by_day) if len(by_day[d]) >= min_runs and sum(len(runs[k]) for k in by_day[d]) >= min_wins]
    years = sorted({d[:4] for d in days})
    daily, weighted_runs = [], []
    n_win_ret, n_runs_ret = 0, 0
    for d in days:
        keys = by_day[d]
        dtags = {k[0] for k in keys}
        per_tag = {t: sum(k[0] == t for k in keys) for t in dtags}
        agg = np.zeros(len(METRIC_NAMES), dtype=float)
        for k in keys:
            rows = metrics[runs[k]]
            w = 1.0 / (len(dtags) * per_tag[k[0]])
            c = rows.mean(axis=0) * w
            agg += c
            weighted_runs.append(c / len(days))
            n_win_ret += len(rows)
            n_runs_ret += 1
        daily.append(agg)
    daily = np.asarray(daily, dtype=float)
    weighted_runs = np.asarray(weighted_runs, dtype=float)
    means = daily.mean(axis=0)

    buckets = [daily[[d.startswith(y) for d in days]] for y in years]
    sizes = np.array([len(b) for b in buckets], dtype=float)
    totals = np.array([b.sum(axis=0) for b in buckets], dtype=float)
    choices = np.random.default_rng(SEED).integers(len(years), size=(N_BOOT_S243C, len(years)))
    boot = totals[choices].sum(axis=1) / sizes[choices].sum(axis=1)[:, None]
    lo = np.percentile(boot, 2.5, axis=0)
    hi = np.percentile(boot, 97.5, axis=0)
    loyo = (totals.sum(axis=0)[None, :] - totals) / (sizes.sum() - sizes)[:, None]
    lodo = (daily.sum(axis=0)[None, :] - daily) / (len(days) - 1)
    flips = np.random.default_rng(SEED).choice([-1.0, 1.0], size=(N_FLIPS, len(weighted_runs)))
    null = flips @ weighted_runs
    p_up = (1 + np.count_nonzero(null >= means[None, :] - 1e-12, axis=0)) / (N_FLIPS + 1)

    out_m = {}
    for j, name in enumerate(METRIC_NAMES):
        out_m[name] = {
            "mean": float(means[j]),
            "pooled_mean": float(metrics[idx_all, j].mean()),
            "ci95": [float(lo[j]), float(hi[j])],
            "p_upper": float(p_up[j]),
            "loyo_range": [float(loyo[:, j].min()), float(loyo[:, j].max())],
            "lodo_range": [float(lodo[:, j].min()), float(lodo[:, j].max())],
            "days_pos": int(np.count_nonzero(daily[:, j] > 0)),
        }
    return {"n_windows": int(n_win_ret), "n_runs": int(n_runs_ret), "n_days": int(len(days)), "metrics": out_m}


def read_azores(buzz_mat: Path, field: str):
    if sha256_file(buzz_mat) != AZ_DIGEST:
        raise ValueError(f"Checksum mismatch: {buzz_mat.name}")
    mat = loadmat(str(buzz_mat), squeeze_me=True, struct_as_record=False)
    gaps_list, dives_list, run_ids_list, bdist_list = [], [], [], []
    rid = 0
    for b in mat["buzz"]:
        times = np.atleast_1d(np.asarray(getattr(b, field), dtype=float)).ravel()
        dv = int(getattr(b, "dive_no"))
        bd = float(getattr(b, "bottom_dist"))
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
                dives_list.append(dv)
                run_ids_list.append(rid)
                bdist_list.append(bd)
                added = True
            if added:
                rid += 1
    return {
        "gaps": np.asarray(gaps_list, dtype=float),
        "dives": np.asarray(dives_list, dtype=np.int64),
        "run_ids": np.asarray(run_ids_list, dtype=np.int64),
        "bottom_dist": np.asarray(bdist_list, dtype=float),
    }


def summarize_azores_subset(metrics: np.ndarray, dives: np.ndarray, run_ids: np.ndarray, mask: np.ndarray) -> dict:
    idx_all = np.flatnonzero(mask)
    runs = defaultdict(list)
    for i in idx_all:
        runs[(int(dives[i]), int(run_ids[i]))].append(i)
    by_dive = defaultdict(list)
    for k in sorted(runs):
        by_dive[k[0]].append(k)
    dive_keys = sorted(by_dive)
    dive_vals, weighted_runs = [], []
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

    choices = np.random.default_rng(SEED).integers(len(dive_keys), size=(N_BOOT_AZ, len(dive_keys)))
    boot = dive_vals[choices].mean(axis=1)
    lo = np.percentile(boot, 2.5, axis=0)
    hi = np.percentile(boot, 97.5, axis=0)
    lodo = (dive_vals.sum(axis=0)[None, :] - dive_vals) / (len(dive_keys) - 1)
    flips = np.random.default_rng(SEED).choice([-1.0, 1.0], size=(N_FLIPS, len(weighted_runs)))
    null = flips @ weighted_runs
    p_up = (1 + np.count_nonzero(null >= means[None, :] - 1e-12, axis=0)) / (N_FLIPS + 1)

    out_m = {}
    for j, name in enumerate(METRIC_NAMES):
        out_m[name] = {
            "mean": float(means[j]),
            "pooled_mean": float(metrics[idx_all, j].mean()),
            "ci95": [float(lo[j]), float(hi[j])],
            "p_upper": float(p_up[j]),
            "lodo_range": [float(lodo[:, j].min()), float(lodo[:, j].max())],
            "dives_pos": int(np.count_nonzero(dive_vals[:, j] > 0)),
        }
    return {"n_windows": int(len(idx_all)), "n_runs": int(len(runs)), "n_dives": int(len(dive_keys)), "metrics": out_m}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet2", type=Path, required=True)
    parser.add_argument("--sheet3", type=Path, required=True)
    parser.add_argument("--buzz-mat", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    g4, null_spike, g4_pass = calibrate_spectral()

    # S243C
    s = read_s243c(args.sheet2, args.sheet3)
    m_raw = metrics_batch(s["gaps"], null_spike=null_spike)
    tags, rstarts, m_amp = s["tags"], s["run_starts"], s["m_amp"]
    is_echo4 = np.isin(tags, list(ECHO_4))
    is_other24 = ~is_echo4

    run_keys = {}
    run_ids_all = np.empty(len(tags), dtype=np.int64)
    for i in range(len(tags)):
        k = (str(tags[i]), int(rstarts[i]))
        if k not in run_keys:
            run_keys[k] = len(run_keys)
        run_ids_all[i] = run_keys[k]

    def run_cv(gmask):
        idx = np.flatnonzero(gmask)
        adj_g, diag = fit_predict_6x6_cv(
            s["gaps"][idx], s["p_lead"][idx], s["s_lead"][idx],
            s["p_trail"][idx], s["s_trail"][idx], run_ids_all[idx],
        )
        m_adj = metrics_batch(adj_g, null_spike=null_spike)
        res = summarize_s243c_subset(m_adj, tags[idx], rstarts[idx], np.ones(len(idx), dtype=bool))
        res["cv_diag"] = diag
        return res

    s_out = {
        "all28_raw": summarize_s243c_subset(m_raw, tags, rstarts, np.ones(len(tags), dtype=bool)),
        "other24_raw": summarize_s243c_subset(m_raw, tags, rstarts, is_other24),
        "echo4_raw": summarize_s243c_subset(m_raw, tags, rstarts, is_echo4, min_runs=1, min_wins=1),
        "flat_015_all28": summarize_s243c_subset(m_raw, tags, rstarts, m_amp <= 0.15),
        "flat_015_other24": summarize_s243c_subset(m_raw, tags, rstarts, is_other24 & (m_amp <= 0.15)),
        "amp_gt_050_all28": summarize_s243c_subset(m_raw, tags, rstarts, m_amp > 0.50),
        "all28_cv6x6": run_cv(np.ones(len(tags), dtype=bool)),
        "other24_cv6x6": run_cv(is_other24),
    }

    # Azores
    az_clbz = read_azores(args.buzz_mat, "CLbz")
    m_az = metrics_batch(az_clbz["gaps"], null_spike=null_spike)
    bd = az_clbz["bottom_dist"]
    fin_bd = np.isfinite(bd)
    bd_med = float(np.median(bd[fin_bd]))

    az_clbz60 = read_azores(args.buzz_mat, "CLbz60")
    m_az60 = metrics_batch(az_clbz60["gaps"], null_spike=null_spike)

    az_out = {
        "clbz": summarize_azores_subset(m_az, az_clbz["dives"], az_clbz["run_ids"], np.ones(len(bd), dtype=bool)),
        "clbz_near_bottom": summarize_azores_subset(m_az, az_clbz["dives"], az_clbz["run_ids"], fin_bd & (bd < bd_med)),
        "clbz_off_bottom": summarize_azores_subset(m_az, az_clbz["dives"], az_clbz["run_ids"], fin_bd & (bd >= bd_med)),
        "clbz_bottom_dist_median": bd_med,
        "clbz60": summarize_azores_subset(m_az60, az_clbz60["dives"], az_clbz60["run_ids"], np.ones(len(m_az60), dtype=bool)),
    }

    # Verdicts
    a_ex = s_out["other24_cv6x6"]["metrics"]["nyquist_spike_excess"]
    if a_ex["mean"] >= 0.15 and a_ex["ci95"][0] > 0 and a_ex["p_upper"] <= 0.01 and a_ex["loyo_range"][0] > 0:
        verdict_a = "NYQUIST_SPIKE_SURVIVES_CV"
    elif a_ex["mean"] <= 0.05 or a_ex["p_upper"] > 0.05 or a_ex["ci95"][0] <= 0:
        verdict_a = "NO_NYQUIST_SPIKE_AFTER_CV"
    else:
        verdict_a = "NYQUIST_SPIKE_MARGINAL"

    b_ex = az_out["clbz"]["metrics"]["nyquist_spike_excess"]
    if b_ex["mean"] >= 0.15 and b_ex["ci95"][0] > 0 and b_ex["p_upper"] <= 0.01:
        verdict_b = "AZ_NYQUIST_SPIKE_PRESENT"
    elif b_ex["mean"] <= 0.05 or b_ex["p_upper"] > 0.05 or b_ex["ci95"][0] <= 0:
        verdict_b = "AZ_CURVATURE_ONLY_NO_SPIKE"
    else:
        verdict_b = "AZ_NYQUIST_MARGINAL"

    out = {
        "verdict_axis_a": verdict_a,
        "verdict_axis_b": verdict_b,
        "null_spike_unchanged": null_spike,
        "g4_pass": g4_pass,
        "g4_calibration": g4,
        "checksums": {
            "data_sheet_2.zip": S243C_DIGESTS[0],
            "data_sheet_3.zip": S243C_DIGESTS[1],
            "sw17_196a_buzz.mat": AZ_DIGEST,
        },
        "s243c": s_out,
        "azores": az_out,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT_A: {verdict_a} | VERDICT_B: {verdict_b} (null_spike={null_spike:+.5f}, g4_pass={g4_pass})")
    for label, blk in (
        ("S243C ALL_28 raw", s_out["all28_raw"]),
        ("S243C OTHER_24 raw", s_out["other24_raw"]),
        ("S243C FLAT_015 ALL_28", s_out["flat_015_all28"]),
        ("S243C AMP>0.50 ALL_28", s_out["amp_gt_050_all28"]),
        ("S243C ALL_28 cv6x6", s_out["all28_cv6x6"]),
        ("S243C OTHER_24 cv6x6", s_out["other24_cv6x6"]),
        ("AZ CLbz", az_out["clbz"]),
        ("AZ CLbz near_bottom", az_out["clbz_near_bottom"]),
        ("AZ CLbz off_bottom", az_out["clbz_off_bottom"]),
        ("AZ CLbz60", az_out["clbz60"]),
    ):
        m = blk["metrics"]
        sk = ",".join(f"{m[f's{k}']['mean']:.2f}" for k in range(1, 9))
        print(
            f"{label:22s} n={blk['n_windows']:5d} "
            f"linL={m['lin_lag_contrast']['mean']:+.4f} qL={m['quad_lag_contrast']['mean']:+.4f} "
            f"qPr={m['quad_primary']['mean']:+.4f} qXp={m['quad_cross_prod']['mean']:+.4f} "
            f"spk={m['nyquist_spike']['mean']:+.3f} ex={m['nyquist_spike_excess']['mean']:+.3f} (p={m['nyquist_spike_excess']['p_upper']:.3f}) "
            f"S=[{sk}]"
        )


if __name__ == "__main__":
    main()
