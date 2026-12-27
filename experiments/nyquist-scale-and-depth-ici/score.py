"""Part 1: Scale-matched buzz vs sub-buzz pitch test on Azores sw17_196a.
Part 2: Joint 4-predictor within-day OLS (depth_km, log_ici, log_pitch_var, log_odba) on Norway S101B x S243C.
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

BUZZ_DIGEST = "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2"
DIVE_DIGEST = "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"
S101B_DIGEST = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
S243C_DIGESTS = (
    "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
)
S243C_FIELDS = ("sfromtot", "ppeak", "sel90", "clipped")
ECHO_4 = frozenset(("sw09_142a", "sw09_153a", "sw09_160a", "sw16_136a"))
PRED_NAMES = ("depth_km", "log_ici", "log_pitch_var", "log_odba")
DEPTH_BINS = (
    ("lt_250m", -np.inf, 0.25),
    ("250_500m", 0.25, 0.50),
    ("500_800m", 0.50, 0.80),
    ("ge_800m", 0.80, np.inf),
)
SEED = 20261224
N_BOOT = 2_000
RIDGE_LAMBDA = 1e-6
QUANTILES = np.array([1, 2, 3, 4, 5], dtype=float) / 6.0

X16 = np.linspace(-1.0, 1.0, 16)
D_LIN = np.column_stack((np.ones(16), X16))
D_QUAD = np.column_stack((np.ones(16), X16, X16 * X16))
Q16_LIN = np.eye(16) - D_LIN @ np.linalg.pinv(D_LIN)
Q16_QUAD = np.eye(16) - D_QUAD @ np.linalg.pinv(D_QUAD)


def sha256_file(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fast(gaps: np.ndarray) -> bool:
    return bool(np.all((gaps >= 0.012) & (gaps <= 0.100)))


def parity_level(level: np.ndarray) -> float:
    return float(abs(level[::2].mean() - level[1::2].mean()))


def quad_nyquist_and_s2(gaps_mat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    logs = np.log(gaps_mat)
    q1 = logs[:, :16] @ Q16_QUAD.T
    q2 = logs[:, 17:] @ Q16_QUAD.T

    def spec(r):
        x = np.fft.rfft(r, axis=1)[:, 1:]
        p = x.real * x.real + x.imag * x.imag
        den = 2.0 * p[:, :7].sum(axis=1) + p[:, 7]
        out = np.zeros_like(p)
        ok = den > 1e-20
        out[ok] = 15.0 * p[ok] / den[ok, None]
        return out

    sp = 0.5 * (spec(q1) + spec(q2))
    return sp[:, 7] - sp[:, 6], sp[:, 1]


def buzz_log_pitch_var(t0: float, t1: float, d_start: float, fs: float, pitch_deg: np.ndarray) -> float:
    i0 = max(0, int(np.floor((t0 - d_start) * fs)))
    i1 = min(len(pitch_deg), int(np.ceil((t1 - d_start) * fs)) + 1)
    if i1 - i0 < 3:
        return float("nan")
    seg = pitch_deg[i0:i1]
    if not np.all(np.isfinite(seg)):
        return float("nan")
    prad = seg * (np.pi / 180.0)
    return float(np.log(float(np.var(prad, ddof=0)) + 1e-4))


def read_azores_scale(buzz_mat: Path, dive_mat: Path, field: str) -> dict:
    if sha256_file(buzz_mat) != BUZZ_DIGEST:
        raise ValueError(f"Checksum mismatch: {buzz_mat.name}")
    if sha256_file(dive_mat) != DIVE_DIGEST:
        raise ValueError(f"Checksum mismatch: {dive_mat.name}")
    buzzes = loadmat(str(buzz_mat), squeeze_me=True, struct_as_record=False)["buzz"]
    dives = loadmat(str(dive_mat), squeeze_me=True, struct_as_record=False)["diving"]

    gaps_l, dive_l, run_l, bz_l, bpv_l, lpr_l, dep_l = [], [], [], [], [], [], []
    rid = 0
    for bi, b in enumerate(buzzes):
        times = np.atleast_1d(np.asarray(getattr(b, field), dtype=float)).ravel()
        dv = int(getattr(b, "dive_no"))
        d = dives[dv - 1]
        ds, fs = float(d.dive_start), float(d.depth_fs)
        depth = np.asarray(d.depth_data, dtype=float)
        pitch = np.asarray(d.pitch_data, dtype=float)
        bpv = buzz_log_pitch_var(float(b.start), float(b.end), ds, fs, pitch)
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
                i0 = max(0, int(np.floor((times[idx] - ds) * fs)))
                i1 = min(len(depth), int(np.ceil((times[idx + 33] - ds) * fs)) + 1)
                if i1 - i0 >= 3 and np.all(np.isfinite(pitch[i0:i1])) and np.all(np.isfinite(depth[i0:i1])):
                    lpr = float(np.log(float(np.mean(np.abs(np.diff(pitch[i0:i1]))) * fs) + 1e-4))
                    dkm = float(np.mean(depth[i0:i1]) / 1000.0)
                else:
                    lpr = float("nan")
                    dkm = float("nan")
                gaps_l.append(lg)
                dive_l.append(dv)
                run_l.append(rid)
                bz_l.append(bi)
                bpv_l.append(bpv)
                lpr_l.append(lpr)
                dep_l.append(dkm)
                added = True
            if added:
                rid += 1

    lpr_arr = np.asarray(lpr_l, dtype=float)
    bz_arr = np.asarray(bz_l, dtype=np.int64)
    rel_lpr = np.full_like(lpr_arr, np.nan)
    for bi in np.unique(bz_arr):
        m = (bz_arr == bi) & np.isfinite(lpr_arr)
        if np.any(m):
            rel_lpr[m] = lpr_arr[m] - float(np.mean(lpr_arr[m]))

    return {
        "gaps": np.asarray(gaps_l, dtype=float),
        "dive": np.asarray(dive_l, dtype=np.int64),
        "run": np.asarray(run_l, dtype=np.int64),
        "buzz_log_pitch_var": np.asarray(bpv_l, dtype=float),
        "win_log_pitch_rate": lpr_arr,
        "win_log_pitch_rate_rel": rel_lpr,
        "depth_km": np.asarray(dep_l, dtype=float),
    }


def make_weights_az(dives: np.ndarray, runs: np.ndarray) -> np.ndarray:
    by_cl = defaultdict(lambda: defaultdict(list))
    for i in range(len(dives)):
        by_cl[int(dives[i])][int(runs[i])].append(i)
    w = np.zeros(len(dives), dtype=float)
    n_cl = len(by_cl)
    for dv, rmap in by_cl.items():
        n_r = len(rmap)
        for rid, idxs in rmap.items():
            ww = 1.0 / (n_cl * n_r * len(idxs))
            for i in idxs:
                w[i] = ww
    return w


def within_cluster_1d(y: np.ndarray, x: np.ndarray, clusters: np.ndarray, w_base: np.ndarray, seed: int = SEED) -> dict:
    ok = np.isfinite(y) & np.isfinite(x) & (w_base > 0)
    idx = np.flatnonzero(ok)
    w = w_base[idx] / w_base[idx].sum()
    yy, xx, cl = y[idx], x[idx], clusters[idx]
    u_cl = sorted(set(cl.tolist()))
    sxx, sxy = [], []
    for c in u_cl:
        m = cl == c
        wc = w[m] / w[m].sum()
        xc = xx[m] - float(np.dot(wc, xx[m]))
        yc = yy[m] - float(np.dot(wc, yy[m]))
        sxx.append(float(np.dot(w[m], xc * xc)))
        sxy.append(float(np.dot(w[m], xc * yc)))
    sxx = np.asarray(sxx, dtype=float)
    sxy = np.asarray(sxy, dtype=float)
    beta = float(sxy.sum() / sxx.sum())
    ch = np.random.default_rng(seed).integers(len(u_cl), size=(N_BOOT, len(u_cl)))
    bs = sxy[ch].sum(axis=1) / np.maximum(sxx[ch].sum(axis=1), 1e-20)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    lodo = (sxy.sum() - sxy) / np.maximum(sxx.sum() - sxx, 1e-20)
    return {
        "n_windows": int(len(idx)),
        "n_clusters": int(len(u_cl)),
        "beta": beta,
        "ci95": [float(lo), float(hi)],
        "p_boot_2s": min(1.0, float(2.0 * min(np.mean(bs >= 0), np.mean(bs <= 0)))),
        "lodo_range": [float(lodo.min()), float(lodo.max())],
    }


def analyze_azores(ds: dict) -> dict:
    nyq, s2 = quad_nyquist_and_s2(ds["gaps"])
    w = make_weights_az(ds["dive"], ds["run"])
    return {
        "n_windows": int(len(nyq)),
        "n_dives": int(len(set(ds["dive"].tolist()))),
        "overall_nyq": float(np.dot(w, nyq)),
        "overall_s2": float(np.dot(w, s2)),
        "nyq_slopes_within_dive": {
            "buzz_log_pitch_var": within_cluster_1d(nyq, ds["buzz_log_pitch_var"], ds["dive"], w),
            "win_log_pitch_rate": within_cluster_1d(nyq, ds["win_log_pitch_rate"], ds["dive"], w),
            "win_log_pitch_rate_rel": within_cluster_1d(nyq, ds["win_log_pitch_rate_rel"], ds["dive"], w),
            "depth_km": within_cluster_1d(nyq, ds["depth_km"], ds["dive"], w),
        },
        "s2_slopes_within_dive": {
            "buzz_log_pitch_var": within_cluster_1d(s2, ds["buzz_log_pitch_var"], ds["dive"], w),
            "win_log_pitch_rate_rel": within_cluster_1d(s2, ds["win_log_pitch_rate_rel"], ds["dive"], w),
            "depth_km": within_cluster_1d(s2, ds["depth_km"], ds["dive"], w),
        },
    }


def joint_within_day_ols(y: np.ndarray, X: np.ndarray, days: np.ndarray, w_base: np.ndarray, seed: int = SEED) -> dict:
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
    lo = np.percentile(boots, 2.5, axis=0)
    hi = np.percentile(boots, 97.5, axis=0)

    years = sorted({d[:4] for d in u_days})
    loyo = np.empty((len(years), p), dtype=float)
    tot_xtx, tot_xty = d_xtx.sum(axis=0), d_xty.sum(axis=0)
    for yi, yr in enumerate(years):
        ym = np.array([d.startswith(yr) for d in u_days])
        loyo[yi] = np.linalg.solve(tot_xtx - d_xtx[ym].sum(axis=0), tot_xty - d_xty[ym].sum(axis=0))

    coefs = {}
    for j, name in enumerate(PRED_NAMES):
        coefs[name] = {
            "beta": float(beta[j]),
            "day_ci95": [float(lo[j]), float(hi[j])],
            "p_boot_2s": min(1.0, float(2.0 * min(np.mean(boots[:, j] >= 0), np.mean(boots[:, j] <= 0)))),
            "loyo_range": [float(loyo[:, j].min()), float(loyo[:, j].max())],
        }
    return {"n_windows": int(len(idx)), "n_days": int(len(u_days)), "n_years": int(len(years)), "coefs": coefs}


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
                btab[r["ind"]].append((t0, t0 + float(r["duration"]), float(r["pitch_var"]), float(r["odba_rms"]), float(r["depth_mean"])))
    st_arrs = {}
    for tg, rows in btab.items():
        rows.sort(key=lambda x: x[0])
        st_arrs[tg] = np.array([x[0] for x in rows], dtype=float)

    for p, exp in zip((sheet2, sheet3), S243C_DIGESTS, strict=True):
        if sha256_file(p) != exp:
            raise ValueError(f"Checksum mismatch: {p.name}")

    gaps_l, pl_l, sl_l, pt_l, st_l, tags_l, days_l, rstarts_l, mamp_l, X_l, ici_ms_l = (
        [], [], [], [], [], [], [], [], [], [], []
    )
    for zp in (sheet2, sheet3):
        with ZipFile(zp) as zf:
            for name in sorted(zf.namelist()):
                tg = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)[1]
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
                        if not good[idx:idx + 34].all() or not fast(lg):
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
                        rstarts_l.append(int(start))
                        mamp_l.append(max(parity_level(pw), parity_level(ew)))
                        X_l.append((rows_t[j][4] / 1000.0, np.log(med_ici), np.log(rows_t[j][2] + 1e-4), np.log(rows_t[j][3])))
                        ici_ms_l.append(1000.0 * med_ici)
    return {
        "gaps": np.asarray(gaps_l, dtype=float),
        "p_lead": np.asarray(pl_l, dtype=float),
        "s_lead": np.asarray(sl_l, dtype=float),
        "p_trail": np.asarray(pt_l, dtype=float),
        "s_trail": np.asarray(st_l, dtype=float),
        "tags": np.asarray(tags_l),
        "days": np.asarray(days_l),
        "run_starts": np.asarray(rstarts_l, dtype=np.int64),
        "m_amp": np.asarray(mamp_l, dtype=float),
        "X": np.asarray(X_l, dtype=float),
        "ici_ms": np.asarray(ici_ms_l, dtype=float),
    }


def make_weights_s243c(days, tags, rstarts, mask):
    by_day = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for i in np.flatnonzero(mask):
        by_day[str(days[i])][str(tags[i])][int(rstarts[i])].append(i)
    vdays = sorted(d for d in by_day if sum(len(t) for t in by_day[d].values()) >= 10 and sum(len(ii) for t in by_day[d].values() for ii in t.values()) >= 20)
    w = np.zeros(len(days), dtype=float)
    for d in vdays:
        tm = by_day[d]
        for tg, rm in tm.items():
            for rs, idxs in rm.items():
                ww = 1.0 / (len(vdays) * len(tm) * len(rm) * len(idxs))
                for i in idxs:
                    w[i] = ww
    return w


def analyze_norway(ds: dict, gmask: np.ndarray) -> dict:
    idx = np.flatnonzero(gmask)
    gaps, tags, days, rstarts, mamp, X, ici_ms = (
        ds["gaps"][idx], ds["tags"][idx], ds["days"][idx], ds["run_starts"][idx],
        ds["m_amp"][idx], ds["X"][idx], ds["ici_ms"][idx],
    )
    nyq_raw, s2_raw = quad_nyquist_and_s2(gaps)
    rkeys = [(str(tags[i]), int(rstarts[i])) for i in range(len(idx))]
    adj = fit_predict_6x6_cv(gaps, ds["p_lead"][idx], ds["s_lead"][idx], ds["p_trail"][idx], ds["s_trail"][idx], rkeys)
    nyq_cv, _ = quad_nyquist_and_s2(adj)
    w_all = make_weights_s243c(days, tags, rstarts, np.ones(len(idx), dtype=bool))
    w_flat = make_weights_s243c(days, tags, rstarts, mamp <= 0.15)

    joint = {
        "nyquist_spike_raw": joint_within_day_ols(nyq_raw, X, days, w_all),
        "nyquist_spike_cv6x6": joint_within_day_ols(nyq_cv, X, days, w_all),
        "nyquist_spike_flat015": joint_within_day_ols(nyq_raw, X, days, w_flat),
        "m_amp": joint_within_day_ols(mamp, X, days, w_all),
        "s2_raw": joint_within_day_ols(s2_raw, X, days, w_all),
    }
    bins = {}
    dkm = X[:, 0]
    for bname, lo, hi in DEPTH_BINS:
        bm = (dkm >= lo) & (dkm < hi)
        wb = make_weights_s243c(days, tags, rstarts, bm)
        ok = wb > 0
        if not np.any(ok):
            bins[bname] = {"n_windows": int(np.count_nonzero(bm)), "n_days": 0}
            continue
        bins[bname] = {
            "n_windows": int(np.count_nonzero(ok)),
            "n_days": int(len(set(days[ok].tolist()))),
            "nyq_raw": float(np.dot(wb[ok], nyq_raw[ok])),
            "nyq_cv6x6": float(np.dot(wb[ok], nyq_cv[ok])),
            "m_amp": float(np.dot(wb[ok], mamp[ok])),
            "med_ici_ms": float(np.dot(wb[ok], ici_ms[ok])),
            "s2_raw": float(np.dot(wb[ok], s2_raw[ok])),
        }
    return {"joint_ols": joint, "depth_bins": bins}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--buzz-mat", type=Path, required=True)
    parser.add_argument("--dive-mat", type=Path, required=True)
    parser.add_argument("--sheet1", type=Path, required=True)
    parser.add_argument("--sheet2", type=Path, required=True)
    parser.add_argument("--sheet3", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    az_clbz = analyze_azores(read_azores_scale(args.buzz_mat, args.dive_mat, "CLbz"))
    az_clbz60 = analyze_azores(read_azores_scale(args.buzz_mat, args.dive_mat, "CLbz60"))

    ds = read_norway(args.sheet1, args.sheet2, args.sheet3)
    n_all = analyze_norway(ds, np.ones(len(ds["tags"]), dtype=bool))
    n_oth = analyze_norway(ds, ~np.isin(ds["tags"], list(ECHO_4)))

    # Verdicts
    bpv = az_clbz60["nyq_slopes_within_dive"]["buzz_log_pitch_var"]
    rel = az_clbz60["nyq_slopes_within_dive"]["win_log_pitch_rate_rel"]
    if rel["beta"] < 0 and rel["ci95"][1] < 0 and (bpv["beta"] >= -0.05 or (bpv["ci95"][0] <= 0 <= bpv["ci95"][1])):
        v_scale = "SCALE_MISMATCH_CONFIRMED"
    elif bpv["beta"] <= -0.15 and bpv["ci95"][1] < 0:
        v_scale = "POPULATION_DIFF_AT_BUZZ_LEVEL"
    else:
        v_scale = "MIXED_OR_BOTH_SCALES"

    d_raw = n_all["joint_ols"]["nyquist_spike_raw"]["coefs"]["depth_km"]
    d_cv = n_all["joint_ols"]["nyquist_spike_cv6x6"]["coefs"]["depth_km"]
    if d_raw["beta"] <= -0.10 and d_raw["day_ci95"][1] < 0 and d_cv["day_ci95"][1] < 0:
        v_depth = "DEPTH_SURVIVES_JOINT_AND_CV"
    elif (d_raw["day_ci95"][0] <= 0 <= d_raw["day_ci95"][1]) or (d_cv["day_ci95"][0] <= 0 <= d_cv["day_ci95"][1]):
        v_depth = "DEPTH_ABSORBED_BY_ICI_OR_AMP"
    else:
        v_depth = "DEPTH_MIXED"

    out = {
        "verdict_scale": v_scale,
        "verdict_depth": v_depth,
        "checksums": {
            "sw17_196a_buzz.mat": BUZZ_DIGEST,
            "sw17_196a_dive.mat": DIVE_DIGEST,
            "Data_Sheet_1.ZIP": S101B_DIGEST,
            "data_sheet_2.zip": S243C_DIGESTS[0],
            "data_sheet_3.zip": S243C_DIGESTS[1],
        },
        "azores_clbz": az_clbz,
        "azores_clbz60": az_clbz60,
        "norway_all28": n_all,
        "norway_other24": n_oth,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT_SCALE: {v_scale} | VERDICT_DEPTH: {v_depth}")
    for nm, a in (("AZ CLbz", az_clbz), ("AZ CLbz60", az_clbz60)):
        print(f"=== {nm} n={a['n_windows']}/{a['n_dives']}dv ===")
        for ck, cv in a["nyq_slopes_within_dive"].items():
            print(f"  {ck:24s} b={cv['beta']:+.4f} [{cv['ci95'][0]:+.4f},{cv['ci95'][1]:+.4f}] p={cv['p_boot_2s']:.3f}")
    for nm, nw in (("S243C ALL_28", n_all), ("S243C OTHER_24", n_oth)):
        print(f"=== {nm} joint OLS ===")
        for on in ("nyquist_spike_raw", "nyquist_spike_cv6x6", "nyquist_spike_flat015", "m_amp", "s2_raw"):
            cs = nw["joint_ols"][on]["coefs"]
            parts = " ".join(f"{pn}={cs[pn]['beta']:+.4f}[{cs[pn]['day_ci95'][0]:+.3f},{cs[pn]['day_ci95'][1]:+.3f}]" for pn in PRED_NAMES)
            print(f"  {on:21s}: {parts}")


if __name__ == "__main__":
    main()
