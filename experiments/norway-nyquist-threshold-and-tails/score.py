"""Part 1: Sharp ~500 m depth step vs linear pressure gradient (LODO within-day MSE) & 6-year Pair A breakdown.
Part 2: High-Nyquist extreme-ICI (<18 ms, >=32 ms) dp_start_lms polarity reversal audit (ALL_28 vs OTHER_24 vs ECHO_4).
"""
import argparse
import csv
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

S101B_DIGEST = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
S243C_DIGESTS = (
    "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
)
S243C_FIELDS = ("sfromtot", "ppeak", "sel90", "clipped")
ECHO_4 = frozenset(("sw09_142a", "sw09_153a", "sw09_160a", "sw16_136a"))
STEP_GRID = (0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70)
DEPTH_100M_EDGES = (
    ("000_100m", 0.0, 0.1), ("100_200m", 0.1, 0.2), ("200_300m", 0.2, 0.3),
    ("300_400m", 0.3, 0.4), ("400_500m", 0.4, 0.5), ("500_600m", 0.5, 0.6),
    ("600_700m", 0.6, 0.7), ("700_800m", 0.7, 0.8), ("800_900m", 0.8, 0.9),
    ("900_1000m", 0.9, 1.0), ("ge_1000m", 1.0, np.inf),
)
ICI_BINS = (
    ("lt_18ms", -np.inf, 18.0),
    ("18_24ms", 18.0, 24.0),
    ("24_32ms", 24.0, 32.0),
    ("ge_32ms", 32.0, np.inf),
)
MAMP_BANDS = (
    ("le_050", -np.inf, 0.50),
    ("050_150", 0.50, 1.50),
    ("gt_150", 1.50, np.inf),
)
SEED = 20261227
N_BOOT = 2_000
RIDGE_LAMBDA = 1e-6
QUANTILES = np.array([1, 2, 3, 4, 5], dtype=float) / 6.0

X16 = np.linspace(-1.0, 1.0, 16)
D_LIN = np.column_stack((np.ones(16), X16))
D_QUAD = np.column_stack((np.ones(16), X16, X16 * X16))
Q16_LIN = np.eye(16) - D_LIN @ np.linalg.pinv(D_LIN)
Q16_QUAD = np.eye(16) - D_QUAD @ np.linalg.pinv(D_QUAD)
_U16 = np.array([(-1.0) ** k for k in range(16)], dtype=float) / 4.0
_U16_Q = Q16_QUAD @ _U16
U16_Q = _U16_Q / np.linalg.norm(_U16_Q)


def sha256_file(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fast(gaps: np.ndarray) -> bool:
    return bool(np.all((gaps >= 0.012) & (gaps <= 0.100)))


def parity_level(level: np.ndarray) -> float:
    return float(abs(level[::2].mean() - level[1::2].mean()))


def quad_nyquist(gaps_mat: np.ndarray) -> np.ndarray:
    logs = np.log(gaps_mat)
    q1 = logs[:, :16] @ Q16_QUAD.T
    q2 = logs[:, 17:] @ Q16_QUAD.T

    def nyq(r):
        x = np.fft.rfft(r, axis=1)[:, 1:]
        p = x.real * x.real + x.imag * x.imag
        den = 2.0 * p[:, :7].sum(axis=1) + p[:, 7]
        out = np.zeros(len(r), dtype=float)
        ok = den > 1e-20
        out[ok] = 15.0 * (p[ok, 7] - p[ok, 6]) / den[ok]
        return out

    return 0.5 * (nyq(q1) + nyq(q2))


def c_nyq_batch(mat16: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    q = mat16 @ Q16_QUAD.T
    proj = q @ U16_Q
    nrm = np.linalg.norm(q, axis=1)
    out = np.full(len(mat16), np.nan, dtype=float)
    ok = nrm > 1e-12
    out[ok] = proj[ok] / nrm[ok]
    return out, proj


def compute_polarity(gaps_mat, p_lead, s_lead, p_trail, s_trail) -> dict[str, np.ndarray]:
    n = len(gaps_mat)
    phi_p = np.zeros(n, dtype=float)
    cnt_p = np.zeros(n, dtype=np.int32)
    dp_s = np.zeros(n, dtype=float)
    ds_s = np.zeros(n, dtype=float)
    dd_s = np.zeros(n, dtype=float)
    for sl in (slice(0, 16), slice(17, 33)):
        lg = np.log(gaps_mat[:, sl])
        ps = p_lead[:, sl]
        ss = s_lead[:, sl]
        ds = ss - ps
        cg, pg = c_nyq_batch(lg)
        cp, _ = c_nyq_batch(ps)
        prod = cg * cp
        ok = np.isfinite(prod)
        phi_p[ok] += prod[ok]
        cnt_p[ok] += 1
        sgn = np.where(pg >= 0.0, 1.0, -1.0)
        dp_s += sgn * (ps[:, ::2].mean(axis=1) - ps[:, 1::2].mean(axis=1))
        ds_s += sgn * (ss[:, ::2].mean(axis=1) - ss[:, 1::2].mean(axis=1))
        dd_s += sgn * (ds[:, ::2].mean(axis=1) - ds[:, 1::2].mean(axis=1))
    out_phi = np.full(n, np.nan, dtype=float)
    ok = cnt_p > 0
    out_phi[ok] = phi_p[ok] / cnt_p[ok]
    return {
        "phi_ici_ppeak": out_phi,
        "dp_start_lms": 0.5 * dp_s,
        "ds_start_lms": 0.5 * ds_s,
        "ddur_start_lms": 0.5 * dd_s,
    }


def fit_predict_6x6_cv(gaps_mat, p_lead, s_lead, p_trail, s_trail, run_keys):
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
    u_runs = sorted(set(run_keys))
    rk_f = {k: i % 5 for i, k in enumerate(u_runs)}
    folds = np.array([rk_f[k] for k in run_keys], dtype=np.int32)
    pred_ms = np.zeros_like(y_ms)
    for fold in range(5):
        te = folds == fold
        tr = ~te
        e_pl = np.quantile(pl_c[tr].ravel(), QUANTILES)
        e_sl = np.quantile(sl_c[tr].ravel(), QUANTILES)
        e_pt = np.quantile(pt_c[tr].ravel(), QUANTILES)
        e_st = np.quantile(st_c[tr].ravel(), QUANTILES)

        def bids(a, b, c, d):
            return (
                6 * np.clip(np.searchsorted(e_pl, a, side="right"), 0, 5) + np.clip(np.searchsorted(e_sl, b, side="right"), 0, 5),
                36 + 6 * np.clip(np.searchsorted(e_pt, c, side="right"), 0, 5) + np.clip(np.searchsorted(e_st, d, side="right"), 0, 5),
            )

        l_tr, t_tr = bids(pl_c[tr].ravel(), sl_c[tr].ravel(), pt_c[tr].ravel(), st_c[tr].ravel())
        y_tr = y_ms[tr].ravel()
        xtx = np.zeros((72, 72), dtype=float)
        xtx[np.arange(36), np.arange(36)] = np.bincount(l_tr, minlength=36)
        xtx[36 + np.arange(36), 36 + np.arange(36)] = np.bincount(t_tr - 36, minlength=36)
        cr = np.bincount(l_tr * 36 + (t_tr - 36), minlength=36 * 36).reshape(36, 36)
        xtx[:36, 36:] = cr
        xtx[36:, :36] = cr.T
        xty = np.zeros(72, dtype=float)
        xty[:36] = np.bincount(l_tr, weights=y_tr, minlength=36)
        xty[36:] = np.bincount(t_tr - 36, weights=y_tr, minlength=36)
        beta = np.linalg.solve(xtx + RIDGE_LAMBDA * np.eye(72), xty)
        l_te, t_te = bids(pl_c[te].ravel(), sl_c[te].ravel(), pt_c[te].ravel(), st_c[te].ravel())
        pred_ms[te] = (beta[l_te] + beta[t_te]).reshape(pred_ms[te].shape)
    ga = gaps_mat.copy()
    ga[:, :16] = np.maximum(h_gaps[:, 0, :] - 0.001 * pred_ms[:, 0, :], 1e-4)
    ga[:, 17:] = np.maximum(h_gaps[:, 1, :] - 0.001 * pred_ms[:, 1, :], 1e-4)
    return ga


def read_norway(sheet1: Path, sheet2: Path, sheet3: Path) -> dict:
    if sha256_file(sheet1) != S101B_DIGEST:
        raise ValueError(f"Checksum mismatch: {sheet1.name}")
    btab = defaultdict(list)
    with ZipFile(sheet1) as zf:
        with io.TextIOWrapper(zf.open("IsojunnoMiller_2018_btab.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["sfromtot"] in ("NA", "NaN", "") or r["duration"] in ("NA", "NaN", "") or r["pitch_var"] in ("NA", "NaN", ""):
                    continue
                t0 = float(r["sfromtot"])
                btab[r["ind"]].append((t0, t0 + float(r["duration"]), float(r["depth_mean"])))
    st_arrs = {}
    for tg, rows in btab.items():
        rows.sort(key=lambda x: x[0])
        st_arrs[tg] = np.array([x[0] for x in rows], dtype=float)

    for p, exp in zip((sheet2, sheet3), S243C_DIGESTS, strict=True):
        if sha256_file(p) != exp:
            raise ValueError(f"Checksum mismatch: {p.name}")

    gaps_l, pl_l, sl_l, pt_l, st_l = [], [], [], [], []
    tags_l, days_l, years_l, eras_l, rstarts_l, mamp_l, dkm_l, ici_ms_l = [], [], [], [], [], [], [], []
    n_clipped = 0
    for era, zp in (("DS2_0510", sheet2), ("DS3_1617", sheet3)):
        with ZipFile(zp) as zf:
            for name in sorted(zf.namelist()):
                tg = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)[1]
                yr = f"20{tg[2:4]}"
                mat = loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=S243C_FIELDS)
                times, pk, en, cl = (np.asarray(mat[f]) for f in S243C_FIELDS)
                g = np.diff(times)
                cuts = np.r_[0, np.flatnonzero((g <= 0) | (g > 0.200)) + 1, len(times)]
                good = (cl == 0) & np.isfinite(pk) & np.isfinite(en)
                rows_t = btab.get(tg, [])
                sa = st_arrs.get(tg, np.array([]))
                for start, stop in zip(cuts[:-1], cuts[1:]):
                    if stop - start < 73 or times[stop - 1] - times[start] < 3.0:
                        continue
                    f, e = np.searchsorted(times[start:stop], [times[start] + 0.500, times[stop - 1] - 0.500]) + start
                    for idx in range(int(f), int(e) - 33, 34):
                        lg = g[idx:idx + 33]
                        if not fast(lg):
                            continue
                        if not good[idx:idx + 34].all():
                            if np.any(cl[idx:idx + 34] != 0):
                                n_clipped += 1
                            continue
                        tm = float(0.5 * (times[idx] + times[idx + 33]))
                        if len(sa) == 0:
                            continue
                        j = int(np.searchsorted(sa, tm, side="right")) - 1
                        if not (j >= 0 and rows_t[j][0] <= tm <= rows_t[j][1]):
                            continue
                        pw = pk[idx:idx + 34].astype(float)
                        ew = en[idx:idx + 34].astype(float)
                        med_ici = float(np.median(lg))
                        gaps_l.append(lg.astype(float))
                        pl_l.append(pw[:-1])
                        sl_l.append(ew[:-1])
                        pt_l.append(pw[1:])
                        st_l.append(ew[1:])
                        tags_l.append(tg)
                        days_l.append(tg[:8])
                        years_l.append(yr)
                        eras_l.append(era)
                        rstarts_l.append(int(start))
                        mamp_l.append(max(parity_level(pw), parity_level(ew)))
                        dkm_l.append(rows_t[j][2] / 1000.0)
                        ici_ms_l.append(1000.0 * med_ici)
    return {
        "n_clipped_skipped": int(n_clipped),
        "gaps": np.asarray(gaps_l, dtype=float),
        "p_lead": np.asarray(pl_l, dtype=float),
        "s_lead": np.asarray(sl_l, dtype=float),
        "p_trail": np.asarray(pt_l, dtype=float),
        "s_trail": np.asarray(st_l, dtype=float),
        "tags": np.asarray(tags_l),
        "days": np.asarray(days_l),
        "years": np.asarray(years_l),
        "eras": np.asarray(eras_l),
        "run_starts": np.asarray(rstarts_l, dtype=np.int64),
        "m_amp": np.asarray(mamp_l, dtype=float),
        "depth_km": np.asarray(dkm_l, dtype=float),
        "ici_ms": np.asarray(ici_ms_l, dtype=float),
    }


def make_weights_s243c(days, tags, rstarts, mask):
    by_day = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for i in np.flatnonzero(mask):
        by_day[str(days[i])][str(tags[i])][int(rstarts[i])].append(i)
    vdays = sorted(
        d for d in by_day
        if sum(len(t) for t in by_day[d].values()) >= 10
        and sum(len(ii) for t in by_day[d].values() for ii in t.values()) >= 20
    )
    w = np.zeros(len(days), dtype=float)
    for d in vdays:
        tm = by_day[d]
        for tg, rm in tm.items():
            for rs, idxs in rm.items():
                ww = 1.0 / (len(vdays) * len(tm) * len(rm) * len(idxs))
                for i in idxs:
                    w[i] = ww
    return w


def weighted_quantile(vals: np.ndarray, weights: np.ndarray, q: float) -> float:
    order = np.argsort(vals)
    vs = vals[order]
    ws = weights[order]
    ws = ws / ws.sum()
    cdf = np.cumsum(ws) - 0.5 * ws
    return float(np.interp(q, cdf, vs))


def weighted_winsor_mean(vals: np.ndarray, weights: np.ndarray, lo_q: float = 0.05, hi_q: float = 0.95) -> float:
    lo = weighted_quantile(vals, weights, lo_q)
    hi = weighted_quantile(vals, weights, hi_q)
    clipped = np.clip(vals, lo, hi)
    return float(np.dot(weights / weights.sum(), clipped))


def lodo_within_day_mse(y: np.ndarray, X: np.ndarray, days: np.ndarray, w_base: np.ndarray) -> tuple[float, np.ndarray, list[str]]:
    """Exact leave-one-day-out within-day weighted MSE. Returns (total_mse, per_day_se, day_list)."""
    ok = np.isfinite(y) & (w_base > 0)
    if X.shape[1] > 0:
        ok &= np.all(np.isfinite(X), axis=1)
    idx = np.flatnonzero(ok)
    w = w_base[idx] / w_base[idx].sum()
    yy, dd = y[idx], days[idx]
    u_days = sorted(set(dd.tolist()))
    p = X.shape[1]

    yc_by_d, xc_by_d, wm_by_d = [], [], []
    d_xtx = np.zeros((len(u_days), p, p), dtype=float)
    d_xty = np.zeros((len(u_days), p), dtype=float)
    for k, d in enumerate(u_days):
        m = dd == d
        wm = w[m]
        wd = wm / wm.sum()
        yc = yy[m] - float(np.dot(wd, yy[m]))
        yc_by_d.append(yc)
        wm_by_d.append(wm)
        if p > 0:
            xm = X[idx[m]]
            xc = xm - (wd @ xm)[None, :]
            xc_by_d.append(xc)
            wxc = xc * wm[:, None]
            d_xtx[k] = wxc.T @ xc
            d_xty[k] = wxc.T @ yc

    tot_xtx = d_xtx.sum(axis=0)
    tot_xty = d_xty.sum(axis=0)
    se_day = np.zeros(len(u_days), dtype=float)
    for k in range(len(u_days)):
        if p == 0:
            res = yc_by_d[k]
        else:
            beta = np.linalg.solve(tot_xtx - d_xtx[k], tot_xty - d_xty[k])
            res = yc_by_d[k] - xc_by_d[k] @ beta
        se_day[k] = float(np.dot(wm_by_d[k], res * res))
    return float(se_day.sum()), se_day, u_days


def full_within_day_ols(y: np.ndarray, X: np.ndarray, days: np.ndarray, w_base: np.ndarray, names: tuple[str, ...], seed: int = SEED) -> dict:
    ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1) & (w_base > 0)
    idx = np.flatnonzero(ok)
    w = w_base[idx] / w_base[idx].sum()
    yy, XX, dd = y[idx], X[idx], days[idx]
    u_days = sorted(set(dd.tolist()))
    p = XX.shape[1]
    d_xtx = np.zeros((len(u_days), p, p), dtype=float)
    d_xty = np.zeros((len(u_days), p), dtype=float)
    for k, d in enumerate(u_days):
        m = dd == d
        wm = w[m]
        wd = wm / wm.sum()
        xc = XX[m] - (wd @ XX[m])[None, :]
        yc = yy[m] - float(np.dot(wd, yy[m]))
        wxc = xc * wm[:, None]
        d_xtx[k] = wxc.T @ xc
        d_xty[k] = wxc.T @ yc
    beta = np.linalg.solve(d_xtx.sum(axis=0), d_xty.sum(axis=0))
    ch = np.random.default_rng(seed).integers(len(u_days), size=(N_BOOT, len(u_days)))
    boots = np.empty((N_BOOT, p), dtype=float)
    for b in range(N_BOOT):
        boots[b] = np.linalg.solve(d_xtx[ch[b]].sum(axis=0), d_xty[ch[b]].sum(axis=0))
    out = {}
    for j, nm in enumerate(names):
        lo, hi = np.percentile(boots[:, j], [2.5, 97.5])
        out[nm] = {
            "beta": float(beta[j]),
            "day_ci95": [float(lo), float(hi)],
            "p_boot_2s": min(1.0, float(2.0 * min(np.mean(boots[:, j] >= 0), np.mean(boots[:, j] <= 0)))),
        }
    return out


def compare_lodo_models(y: np.ndarray, depth_km: np.ndarray, log_ici: np.ndarray, days: np.ndarray, w_all: np.ndarray, with_ici: bool) -> dict:
    base_cols = (log_ici[:, None],) if with_ici else ()
    def build(*extra):
        cols = base_cols + tuple(e[:, None] for e in extra)
        return np.hstack(cols) if cols else np.zeros((len(y), 0), dtype=float)

    mse0, se0, u_days = lodo_within_day_mse(y, build(), days, w_all)
    mse_lin, se_lin, _ = lodo_within_day_mse(y, build(depth_km), days, w_all)
    steps = {}
    se_steps = {}
    for c in STEP_GRID:
        ind = (depth_km >= c).astype(float)
        mc, sc, _ = lodo_within_day_mse(y, build(ind), days, w_all)
        key = f"{c:.2f}"
        steps[key] = {"mse": mc, "delta_vs_m0": mse0 - mc, "delta_vs_lin": mse_lin - mc}
        se_steps[key] = sc
    ind050 = (depth_km >= 0.50).astype(float)
    mse_ls, se_ls, _ = lodo_within_day_mse(y, build(depth_km, ind050), days, w_all)

    # Best step threshold across [0.40, 0.60]
    cand_keys = [f"{c:.2f}" for c in STEP_GRID if 0.40 <= c <= 0.60]
    best_k = min(cand_keys, key=lambda k: steps[k]["mse"])
    best_all_k = min(steps, key=lambda k: steps[k]["mse"])

    # Day bootstrap CI on per-day SE(M1_LINEAR) - SE(M2_best)
    diff_d = se_lin - se_steps[best_k]
    w_d = np.array([float(w_all[days == d].sum()) for d in u_days])
    w_d /= w_d.sum()
    ch = np.random.default_rng(SEED).integers(len(u_days), size=(N_BOOT, len(u_days)))
    # Resample per-day MSE diff normalized by sum of resampled day weights
    bs = diff_d[ch].sum(axis=1) / w_d[ch].sum(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])

    names = (("log_ici",) if with_ici else ()) + ("depth_km", "step_050")
    m3_coefs = full_within_day_ols(y, build(depth_km, ind050), days, w_all, names)

    return {
        "n_days": len(u_days),
        "m0_mse": mse0,
        "m1_linear": {"mse": mse_lin, "delta_vs_m0": mse0 - mse_lin},
        "m2_steps": steps,
        "best_step_40_60": best_k,
        "best_step_all": best_all_k,
        "step_vs_lin_delta_mse": float(mse_lin - steps[best_k]["mse"]),
        "step_vs_lin_day_ci95": [float(lo), float(hi)],
        "m3_lin_step_050": {"mse": mse_ls, "delta_vs_m0": mse0 - mse_ls, "coefs": m3_coefs},
    }


def summarize_tail_bin(dp: np.ndarray, ds_: np.ndarray, phi: np.ndarray, mamp: np.ndarray, days: np.ndarray, tags: np.ndarray, rstarts: np.ndarray, mask: np.ndarray) -> dict:
    w = make_weights_s243c(days, tags, rstarts, mask)
    ok = (w > 0) & np.isfinite(dp) & np.isfinite(phi)
    if not np.any(ok):
        return {"n_windows": int(np.count_nonzero(mask)), "n_days": 0}
    wk = w[ok] / w[ok].sum()
    dpk, dsk, phk, mak, ddk, tgk = dp[ok], ds_[ok], phi[ok], mamp[ok], days[ok], tags[ok]
    u_days = sorted(set(ddk.tolist()))
    day_num = np.array([float(np.dot(wk[ddk == d], dpk[ddk == d])) for d in u_days])
    day_den = np.array([float(wk[ddk == d].sum()) for d in u_days])
    wmean = float(day_num.sum())
    ch = np.random.default_rng(SEED).integers(len(u_days), size=(N_BOOT, len(u_days)))
    bs = day_num[ch].sum(axis=1) / day_den[ch].sum(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])

    # Top-3 tags by weighted absolute contribution |sum w_i dp_i|
    by_tag = defaultdict(float)
    by_tag_w = defaultdict(float)
    for i in range(len(tgk)):
        by_tag[str(tgk[i])] += float(wk[i] * dpk[i])
        by_tag_w[str(tgk[i])] += float(wk[i])
    top3 = sorted(by_tag.items(), key=lambda kv: abs(kv[1]), reverse=True)[:3]

    # Stratify by m_amp band
    bands = {}
    for bn, b_lo, b_hi in MAMP_BANDS:
        bm = (mak > b_lo) & (mak <= b_hi) if np.isfinite(b_lo) else (mak <= b_hi)
        if not np.any(bm):
            bands[bn] = {"n_windows": 0}
            continue
        wb = wk[bm] / wk[bm].sum()
        bands[bn] = {
            "n_windows": int(np.count_nonzero(bm)),
            "weight_share": float(wk[bm].sum()),
            "mean_dp": float(np.dot(wb, dpk[bm])),
            "median_dp": weighted_quantile(dpk[bm], wb, 0.5),
            "frac_echo_pol": float(np.dot(wb, (phk[bm] < 0).astype(float))),
        }

    return {
        "n_windows": int(np.count_nonzero(ok)),
        "n_days": len(u_days),
        "n_tags": len(by_tag),
        "dp_mean": wmean,
        "dp_day_ci95": [float(lo), float(hi)],
        "dp_median": weighted_quantile(dpk, wk, 0.5),
        "dp_winsor_5_95": weighted_winsor_mean(dpk, wk, 0.05, 0.95),
        "ds_mean": float(np.dot(wk, dsk)),
        "phi_mean": float(np.dot(wk, phk)),
        "frac_echo_pol": float(np.dot(wk, (phk < 0).astype(float))),
        "frac_dp_neg": float(np.dot(wk, (dpk < 0).astype(float))),
        "top3_tags_weighted_dp": [{"tag": k, "w_dp": v, "w_share": by_tag_w[k], "tag_mean_dp": v / by_tag_w[k]} for k, v in top3],
        "m_amp_bands": bands,
    }


def per_year_pair_a(nyq_raw, nyq_cv, phi_p, tags, years, rstarts, dkm):
    by_tag = defaultdict(lambda: ([], [], ""))
    for i in range(len(tags)):
        d = float(dkm[i])
        if d < 0.45:
            by_tag[str(tags[i])][0].append(i)
            if not by_tag[str(tags[i])][2]:
                by_tag[str(tags[i])] = (by_tag[str(tags[i])][0], by_tag[str(tags[i])][1], str(years[i]))
        elif d > 0.55:
            by_tag[str(tags[i])][1].append(i)
            if not by_tag[str(tags[i])][2]:
                by_tag[str(tags[i])] = (by_tag[str(tags[i])][0], by_tag[str(tags[i])][1], str(years[i]))

    def req_mean(arr, idxs):
        rm = defaultdict(list)
        for i in idxs:
            if np.isfinite(arr[i]):
                rm[int(rstarts[i])].append(arr[i])
        return float(np.mean([np.mean(v) for v in rm.values()]))

    by_yr = defaultdict(list)
    for tg in sorted(by_tag):
        a, b, yr = by_tag[tg]
        if len(a) >= 10 and len(b) >= 10:
            by_yr[yr].append((
                tg,
                req_mean(nyq_raw, b) - req_mean(nyq_raw, a),
                req_mean(nyq_cv, b) - req_mean(nyq_cv, a),
                req_mean(phi_p, b) - req_mean(phi_p, a),
            ))
    out = {}
    for yr in sorted(by_yr):
        rows = by_yr[yr]
        out[yr] = {
            "n_deps": len(rows),
            "tags": [r[0] for r in rows],
            "nyq_raw_diff": float(np.mean([r[1] for r in rows])),
            "nyq_cv6x6_diff": float(np.mean([r[2] for r in rows])),
            "phi_ici_ppeak_diff": float(np.mean([r[3] for r in rows])),
            "n_neg_nyq_raw": int(sum(r[1] < 0 for r in rows)),
        }
    return out


def analyze(ds: dict) -> dict:
    gaps = ds["gaps"]
    tags, days, years, rstarts, mamp, dkm, ici_ms = (
        ds["tags"], ds["days"], ds["years"], ds["run_starts"], ds["m_amp"], ds["depth_km"], ds["ici_ms"],
    )
    nyq_raw = quad_nyquist(gaps)
    rkeys = [(str(tags[i]), int(rstarts[i])) for i in range(len(tags))]
    adj = fit_predict_6x6_cv(gaps, ds["p_lead"], ds["s_lead"], ds["p_trail"], ds["s_trail"], rkeys)
    nyq_cv = quad_nyquist(adj)
    pol = compute_polarity(gaps, ds["p_lead"], ds["s_lead"], ds["p_trail"], ds["s_trail"])
    log_ici = np.log(ici_ms / 1000.0)

    m_all = np.ones(len(tags), dtype=bool)
    m_oth = ~np.isin(tags, list(ECHO_4))
    m_ech = ~m_oth
    w_all = make_weights_s243c(days, tags, rstarts, m_all)

    # Part 1: 100 m depth profile
    def profile_100m(gmask):
        out = {}
        for bn, lo, hi in DEPTH_100M_EDGES:
            bm = gmask & (dkm >= lo) & (dkm < hi)
            wb = make_weights_s243c(days, tags, rstarts, bm)
            ok = wb > 0
            if not np.any(ok):
                out[bn] = {"n_windows": int(np.count_nonzero(bm)), "n_days": 0}
                continue
            wn = wb[ok] / wb[ok].sum()
            okp = ok & np.isfinite(pol["phi_ici_ppeak"])
            wnp = wb[okp] / wb[okp].sum()
            out[bn] = {
                "n_windows": int(np.count_nonzero(ok)),
                "n_days": len(set(days[ok].tolist())),
                "nyq_raw": float(np.dot(wn, nyq_raw[ok])),
                "nyq_cv6x6": float(np.dot(wn, nyq_cv[ok])),
                "m_amp": float(np.dot(wn, mamp[ok])),
                "phi_ici_ppeak": float(np.dot(wnp, pol["phi_ici_ppeak"][okp])),
                "med_ici_ms": float(np.dot(wn, ici_ms[ok])),
            }
        return out

    p100_all = profile_100m(m_all)
    p100_oth = profile_100m(m_oth)

    # LODO model comparison
    lodo_nyq_ici = compare_lodo_models(nyq_raw, dkm, log_ici, days, w_all, with_ici=True)
    lodo_nyq_noici = compare_lodo_models(nyq_raw, dkm, log_ici, days, w_all, with_ici=False)
    lodo_cv_ici = compare_lodo_models(nyq_cv, dkm, log_ici, days, w_all, with_ici=True)
    year_pair_a = per_year_pair_a(nyq_raw, nyq_cv, pol["phi_ici_ppeak"], tags, years, rstarts, dkm)

    # Part 2: High-Nyquist & all-window tail reversal decomposition
    tails_hi = {}
    tails_all = {}
    for sname, sm in (("ALL_28", m_all), ("OTHER_24", m_oth), ("ECHO_4", m_ech)):
        tails_hi[sname] = {
            bn: summarize_tail_bin(
                pol["dp_start_lms"], pol["ds_start_lms"], pol["phi_ici_ppeak"], mamp, days, tags, rstarts,
                sm & (nyq_raw > 1.0) & (ici_ms >= lo) & (ici_ms < hi),
            )
            for bn, lo, hi in ICI_BINS
        }
        if sname != "ECHO_4":
            tails_all[sname] = {
                bn: summarize_tail_bin(
                    pol["dp_start_lms"], pol["ds_start_lms"], pol["phi_ici_ppeak"], mamp, days, tags, rstarts,
                    sm & (ici_ms >= lo) & (ici_ms < hi),
                )
                for bn, lo, hi in ICI_BINS
            }

    # Frozen verdicts
    best_k = lodo_nyq_ici["best_step_40_60"]
    step_ci = lodo_nyq_ici["step_vs_lin_day_ci95"]
    m3_c = lodo_nyq_ici["m3_lin_step_050"]["coefs"]
    if step_ci[0] > 0.0 and m3_c["step_050"]["day_ci95"][1] < 0.0:
        v_shape = "SHARP_STEP_AT_500M"
    elif (
        lodo_nyq_ici["m1_linear"]["mse"] <= min(v["mse"] for v in lodo_nyq_ici["m2_steps"].values())
        or (m3_c["depth_km"]["day_ci95"][1] < 0.0 and m3_c["step_050"]["day_ci95"][0] <= 0.0 <= m3_c["step_050"]["day_ci95"][1])
    ):
        v_shape = "LINEAR_DEPTH_GRADIENT"
    else:
        v_shape = "SMOOTH_OR_MIXED_STEP"

    def tail_verdict(bdict):
        if bdict["n_days"] == 0:
            return "NO_DATA"
        if bdict["dp_day_ci95"][1] < 0.0 and bdict["dp_median"] < 0.0 and bdict["frac_echo_pol"] > 0.55:
            return "ROBUST_ECHO_POLARITY"
        if (bdict["dp_day_ci95"][0] <= 0.0 <= bdict["dp_day_ci95"][1]) or bdict["dp_mean"] >= 0.0 or (bdict["dp_median"] >= 0.0 and bdict["dp_mean"] < 0.0):
            return "OUTLIER_OR_ECHO4_DRIVEN"
        return "MIXED_TAIL_REVERSAL"

    v_lt18 = tail_verdict(tails_hi["OTHER_24"]["lt_18ms"])
    v_ge32 = tail_verdict(tails_hi["OTHER_24"]["ge_32ms"])

    return {
        "verdict_shape": v_shape,
        "verdict_lt18": v_lt18,
        "verdict_ge32": v_ge32,
        "n_windows": int(len(tags)),
        "n_tags": int(len(set(tags.tolist()))),
        "n_days": int(len(set(days.tolist()))),
        "n_clipped_skipped": ds["n_clipped_skipped"],
        "checksums": {
            "Data_Sheet_1.ZIP": S101B_DIGEST,
            "data_sheet_2.zip": S243C_DIGESTS[0],
            "data_sheet_3.zip": S243C_DIGESTS[1],
        },
        "profile_100m_all28": p100_all,
        "profile_100m_other24": p100_oth,
        "lodo_nyq_with_ici": lodo_nyq_ici,
        "lodo_nyq_depth_only": lodo_nyq_noici,
        "lodo_cv6x6_with_ici": lodo_cv_ici,
        "per_year_pair_a": year_pair_a,
        "tails_hi_nyq": tails_hi,
        "tails_all_win": tails_all,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sheet1", type=Path, required=True)
    ap.add_argument("--sheet2", type=Path, required=True)
    ap.add_argument("--sheet3", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    res = analyze(read_norway(args.sheet1, args.sheet2, args.sheet3))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT_SHAPE: {res['verdict_shape']} | VERDICT_LT18: {res['verdict_lt18']} | VERDICT_GE32: {res['verdict_ge32']}")
    print(f"n_windows={res['n_windows']} n_tags={res['n_tags']} n_days={res['n_days']} clipped_skipped={res['n_clipped_skipped']}")
    print("=== 100 m Depth Profile (ALL_28) ===")
    for bn, bv in res["profile_100m_all28"].items():
        if bv["n_days"] == 0:
            print(f"  {bn:9s} w={bv['n_windows']:5d} d= 0")
            continue
        print(f"  {bn:9s} w={bv['n_windows']:5d} d={bv['n_days']:2d} nyq={bv['nyq_raw']:+.4f} cv={bv['nyq_cv6x6']:+.4f} m_amp={bv['m_amp']:.4f} phi_p={bv['phi_ici_ppeak']:+.4f} ici={bv['med_ici_ms']:.1f}")
    l = res["lodo_nyq_with_ici"]
    print(f"=== LODO nyq_raw (+ log_ici) m0={l['m0_mse']:.6f} lin_dMSE={l['m1_linear']['delta_vs_m0']:+.6f} best_step={l['best_step_40_60']} dMSE_vs_lin={l['step_vs_lin_delta_mse']:+.6f} {l['step_vs_lin_day_ci95']} ===")
    for k, v in l["m2_steps"].items():
        print(f"  step {k}: dMSE_m0={v['delta_vs_m0']:+.6f} dMSE_lin={v['delta_vs_lin']:+.6f}")
    m3 = l["m3_lin_step_050"]
    print(f"  M3 dMSE_m0={m3['delta_vs_m0']:+.6f} coefs={ {k: (round(v['beta'],4), [round(x,3) for x in v['day_ci95']]) for k,v in m3['coefs'].items()} }")
    print("=== Per-Year Pair A (<450m vs >550m) ===")
    for yr, yv in res["per_year_pair_a"].items():
        print(f"  {yr}: nd={yv['n_deps']:2d} nyq_raw={yv['nyq_raw_diff']:+.4f} (neg={yv['n_neg_nyq_raw']}/{yv['n_deps']}) cv={yv['nyq_cv6x6_diff']:+.4f} phi_p={yv['phi_ici_ppeak_diff']:+.4f}")
    print("=== High-Nyquist ICI Tails (dp_start_lms) ===")
    for sn in ("ALL_28", "OTHER_24", "ECHO_4"):
        for bn in ("lt_18ms", "18_24ms", "24_32ms", "ge_32ms"):
            bv = res["tails_hi_nyq"][sn][bn]
            if bv["n_days"] == 0:
                print(f"  {sn:8s} {bn:7s} w={bv['n_windows']:4d} d= 0")
                continue
            print(f"  {sn:8s} {bn:7s} w={bv['n_windows']:4d} d={bv['n_days']:2d} mean={bv['dp_mean']:+.4f} [{bv['dp_day_ci95'][0]:+.3f},{bv['dp_day_ci95'][1]:+.3f}] med={bv['dp_median']:+.4f} win5={bv['dp_winsor_5_95']:+.4f} frac_e={bv['frac_echo_pol']:.3f} frac_dpn={bv['frac_dp_neg']:.3f}")


if __name__ == "__main__":
    main()
