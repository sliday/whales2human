"""Within-whale ~500 m depth step and deep amplitude-decoupling paradox in Norway S101B x S243C."""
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
PRED7_NAMES = (
    "depth_km", "log_ici", "med_ppeak_10db", "med_dur_10db",
    "log_pitch_var", "log_head_var", "log_odba",
)
DEPTH_BINS = (
    ("lt_250m", -np.inf, 0.25),
    ("250_500m", 0.25, 0.50),
    ("500_800m", 0.50, 0.80),
    ("ge_800m", 0.80, np.inf),
)
PAIRED_METRICS = (
    "nyq_raw", "nyq_cv6x6", "m_amp",
    "phi_ici_ppeak", "phi_ici_sel90", "phi_ici_dur", "phi_ppeak_dur",
    "dp_start_lms", "dp_end_lms", "ds_start_lms", "ddur_start_lms",
    "t_short_ms", "t_long_ms", "ratio_ls", "s2_raw",
)
SEED = 20261227
N_BOOT = 2_000
N_FLIP = 10_000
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


def c_nyq_batch(mat16: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return (cosine projection onto U16_Q, signed projection dot) per row."""
    q = mat16 @ Q16_QUAD.T
    proj = q @ U16_Q
    nrm = np.linalg.norm(q, axis=1)
    out = np.full(len(mat16), np.nan, dtype=float)
    ok = nrm > 1e-12
    out[ok] = proj[ok] / nrm[ok]
    return out, proj


def compute_phasor_and_phase_metrics(
    gaps_mat: np.ndarray,
    p_lead: np.ndarray,
    s_lead: np.ndarray,
    p_trail: np.ndarray,
    s_trail: np.ndarray,
) -> dict[str, np.ndarray]:
    """Compute signed Nyquist couplings, dB contrasts, and short/long ICI ms averaged across both halves."""
    n = len(gaps_mat)
    acc = {k: np.zeros(n, dtype=float) for k in (
        "phi_ici_ppeak", "phi_ici_sel90", "phi_ici_dur", "phi_ppeak_dur",
        "dp_start_lms", "dp_end_lms", "ds_start_lms", "ddur_start_lms",
        "t_short_ms", "t_long_ms", "ratio_ls",
    )}
    cnt_phi = {k: np.zeros(n, dtype=np.int32) for k in ("phi_ici_ppeak", "phi_ici_sel90", "phi_ici_dur", "phi_ppeak_dur")}

    slices = ((slice(0, 16),), (slice(17, 33),))
    for (sl,) in slices:
        lg = np.log(gaps_mat[:, sl])
        ps = p_lead[:, sl]
        ss = s_lead[:, sl]
        pe = p_trail[:, sl]
        ds = ss - ps

        cg, pg = c_nyq_batch(lg)
        cp, _ = c_nyq_batch(ps)
        cs, _ = c_nyq_batch(ss)
        cd, _ = c_nyq_batch(ds)

        for key, a, b in (
            ("phi_ici_ppeak", cg, cp),
            ("phi_ici_sel90", cg, cs),
            ("phi_ici_dur", cg, cd),
            ("phi_ppeak_dur", cp, cd),
        ):
            prod = a * b
            ok = np.isfinite(prod)
            acc[key][ok] += prod[ok]
            cnt_phi[key][ok] += 1

        sgn = np.where(pg >= 0.0, 1.0, -1.0)
        acc["dp_start_lms"] += sgn * (ps[:, ::2].mean(axis=1) - ps[:, 1::2].mean(axis=1))
        acc["dp_end_lms"] += sgn * (pe[:, ::2].mean(axis=1) - pe[:, 1::2].mean(axis=1))
        acc["ds_start_lms"] += sgn * (ss[:, ::2].mean(axis=1) - ss[:, 1::2].mean(axis=1))
        acc["ddur_start_lms"] += sgn * (ds[:, ::2].mean(axis=1) - ds[:, 1::2].mean(axis=1))

        med_even = 1000.0 * np.median(gaps_mat[:, sl][:, ::2], axis=1)
        med_odd = 1000.0 * np.median(gaps_mat[:, sl][:, 1::2], axis=1)
        tl = np.where(sgn > 0.0, med_even, med_odd)
        ts = np.where(sgn > 0.0, med_odd, med_even)
        acc["t_long_ms"] += tl
        acc["t_short_ms"] += ts
        acc["ratio_ls"] += tl / np.maximum(ts, 1e-6)

    for key in cnt_phi:
        out = np.full(n, np.nan, dtype=float)
        ok = cnt_phi[key] > 0
        out[ok] = acc[key][ok] / cnt_phi[key][ok]
        acc[key] = out
    for key in ("dp_start_lms", "dp_end_lms", "ds_start_lms", "ddur_start_lms", "t_short_ms", "t_long_ms", "ratio_ls"):
        acc[key] *= 0.5
    return acc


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


def parse_opt_float(val: str) -> float:
    if val in ("NA", "NaN", ""):
        return float("nan")
    return float(val)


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
                btab[r["ind"]].append((
                    t0, t0 + float(r["duration"]),
                    float(r["pitch_var"]), float(r["odba_rms"]), float(r["depth_mean"]),
                    parse_opt_float(r["head_var"]), r["buzztype"],
                ))
    st_arrs = {}
    for tg, rows in btab.items():
        rows.sort(key=lambda x: x[0])
        st_arrs[tg] = np.array([x[0] for x in rows], dtype=float)

    for p, exp in zip((sheet2, sheet3), S243C_DIGESTS, strict=True):
        if sha256_file(p) != exp:
            raise ValueError(f"Checksum mismatch: {p.name}")

    gaps_l, pl_l, sl_l, pt_l, st_l = [], [], [], [], []
    tags_l, days_l, eras_l, rstarts_l, mamp_l = [], [], [], [], []
    btype_l, x7_l, ici_ms_l = [], [], []
    n_clipped_win = 0
    for era, zp in (("DS2_0809", sheet2), ("DS3_1617", sheet3)):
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
                        if not fast(lg):
                            continue
                        if not good[idx:idx + 34].all():
                            if np.any(cl[idx:idx + 34] != 0):
                                n_clipped_win += 1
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
                        med_pk10 = (float(np.median(pw)) - 160.0) / 10.0
                        med_dur10 = float(np.median(ew - pw)) / 10.0
                        hv = rows_t[j][5]
                        lhv = float(np.log(hv + 1e-4)) if np.isfinite(hv) else float("nan")
                        gaps_l.append(lg.astype(float))
                        pl_l.append(pw[:-1])
                        sl_l.append(ew[:-1])
                        pt_l.append(pw[1:])
                        st_l.append(ew[1:])
                        tags_l.append(tg)
                        days_l.append(tg[:8])
                        eras_l.append(era)
                        rstarts_l.append(int(start))
                        mamp_l.append(max(parity_level(pw), parity_level(ew)))
                        btype_l.append(rows_t[j][6])
                        x7_l.append((
                            rows_t[j][4] / 1000.0,
                            np.log(med_ici),
                            med_pk10,
                            med_dur10,
                            np.log(rows_t[j][2] + 1e-4),
                            lhv,
                            np.log(rows_t[j][3]),
                        ))
                        ici_ms_l.append(1000.0 * med_ici)
    return {
        "n_clipped_windows_skipped": int(n_clipped_win),
        "gaps": np.asarray(gaps_l, dtype=float),
        "p_lead": np.asarray(pl_l, dtype=float),
        "s_lead": np.asarray(sl_l, dtype=float),
        "p_trail": np.asarray(pt_l, dtype=float),
        "s_trail": np.asarray(st_l, dtype=float),
        "tags": np.asarray(tags_l),
        "days": np.asarray(days_l),
        "eras": np.asarray(eras_l),
        "run_starts": np.asarray(rstarts_l, dtype=np.int64),
        "m_amp": np.asarray(mamp_l, dtype=float),
        "buzztype": np.asarray(btype_l),
        "X7": np.asarray(x7_l, dtype=float),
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


def within_dep_paired(
    vals: np.ndarray,
    tags: np.ndarray,
    rstarts: np.ndarray,
    depth_km: np.ndarray,
    mask: np.ndarray,
    deep_thresh: float,
    deep_inclusive: bool,
    seed: int = SEED,
) -> dict:
    """Compute equal-run-weighted deep - shallow within each deployment with >= 10 windows per stratum."""
    idx_all = np.flatnonzero(mask & np.isfinite(vals) & np.isfinite(depth_km))
    by_tag = defaultdict(lambda: ([], []))
    for i in idx_all:
        d = float(depth_km[i])
        if d < 0.45:
            by_tag[str(tags[i])][0].append(i)
        elif (d >= deep_thresh) if deep_inclusive else (d > deep_thresh):
            by_tag[str(tags[i])][1].append(i)

    def run_eq_mean(idxs):
        rm = defaultdict(list)
        for i in idxs:
            rm[int(rstarts[i])].append(vals[i])
        return float(np.mean([np.mean(v) for v in rm.values()]))

    diffs, sh_means, dp_means, qtags = [], [], [], []
    for tg in sorted(by_tag):
        s_i, d_i = by_tag[tg]
        if len(s_i) >= 10 and len(d_i) >= 10:
            ms, md = run_eq_mean(s_i), run_eq_mean(d_i)
            sh_means.append(ms)
            dp_means.append(md)
            diffs.append(md - ms)
            qtags.append(tg)
    nd = len(diffs)
    if nd == 0:
        return {"n_deps": 0}
    da = np.asarray(diffs, dtype=float)
    obs = float(da.mean())
    rng = np.random.default_rng(seed)
    flips = rng.choice([-1.0, 1.0], size=(N_FLIP, nd))
    p_flip = float(np.mean(np.abs(flips @ da / nd) >= abs(obs) - 1e-15))
    ch = rng.integers(nd, size=(N_BOOT, nd))
    bs = da[ch].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {
        "n_deps": int(nd),
        "shallow_mean": float(np.mean(sh_means)),
        "deep_mean": float(np.mean(dp_means)),
        "mean_diff": obs,
        "median_diff": float(np.median(da)),
        "n_neg": int(np.sum(da < 0)),
        "n_pos": int(np.sum(da > 0)),
        "p_flip_2s": p_flip,
        "dep_ci95": [float(lo), float(hi)],
        "qualifying_tags": qtags,
    }


def within_day_1d_slope(y: np.ndarray, x: np.ndarray, days: np.ndarray, w_base: np.ndarray, seed: int = SEED) -> dict:
    ok = np.isfinite(y) & np.isfinite(x) & (w_base > 0)
    idx = np.flatnonzero(ok)
    if len(idx) == 0:
        return {"n_windows": 0, "n_days": 0}
    w = w_base[idx] / w_base[idx].sum()
    yy, xx, dd = y[idx], x[idx], days[idx]
    u_days = sorted(set(dd.tolist()))
    sxx, sxy = [], []
    for d in u_days:
        m = dd == d
        wm = w[m]
        wd = wm / wm.sum()
        xc = xx[m] - float(np.dot(wd, xx[m]))
        yc = yy[m] - float(np.dot(wd, yy[m]))
        sxx.append(float(np.dot(wm, xc * xc)))
        sxy.append(float(np.dot(wm, xc * yc)))
    sxx = np.asarray(sxx, dtype=float)
    sxy = np.asarray(sxy, dtype=float)
    beta = float(sxy.sum() / sxx.sum())
    ch = np.random.default_rng(seed).integers(len(u_days), size=(N_BOOT, len(u_days)))
    bs = sxy[ch].sum(axis=1) / np.maximum(sxx[ch].sum(axis=1), 1e-20)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {
        "n_windows": int(len(idx)),
        "n_days": int(len(u_days)),
        "beta": beta,
        "day_ci95": [float(lo), float(hi)],
    }


def joint_within_day_ols(
    y: np.ndarray, X: np.ndarray, days: np.ndarray, w_base: np.ndarray, pred_names: tuple[str, ...], seed: int = SEED
) -> dict:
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
    for j, name in enumerate(pred_names):
        coefs[name] = {
            "beta": float(beta[j]),
            "day_ci95": [float(lo[j]), float(hi[j])],
            "p_boot_2s": min(1.0, float(2.0 * min(np.mean(boots[:, j] >= 0), np.mean(boots[:, j] <= 0)))),
            "loyo_range": [float(loyo[:, j].min()), float(loyo[:, j].max())],
        }
    return {"n_windows": int(len(idx)), "n_days": int(len(u_days)), "n_years": int(len(years)), "coefs": coefs}


def summarize_group(metrics: dict[str, np.ndarray], days, tags, rstarts, mask: np.ndarray) -> dict:
    w = make_weights_s243c(days, tags, rstarts, mask)
    ok = w > 0
    if not np.any(ok):
        return {"n_windows": int(np.count_nonzero(mask)), "n_days": 0}
    res = {"n_windows": int(np.count_nonzero(ok)), "n_days": int(len(set(days[ok].tolist())))}
    for k in PAIRED_METRICS:
        v = metrics[k]
        mk = ok & np.isfinite(v)
        if np.any(mk):
            res[k] = float(np.dot(w[mk] / w[mk].sum(), v[mk]))
        else:
            res[k] = None
    return res


def analyze(ds: dict) -> dict:
    gaps = ds["gaps"]
    tags, days, eras, rstarts, mamp, X7, btype = (
        ds["tags"], ds["days"], ds["eras"], ds["run_starts"], ds["m_amp"], ds["X7"], ds["buzztype"],
    )
    nyq_raw, s2_raw = quad_nyquist_and_s2(gaps)
    rkeys = [(str(tags[i]), int(rstarts[i])) for i in range(len(tags))]
    adj = fit_predict_6x6_cv(gaps, ds["p_lead"], ds["s_lead"], ds["p_trail"], ds["s_trail"], rkeys)
    nyq_cv, _ = quad_nyquist_and_s2(adj)
    ph = compute_phasor_and_phase_metrics(gaps, ds["p_lead"], ds["s_lead"], ds["p_trail"], ds["s_trail"])
    metrics = {
        "nyq_raw": nyq_raw,
        "nyq_cv6x6": nyq_cv,
        "m_amp": mamp,
        "s2_raw": s2_raw,
        **ph,
    }
    dkm = X7[:, 0]
    m_all = np.ones(len(tags), dtype=bool)
    m_oth = ~np.isin(tags, list(ECHO_4))
    m_ds2 = eras == "DS2_0809"
    m_ds3 = eras == "DS3_1617"

    # Depth bins (ALL_28 & OTHER_24)
    depth_bins_all = {
        bn: summarize_group(metrics, days, tags, rstarts, (dkm >= lo) & (dkm < hi))
        for bn, lo, hi in DEPTH_BINS
    }
    depth_bins_oth = {
        bn: summarize_group(metrics, days, tags, rstarts, m_oth & (dkm >= lo) & (dkm < hi))
        for bn, lo, hi in DEPTH_BINS
    }
    buzztype_all = {
        bt: summarize_group(metrics, days, tags, rstarts, btype == bt)
        for bt in sorted(set(btype.tolist())) if bt != "NA"
    }

    # Within-deployment paired tests
    pair_a_all = {
        k: within_dep_paired(metrics[k], tags, rstarts, dkm, m_all, 0.55, False)
        for k in PAIRED_METRICS
    }
    pair_b_all = {
        k: within_dep_paired(metrics[k], tags, rstarts, dkm, m_all, 0.80, True)
        for k in PAIRED_METRICS
    }
    pair_a_sub = {}
    for sname, sm in (("OTHER_24", m_oth), ("DS2_0809", m_ds2), ("DS3_1617", m_ds3)):
        pair_a_sub[sname] = {
            k: within_dep_paired(metrics[k], tags, rstarts, dkm, sm, 0.55, False)
            for k in ("nyq_raw", "nyq_cv6x6", "m_amp", "phi_ici_ppeak", "phi_ici_sel90", "phi_ici_dur", "dp_start_lms", "dp_end_lms")
        }

    # Short-vs-long scaling on high-Nyquist windows (nyq_raw > 1.0)
    log_ts = np.log(metrics["t_short_ms"])
    log_tl = np.log(metrics["t_long_ms"])
    scaling = {}
    for sname, sm in (
        ("ALL_28_hi_nyq", nyq_raw > 1.0),
        ("LT_500m_hi_nyq", (nyq_raw > 1.0) & (dkm < 0.50)),
        ("GE_500m_hi_nyq", (nyq_raw > 1.0) & (dkm >= 0.50)),
        ("OTHER_24_hi_nyq", m_oth & (nyq_raw > 1.0)),
    ):
        ws = make_weights_s243c(days, tags, rstarts, sm)
        scaling[sname] = within_day_1d_slope(log_ts, log_tl, days, ws)

    # Fixed med_ici bins for t_short / t_long check (high-Nyquist windows)
    ici_bins = {}
    for bn, lo, hi in (("lt_18ms", -np.inf, 18.0), ("18_24ms", 18.0, 24.0), ("24_32ms", 24.0, 32.0), ("ge_32ms", 32.0, np.inf)):
        bm = (nyq_raw > 1.0) & (ds["ici_ms"] >= lo) & (ds["ici_ms"] < hi)
        ici_bins[bn] = summarize_group(metrics, days, tags, rstarts, bm)

    # Joint 7-predictor within-day OLS
    w_all = make_weights_s243c(days, tags, rstarts, m_all)
    w_oth = make_weights_s243c(days, tags, rstarts, m_oth)
    ols7_all = {
        k: joint_within_day_ols(metrics[k], X7, days, w_all, PRED7_NAMES)
        for k in ("nyq_raw", "nyq_cv6x6", "m_amp", "phi_ici_ppeak", "phi_ici_sel90", "phi_ici_dur", "s2_raw")
    }
    ols7_oth = {
        k: joint_within_day_ols(metrics[k], X7, days, w_oth, PRED7_NAMES)
        for k in ("nyq_raw", "nyq_cv6x6", "m_amp", "phi_ici_ppeak", "phi_ici_sel90", "phi_ici_dur", "s2_raw")
    }

    # Frozen verdicts
    pa_nyq = pair_a_all["nyq_raw"]
    if (
        pa_nyq["mean_diff"] <= -0.10
        and pa_nyq["dep_ci95"][1] < 0
        and pa_nyq["p_flip_2s"] < 0.01
        and pair_a_sub["OTHER_24"]["nyq_raw"]["mean_diff"] < 0
        and pair_a_sub["DS2_0809"]["nyq_raw"]["mean_diff"] < 0
        and pair_a_sub["DS3_1617"]["nyq_raw"]["mean_diff"] < 0
    ):
        v_step = "WITHIN_WHALE_STEP_CONFIRMED"
    elif (
        (pa_nyq["dep_ci95"][0] <= 0 <= pa_nyq["dep_ci95"][1])
        or pair_a_sub["DS2_0809"]["nyq_raw"]["mean_diff"] > 0
        or pair_a_sub["DS3_1617"]["nyq_raw"]["mean_diff"] > 0
    ):
        v_step = "COMPOSITION_OR_ERA_DRIVEN"
    else:
        v_step = "MIXED_WITHIN_WHALE_STEP"

    pp = pair_a_all["phi_ici_ppeak"]
    ps = pair_a_all["phi_ici_sel90"]
    pp_decouple = pp["dep_ci95"][1] < 0 and pp["p_flip_2s"] < 0.01
    ps_decouple = ps["dep_ci95"][1] < 0 and ps["p_flip_2s"] < 0.01
    if pp_decouple or ps_decouple:
        v_paradox = "PHASE_FLIP_OR_DECOUPLING"
    elif (pp["dep_ci95"][0] <= 0 <= pp["dep_ci95"][1]) and (ps["dep_ci95"][0] <= 0 <= ps["dep_ci95"][1]):
        v_paradox = "AMPLITUDE_COVARIANCE_FLAT"
    else:
        v_paradox = "PHASE_STRENGTHENS_OR_MIXED"

    sc_all = scaling["ALL_28_hi_nyq"]
    if sc_all["day_ci95"][0] > 0.50:
        v_scaling = "PROPORTIONAL_SCALING"
    elif sc_all["day_ci95"][1] < 0.30:
        v_scaling = "FIXED_DELAY_GAP"
    else:
        v_scaling = "INTERMEDIATE_SCALING"

    return {
        "verdict_step": v_step,
        "verdict_paradox": v_paradox,
        "verdict_scaling": v_scaling,
        "n_windows": int(len(tags)),
        "n_tags": int(len(set(tags.tolist()))),
        "n_days": int(len(set(days.tolist()))),
        "n_clipped_windows_skipped": ds["n_clipped_windows_skipped"],
        "n_head_var_finite": int(np.sum(np.isfinite(X7[:, 5]))),
        "checksums": {
            "Data_Sheet_1.ZIP": S101B_DIGEST,
            "data_sheet_2.zip": S243C_DIGESTS[0],
            "data_sheet_3.zip": S243C_DIGESTS[1],
        },
        "depth_bins_all28": depth_bins_all,
        "depth_bins_other24": depth_bins_oth,
        "buzztype_all28": buzztype_all,
        "pair_a_500m_all28": pair_a_all,
        "pair_b_800m_all28": pair_b_all,
        "pair_a_500m_subgroups": pair_a_sub,
        "scaling_hi_nyq": scaling,
        "ici_bins_hi_nyq": ici_bins,
        "ols7_all28": ols7_all,
        "ols7_other24": ols7_oth,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet1", type=Path, required=True)
    parser.add_argument("--sheet2", type=Path, required=True)
    parser.add_argument("--sheet3", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    res = analyze(read_norway(args.sheet1, args.sheet2, args.sheet3))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")

    print(
        f"VERDICT_STEP: {res['verdict_step']} | "
        f"VERDICT_PARADOX: {res['verdict_paradox']} | "
        f"VERDICT_SCALING: {res['verdict_scaling']}"
    )
    print(f"n_windows={res['n_windows']} n_tags={res['n_tags']} n_days={res['n_days']} clipped_skipped={res['n_clipped_windows_skipped']} head_var_fin={res['n_head_var_finite']}")
    print("=== Depth bins ALL_28 ===")
    for bn, bv in res["depth_bins_all28"].items():
        print(
            f"  {bn:9s} w={bv['n_windows']:5d} d={bv['n_days']:2d} "
            f"nyq={bv['nyq_raw']:+.4f} cv={bv['nyq_cv6x6']:+.4f} m_amp={bv['m_amp']:.4f} "
            f"phi_p={bv['phi_ici_ppeak']:+.4f} phi_s={bv['phi_ici_sel90']:+.4f} phi_d={bv['phi_ici_dur']:+.4f} "
            f"dp_s={bv['dp_start_lms']:+.4f} dp_e={bv['dp_end_lms']:+.4f} ts={bv['t_short_ms']:.2f} tl={bv['t_long_ms']:.2f}"
        )
    print("=== Pair A (within-dep <450m vs >550m) ALL_28 ===")
    for k in ("nyq_raw", "nyq_cv6x6", "m_amp", "phi_ici_ppeak", "phi_ici_sel90", "phi_ici_dur", "phi_ppeak_dur", "dp_start_lms", "dp_end_lms", "ddur_start_lms", "t_short_ms", "t_long_ms", "ratio_ls", "s2_raw"):
        v = res["pair_a_500m_all28"][k]
        print(f"  {k:15s} nd={v['n_deps']:2d} {v['shallow_mean']:+.4f}->{v['deep_mean']:+.4f} d={v['mean_diff']:+.4f} [{v['dep_ci95'][0]:+.4f},{v['dep_ci95'][1]:+.4f}] neg={v['n_neg']}/{v['n_deps']} p={v['p_flip_2s']:.4f}")
    print("=== Pair A subgroups (nyq_raw / cv6x6 / phi_p / phi_s) ===")
    for sn, sd in res["pair_a_500m_subgroups"].items():
        parts = " | ".join(f"{k}={sd[k]['mean_diff']:+.4f}(p={sd[k]['p_flip_2s']:.3f},nd={sd[k]['n_deps']})" for k in ("nyq_raw", "nyq_cv6x6", "phi_ici_ppeak", "phi_ici_sel90"))
        print(f"  {sn:9s}: {parts}")
    print("=== Pair B (within-dep <450m vs >=800m) ALL_28 ===")
    for k in ("nyq_raw", "nyq_cv6x6", "m_amp", "phi_ici_ppeak", "phi_ici_sel90", "phi_ici_dur", "dp_start_lms", "dp_end_lms"):
        v = res["pair_b_800m_all28"][k]
        print(f"  {k:15s} nd={v['n_deps']:2d} {v['shallow_mean']:+.4f}->{v['deep_mean']:+.4f} d={v['mean_diff']:+.4f} [{v['dep_ci95'][0]:+.4f},{v['dep_ci95'][1]:+.4f}] neg={v['n_neg']}/{v['n_deps']} p={v['p_flip_2s']:.4f}")
    print("=== Scaling (d log t_short / d log t_long, nyq_raw > 1.0) ===")
    for sn, sv in res["scaling_hi_nyq"].items():
        print(f"  {sn:16s} w={sv['n_windows']:5d} d={sv['n_days']:2d} beta={sv['beta']:+.4f} [{sv['day_ci95'][0]:+.4f},{sv['day_ci95'][1]:+.4f}]")
    print("=== OLS7 ALL_28 ===")
    for on in ("nyq_raw", "nyq_cv6x6", "m_amp", "phi_ici_ppeak", "phi_ici_sel90", "phi_ici_dur", "s2_raw"):
        cs = res["ols7_all28"][on]["coefs"]
        print(f"  {on:14s}: " + " ".join(f"{pn}={cs[pn]['beta']:+.4f}[{cs[pn]['day_ci95'][0]:+.3f},{cs[pn]['day_ci95'][1]:+.3f}]" for pn in PRED7_NAMES))


if __name__ == "__main__":
    main()
