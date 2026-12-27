"""Mechanistic tests of Azores sw17_196a Nyquist (f = 0.5) buzz spike and S_2 slow wave,
with cross-ocean med_ICI and within-buzz phase (u) comparison against Norway S243C OTHER_24.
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

BUZZ_DIGEST = "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2"
DIVE_DIGEST = "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"
S243C_DIGESTS = (
    "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
)
S243C_FIELDS = ("sfromtot", "ppeak", "sel90", "clipped")
ECHO_4 = frozenset(("sw09_142a", "sw09_153a", "sw09_160a", "sw16_136a"))
NULL_SPIKE = 0.13327044104767474  # exact G4 unchanged baseline from Iteration 56
SEED = 20261224
N_BOOT = 2_000

X16 = np.linspace(-1.0, 1.0, 16)
D_QUAD = np.column_stack((np.ones(16), X16, X16 * X16))
Q16_QUAD = np.eye(16) - D_QUAD @ np.linalg.pinv(D_QUAD)
CONTRAST = np.array([1.0, -4.0, 6.0, -4.0, 1.0]) / 16.0


def sha256_file(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fast(gaps: np.ndarray) -> bool:
    return bool(np.all((gaps >= 0.012) & (gaps <= 0.100)))


def quad_metrics_batch(gaps_mat: np.ndarray) -> np.ndarray:
    """Return (N, 3): [nyquist_spike (S8-S7), s2 (S2), quad_lag_contrast]."""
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
    nyq = sp[:, 7] - sp[:, 6]
    s2 = sp[:, 1]

    v1 = np.mean(q1 * q1, axis=1)
    v2 = np.mean(q2 * q2, axis=1)
    ok1 = v1 > 1e-20
    ok2 = v2 > 1e-20
    n = len(gaps_mat)
    lags = np.zeros((n, 5), dtype=float)
    for j, lag in enumerate(range(2, 7)):
        a1 = np.zeros(n, dtype=float)
        a2 = np.zeros(n, dtype=float)
        a1[ok1] = np.mean(q1[ok1, :-lag] * q1[ok1, lag:], axis=1) / v1[ok1]
        a2[ok2] = np.mean(q2[ok2, :-lag] * q2[ok2, lag:], axis=1) / v2[ok2]
        lags[:, j] = 0.5 * (a1 + a2)
    ql = lags @ CONTRAST
    return np.column_stack((nyq, s2, ql))


def has_extra_click(win_times: np.ndarray, ref_sorted: np.ndarray, tol: float = 0.002) -> int:
    if len(ref_sorted) == 0:
        return 1
    idx = np.searchsorted(ref_sorted, win_times)
    d_left = np.where(idx > 0, np.abs(win_times - ref_sorted[np.maximum(idx - 1, 0)]), np.inf)
    d_right = np.where(idx < len(ref_sorted), np.abs(ref_sorted[np.minimum(idx, len(ref_sorted) - 1)] - win_times), np.inf)
    min_d = np.minimum(d_left, d_right)
    return int(np.any(min_d > tol))


def extract_kinematics(t_w0: float, t_w1: float, dive_start: float, fs: float, depth: np.ndarray, pitch: np.ndarray) -> tuple[float, float]:
    i0 = max(0, int(np.floor((t_w0 - dive_start) * fs)))
    i1 = min(len(depth), int(np.ceil((t_w1 - dive_start) * fs)) + 1)
    if i1 - i0 < 3:
        return float("nan"), float("nan")
    dp = depth[i0:i1]
    pt = pitch[i0:i1]
    if not (np.all(np.isfinite(dp)) and np.all(np.isfinite(pt))):
        return float("nan"), float("nan")
    pitch_rate = float(np.mean(np.abs(np.diff(pt))) * fs)
    abs_vspeed = float(np.mean(np.abs(np.diff(dp))) * fs)
    return float(np.log(pitch_rate + 1e-4)), abs_vspeed


def read_azores_with_covariates(buzz_mat: Path, dive_mat: Path, field: str):
    if sha256_file(buzz_mat) != BUZZ_DIGEST:
        raise ValueError(f"Checksum mismatch: {buzz_mat.name}")
    if sha256_file(dive_mat) != DIVE_DIGEST:
        raise ValueError(f"Checksum mismatch: {dive_mat.name}")
    buzzes = loadmat(str(buzz_mat), squeeze_me=True, struct_as_record=False)["buzz"]
    dives = loadmat(str(dive_mat), squeeze_me=True, struct_as_record=False)["diving"]

    gaps_l, dive_l, run_l, extra_l, bdist_l, ici_l, prate_l, vspeed_l, u_l = (
        [], [], [], [], [], [], [], [], []
    )
    rid = 0
    for b in buzzes:
        times = np.atleast_1d(np.asarray(getattr(b, field), dtype=float)).ravel()
        ref = np.sort(np.atleast_1d(np.asarray(getattr(b, "CLbz"), dtype=float)).ravel())
        dv = int(getattr(b, "dive_no"))
        bd = float(getattr(b, "bottom_dist"))
        d = dives[dv - 1]
        d_start = float(d.dive_start)
        fs = float(d.depth_fs)
        depth = np.asarray(d.depth_data, dtype=float)
        pitch = np.asarray(d.pitch_data, dtype=float)
        if len(times) < 73:
            continue
        gaps = np.diff(times)
        cuts = np.r_[0, np.flatnonzero((gaps <= 0) | (gaps > 0.200)) + 1, len(times)]
        for start, stop in zip(cuts[:-1], cuts[1:]):
            if stop - start < 73 or times[stop - 1] - times[start] < 3.0:
                continue
            r_t0 = float(times[start])
            r_span = float(times[stop - 1] - r_t0)
            first, end = np.searchsorted(times[start:stop], [r_t0 + 0.500, times[stop - 1] - 0.500]) + start
            added = False
            for idx in range(int(first), int(end) - 33, 34):
                lg = gaps[idx:idx + 33]
                if not fast(lg):
                    continue
                wt = times[idx:idx + 34]
                lpr, vs = extract_kinematics(float(wt[0]), float(wt[-1]), d_start, fs, depth, pitch)
                u = float((0.5 * (wt[0] + wt[-1]) - r_t0) / r_span)
                gaps_l.append(lg)
                dive_l.append(dv)
                run_l.append(rid)
                extra_l.append(has_extra_click(wt, ref) if field == "CLbz60" else 0)
                bdist_l.append(np.log(bd) if (np.isfinite(bd) and bd > 0) else float("nan"))
                ici_l.append(float(np.log(np.median(lg))))
                prate_l.append(lpr)
                vspeed_l.append(vs)
                u_l.append(u)
                added = True
            if added:
                rid += 1
    return {
        "gaps": np.asarray(gaps_l, dtype=float),
        "cluster": np.asarray(dive_l, dtype=np.int64),
        "run": np.asarray(run_l, dtype=np.int64),
        "has_extra": np.asarray(extra_l, dtype=np.int64),
        "log_bdist": np.asarray(bdist_l, dtype=float),
        "log_ici": np.asarray(ici_l, dtype=float),
        "log_pitch_rate": np.asarray(prate_l, dtype=float),
        "abs_vspeed": np.asarray(vspeed_l, dtype=float),
        "u_phase": np.asarray(u_l, dtype=float),
    }


def read_s243c_other24(sheet2: Path, sheet3: Path):
    for p, expected in zip((sheet2, sheet3), S243C_DIGESTS, strict=True):
        if sha256_file(p) != expected:
            raise ValueError(f"Checksum mismatch: {p.name}")
    gaps_l, day_l, tag_l, run_l, ici_l, u_l = [], [], [], [], [], []
    rid = 0
    for path in (sheet2, sheet3):
        with ZipFile(path) as zf:
            for name in sorted(zf.namelist()):
                tag = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)[1]
                if tag in ECHO_4:
                    continue
                day = tag[:8]
                mat = loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=S243C_FIELDS)
                times, peak, energy, clipped = (np.asarray(mat[f]) for f in S243C_FIELDS)
                gaps = np.diff(times)
                cuts = np.r_[0, np.flatnonzero((gaps <= 0) | (gaps > 0.200)) + 1, len(times)]
                good = (clipped == 0) & np.isfinite(peak) & np.isfinite(energy)
                for start, stop in zip(cuts[:-1], cuts[1:]):
                    if stop - start < 73 or times[stop - 1] - times[start] < 3.0:
                        continue
                    r_t0 = float(times[start])
                    r_span = float(times[stop - 1] - r_t0)
                    first, end = np.searchsorted(times[start:stop], [r_t0 + 0.500, times[stop - 1] - 0.500]) + start
                    added = False
                    for idx in range(int(first), int(end) - 33, 34):
                        lg = gaps[idx:idx + 33]
                        if not good[idx:idx + 34].all() or not fast(lg):
                            continue
                        u = float((0.5 * (times[idx] + times[idx + 33]) - r_t0) / r_span)
                        gaps_l.append(lg.astype(float))
                        day_l.append(day)
                        tag_l.append(tag)
                        run_l.append(rid)
                        ici_l.append(float(np.log(np.median(lg))))
                        u_l.append(u)
                        added = True
                    if added:
                        rid += 1
    return {
        "gaps": np.asarray(gaps_l, dtype=float),
        "day": np.asarray(day_l),
        "tag": np.asarray(tag_l),
        "run": np.asarray(run_l, dtype=np.int64),
        "log_ici": np.asarray(ici_l, dtype=float),
        "u_phase": np.asarray(u_l, dtype=float),
    }


def make_weights_az(clusters: np.ndarray, runs: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Equal runs within dive, equal dives (sums to 1 over valid rows)."""
    idx = np.flatnonzero(mask)
    by_cl = defaultdict(lambda: defaultdict(list))
    for i in idx:
        by_cl[int(clusters[i])][int(runs[i])].append(i)
    w = np.zeros(len(clusters), dtype=float)
    n_cl = len(by_cl)
    if n_cl == 0:
        return w
    for cl, rmap in by_cl.items():
        n_r = len(rmap)
        for rid, idxs in rmap.items():
            ww = 1.0 / (n_cl * n_r * len(idxs))
            for i in idxs:
                w[i] = ww
    return w


def make_weights_s243c(days: np.ndarray, tags: np.ndarray, runs: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Exact T-2513 hierarchy: windows -> runs -> tags -> equal days."""
    idx = np.flatnonzero(mask)
    by_day = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for i in idx:
        by_day[str(days[i])][str(tags[i])][int(runs[i])].append(i)
    w = np.zeros(len(days), dtype=float)
    valid_days = [d for d in by_day if sum(len(t) for t in by_day[d].values()) >= 10 and sum(len(ii) for t in by_day[d].values() for ii in t.values()) >= 20]
    n_d = len(valid_days)
    for d in valid_days:
        tmap = by_day[d]
        n_t = len(tmap)
        for t, rmap in tmap.items():
            n_r = len(rmap)
            for rid, idxs in rmap.items():
                ww = 1.0 / (n_d * n_t * n_r * len(idxs))
                for i in idxs:
                    w[i] = ww
    return w


def cluster_slope(y: np.ndarray, x: np.ndarray, clusters: np.ndarray, w_base: np.ndarray, within: bool, seed: int = SEED) -> dict:
    """Weighted OLS slope with cluster bootstrap CI (within-cluster centered or global centered)."""
    ok = np.isfinite(y) & np.isfinite(x) & (w_base > 0)
    idx = np.flatnonzero(ok)
    w = w_base[idx]
    w = w / w.sum()
    yy = y[idx]
    xx = x[idx]
    cl = clusters[idx]
    u_cl = sorted(set(cl.tolist()))
    xc = np.empty_like(xx)
    yc = np.empty_like(yy)
    if within:
        for c in u_cl:
            m = cl == c
            wc = w[m] / w[m].sum()
            xc[m] = xx[m] - float(np.dot(wc, xx[m]))
            yc[m] = yy[m] - float(np.dot(wc, yy[m]))
    else:
        xm = float(np.dot(w, xx))
        ym = float(np.dot(w, yy))
        xc = xx - xm
        yc = yy - ym
    sxx = float(np.dot(w, xc * xc))
    sxy = float(np.dot(w, xc * yc))
    beta = sxy / sxx if sxx > 1e-20 else float("nan")

    # Cluster sufficient stats for bootstrap
    if within:
        c_sxx = np.array([float(np.dot(w[cl == c], xc[cl == c] ** 2)) for c in u_cl])
        c_sxy = np.array([float(np.dot(w[cl == c], xc[cl == c] * yc[cl == c])) for c in u_cl])
        choices = np.random.default_rng(seed).integers(len(u_cl), size=(N_BOOT, len(u_cl)))
        bs = c_sxy[choices].sum(axis=1) / np.maximum(c_sxx[choices].sum(axis=1), 1e-20)
        lodo = (c_sxy.sum() - c_sxy) / np.maximum(c_sxx.sum() - c_sxx, 1e-20)
    else:
        c_w = np.array([float(w[cl == c].sum()) for c in u_cl])
        c_x = np.array([float(np.dot(w[cl == c], xx[cl == c])) for c in u_cl])
        c_y = np.array([float(np.dot(w[cl == c], yy[cl == c])) for c in u_cl])
        c_xx = np.array([float(np.dot(w[cl == c], xx[cl == c] ** 2)) for c in u_cl])
        c_xy = np.array([float(np.dot(w[cl == c], xx[cl == c] * yy[cl == c])) for c in u_cl])
        choices = np.random.default_rng(seed).integers(len(u_cl), size=(N_BOOT, len(u_cl)))
        bw = c_w[choices].sum(axis=1)
        bx = c_x[choices].sum(axis=1) / bw
        by = c_y[choices].sum(axis=1) / bw
        bsxx = c_xx[choices].sum(axis=1) - bw * bx * bx
        bsxy = c_xy[choices].sum(axis=1) - bw * bx * by
        bs = bsxy / np.maximum(bsxx, 1e-20)
        lw = c_w.sum() - c_w
        lx = (c_x.sum() - c_x) / lw
        ly = (c_y.sum() - c_y) / lw
        lodo = ((c_xy.sum() - c_xy) - lw * lx * ly) / np.maximum((c_xx.sum() - c_xx) - lw * lx * lx, 1e-20)

    lo, hi = np.percentile(bs, [2.5, 97.5])
    p_2s = float(2.0 * min(np.mean(bs >= 0), np.mean(bs <= 0)))
    return {
        "n_windows": int(len(idx)),
        "n_clusters": int(len(u_cl)),
        "beta": float(beta),
        "ci95": [float(lo), float(hi)],
        "p_boot_2s": min(1.0, p_2s),
        "lodo_range": [float(lodo.min()), float(lodo.max())],
    }


def group_mean_and_diff(y: np.ndarray, clusters: np.ndarray, runs: np.ndarray, mask_a: np.ndarray, mask_b: np.ndarray, seed: int = SEED) -> dict:
    """Dive-weighted mean of A, B, and dive-bootstrapped difference (A - B)."""
    def per_cluster(mask):
        idx = np.flatnonzero(mask & np.isfinite(y))
        by_cl = defaultdict(lambda: defaultdict(list))
        for i in idx:
            by_cl[int(clusters[i])][int(runs[i])].append(float(y[i]))
        return {c: float(np.mean([np.mean(v) for v in rmap.values()])) for c, rmap in by_cl.items()}, int(len(idx))

    ca, na = per_cluster(mask_a)
    cb, nb = per_cluster(mask_b)
    all_cl = sorted(set(ca) | set(cb))
    va = np.array([ca.get(c, np.nan) for c in all_cl], dtype=float)
    vb = np.array([cb.get(c, np.nan) for c in all_cl], dtype=float)
    ma = float(np.nanmean(va))
    mb = float(np.nanmean(vb))
    diff = ma - mb

    rng = np.random.default_rng(seed)
    boots = np.empty(N_BOOT, dtype=float)
    for k in range(N_BOOT):
        ch = rng.integers(len(all_cl), size=len(all_cl))
        boots[k] = float(np.nanmean(va[ch]) - np.nanmean(vb[ch]))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {
        "n_a": na,
        "n_dives_a": int(len(ca)),
        "mean_a": ma,
        "n_b": nb,
        "n_dives_b": int(len(cb)),
        "mean_b": mb,
        "diff": float(diff),
        "ci95": [float(lo), float(hi)],
        "p_boot_2s": min(1.0, float(2.0 * min(np.mean(boots >= 0), np.mean(boots <= 0)))),
    }


def tertile_summary(y: np.ndarray, x: np.ndarray, clusters: np.ndarray, runs: np.ndarray, is_s243c: bool = False, days=None, tags=None) -> dict:
    q1, q2 = np.quantile(x[np.isfinite(x)], [1.0 / 3.0, 2.0 / 3.0])
    masks = {
        "low": x < q1,
        "mid": (x >= q1) & (x < q2),
        "high": x >= q2,
    }
    out = {"edges": [float(q1), float(q2)]}
    for k, m in masks.items():
        if is_s243c:
            w = make_weights_s243c(days, tags, runs, m)
        else:
            w = make_weights_az(clusters, runs, m)
        ok = w > 0
        out[k] = {"n_windows": int(np.count_nonzero(m)), "mean": float(np.dot(w[ok], y[ok]))}
    return out


def analyze_azores(ds: dict, is_clbz60: bool) -> dict:
    m = quad_metrics_batch(ds["gaps"])  # (N, 3): nyq, s2, ql
    nyq, s2, ql = m[:, 0], m[:, 1], m[:, 2]
    cl, rn = ds["cluster"], ds["run"]
    w_all = make_weights_az(cl, rn, np.ones(len(nyq), dtype=bool))
    w_bd = make_weights_az(cl, rn, np.isfinite(ds["log_bdist"]))
    w_kin = make_weights_az(cl, rn, np.isfinite(ds["log_pitch_rate"]))

    res = {
        "n_windows": int(len(nyq)),
        "n_runs": int(len(set(rn.tolist()))),
        "n_dives": int(len(set(cl.tolist()))),
        "overall_nyquist_spike": float(np.dot(w_all, nyq)),
        "overall_nyquist_excess": float(np.dot(w_all, nyq) - NULL_SPIKE),
        "overall_s2": float(np.dot(w_all, s2)),
        "overall_quad_lag": float(np.dot(w_all, ql)),
        "slopes_nyquist_spike": {
            "log_bdist_between": cluster_slope(nyq, ds["log_bdist"], cl, w_bd, within=False),
            "log_ici_within": cluster_slope(nyq, ds["log_ici"], cl, w_all, within=True),
            "log_pitch_rate_within": cluster_slope(nyq, ds["log_pitch_rate"], cl, w_kin, within=True),
            "abs_vspeed_within": cluster_slope(nyq, ds["abs_vspeed"], cl, w_kin, within=True),
        },
        "slopes_s2": {
            "log_bdist_between": cluster_slope(s2, ds["log_bdist"], cl, w_bd, within=False),
            "log_ici_within": cluster_slope(s2, ds["log_ici"], cl, w_all, within=True),
            "log_pitch_rate_within": cluster_slope(s2, ds["log_pitch_rate"], cl, w_kin, within=True),
            "abs_vspeed_within": cluster_slope(s2, ds["abs_vspeed"], cl, w_kin, within=True),
        },
        "u_phase_nyq_diff_late_minus_early": group_mean_and_diff(
            nyq, cl, rn, ds["u_phase"] >= 2.0 / 3.0, ds["u_phase"] < 1.0 / 3.0
        ),
        "u_phase_s2_diff_late_minus_early": group_mean_and_diff(
            s2, cl, rn, ds["u_phase"] >= 2.0 / 3.0, ds["u_phase"] < 1.0 / 3.0
        ),
        "tertiles_nyq_ici": tertile_summary(nyq, ds["log_ici"], cl, rn),
        "tertiles_nyq_u": tertile_summary(nyq, ds["u_phase"], cl, rn),
        "tertiles_s2_pitch_rate": tertile_summary(s2, ds["log_pitch_rate"], cl, rn),
    }
    fin_bd = np.isfinite(ds["log_bdist"])
    bd_med = float(np.median(ds["log_bdist"][fin_bd]))
    res["bdist_median_diff_near_minus_off"] = group_mean_and_diff(
        nyq, cl, rn, fin_bd & (ds["log_bdist"] < bd_med), fin_bd & (ds["log_bdist"] >= bd_med)
    )
    if is_clbz60:
        res["extra_frac"] = float(ds["has_extra"].mean())
        res["extra_diff_nyquist_spike"] = group_mean_and_diff(
            nyq, cl, rn, ds["has_extra"] == 1, ds["has_extra"] == 0
        )
        res["extra_diff_s2"] = group_mean_and_diff(
            s2, cl, rn, ds["has_extra"] == 1, ds["has_extra"] == 0
        )
    return res


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--buzz-mat", type=Path, required=True)
    parser.add_argument("--dive-mat", type=Path, required=True)
    parser.add_argument("--sheet2", type=Path, required=True)
    parser.add_argument("--sheet3", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    clbz = read_azores_with_covariates(args.buzz_mat, args.dive_mat, "CLbz")
    clbz60 = read_azores_with_covariates(args.buzz_mat, args.dive_mat, "CLbz60")
    az_clbz = analyze_azores(clbz, is_clbz60=False)
    az_clbz60 = analyze_azores(clbz60, is_clbz60=True)

    # S243C OTHER_24 comparison on shared axes (log_ici & u_phase)
    s = read_s243c_other24(args.sheet2, args.sheet3)
    sm = quad_metrics_batch(s["gaps"])
    sw = make_weights_s243c(s["day"], s["tag"], s["run"], np.ones(len(sm), dtype=bool))
    s_days = np.unique(s["day"], return_inverse=True)[1]
    s_res = {
        "n_windows": int(len(sm)),
        "overall_nyquist_spike": float(np.dot(sw, sm[:, 0])),
        "overall_s2": float(np.dot(sw, sm[:, 1])),
        "slopes_nyquist_spike": {
            "log_ici_within_day": cluster_slope(sm[:, 0], s["log_ici"], s_days, sw, within=True),
            "u_phase_within_day": cluster_slope(sm[:, 0], s["u_phase"], s_days, sw, within=True),
        },
        "tertiles_nyq_ici": tertile_summary(sm[:, 0], s["log_ici"], s_days, s["run"], is_s243c=True, days=s["day"], tags=s["tag"]),
        "tertiles_nyq_u": tertile_summary(sm[:, 0], s["u_phase"], s_days, s["run"], is_s243c=True, days=s["day"], tags=s["tag"]),
    }

    # Frozen verdicts (primary on CLbz60 nyquist_spike)
    verdicts = {}
    ed = az_clbz60["extra_diff_nyquist_spike"]
    verdicts["detector_extra"] = (
        "SUPPORTED" if ed["diff"] >= 0.20 and ed["ci95"][0] > 0
        else ("OPPOSED" if ed["diff"] <= -0.20 and ed["ci95"][1] < 0 else "NULL_OR_UNCLEAR")
    )
    bd = az_clbz60["slopes_nyquist_spike"]["log_bdist_between"]
    verdicts["seabed_echo"] = (
        "SUPPORTED" if bd["beta"] <= -0.20 and bd["ci95"][1] < 0
        else ("OPPOSED" if bd["beta"] >= 0.20 and bd["ci95"][0] > 0 else "NULL_OR_UNCLEAR")
    )
    ic = az_clbz60["slopes_nyquist_spike"]["log_ici_within"]
    verdicts["ici_scaling"] = (
        "SUPPORTED_SHORT_ICI" if ic["beta"] <= -0.30 and ic["ci95"][1] < 0
        else ("SUPPORTED_LONG_ICI" if ic["beta"] >= 0.30 and ic["ci95"][0] > 0 else "NULL_OR_UNCLEAR")
    )
    pr = az_clbz60["slopes_nyquist_spike"]["log_pitch_rate_within"]
    verdicts["pitch_rate"] = (
        "SUPPORTED" if abs(pr["beta"]) >= 0.15 and (pr["ci95"][0] > 0 or pr["ci95"][1] < 0)
        else "NULL_OR_UNCLEAR"
    )
    ud = az_clbz60["u_phase_nyq_diff_late_minus_early"]
    verdicts["within_buzz_phase"] = (
        "SUPPORTED_LATE" if ud["diff"] >= 0.20 and ud["ci95"][0] > 0
        else ("SUPPORTED_EARLY" if ud["diff"] <= -0.20 and ud["ci95"][1] < 0 else "NULL_OR_UNCLEAR")
    )

    out = {
        "verdicts": verdicts,
        "null_spike_ref": NULL_SPIKE,
        "checksums": {
            "sw17_196a_buzz.mat": BUZZ_DIGEST,
            "sw17_196a_dive.mat": DIVE_DIGEST,
            "data_sheet_2.zip": S243C_DIGESTS[0],
            "data_sheet_3.zip": S243C_DIGESTS[1],
        },
        "azores_clbz": az_clbz,
        "azores_clbz60": az_clbz60,
        "s243c_other24": s_res,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print("VERDICTS:", verdicts)
    print(f"CLbz60 overall nyq={az_clbz60['overall_nyquist_spike']:+.5f} (ex={az_clbz60['overall_nyquist_excess']:+.5f}) s2={az_clbz60['overall_s2']:.3f} extra_frac={az_clbz60['extra_frac']:.4f}")
    print(f"  extra diff nyq={ed['diff']:+.4f} {ed['ci95']} (extra={ed['mean_a']:+.4f}, both={ed['mean_b']:+.4f})")
    print(f"  bdist beta={bd['beta']:+.4f} {bd['ci95']} | near-off={az_clbz60['bdist_median_diff_near_minus_off']['diff']:+.4f} {az_clbz60['bdist_median_diff_near_minus_off']['ci95']}")
    print(f"  ici   beta={ic['beta']:+.4f} {ic['ci95']} | S243C_OTHER24 ici beta={s_res['slopes_nyquist_spike']['log_ici_within_day']['beta']:+.4f} {s_res['slopes_nyquist_spike']['log_ici_within_day']['ci95']}")
    print(f"  pitch beta={pr['beta']:+.4f} {pr['ci95']} | s2 pitch beta={az_clbz60['slopes_s2']['log_pitch_rate_within']['beta']:+.4f} {az_clbz60['slopes_s2']['log_pitch_rate_within']['ci95']}")
    print(f"  u late-early={ud['diff']:+.4f} {ud['ci95']} | S243C_OTHER24 u beta={s_res['slopes_nyquist_spike']['u_phase_within_day']['beta']:+.4f} {s_res['slopes_nyquist_spike']['u_phase_within_day']['ci95']}")


if __name__ == "__main__":
    main()
