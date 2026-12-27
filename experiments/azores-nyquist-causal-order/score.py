"""Causal temporal order (lag -2..+2 s) and ecological context (diurnal, bottom, prey echo)
of within-buzz calm-gliding Nyquist (f = 0.5) coupling in Azores sw17_196a.
"""
import argparse
import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np
from scipy.io import loadmat

BUZZ_DIGEST = "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2"
DIVE_DIGEST = "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"
ECHO_DIGEST = "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"
LAGS_S = (-2.0, -1.0, 0.0, 1.0, 2.0)
SEED = 20261227
N_BOOT = 2_000

X16 = np.linspace(-1.0, 1.0, 16)
D_QUAD = np.column_stack((np.ones(16), X16, X16 * X16))
Q16_QUAD = np.eye(16) - D_QUAD @ np.linalg.pinv(D_QUAD)


def sha256_file(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fast(gaps: np.ndarray) -> bool:
    return bool(np.all((gaps >= 0.012) & (gaps <= 0.100)))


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


def slice_box(arr: np.ndarray, t_center: float, d_start: float, fs: float, half_w: float = 0.5) -> np.ndarray | None:
    """Slice exact [t_center - half_w, t_center + half_w] requiring >= 10 finite samples."""
    i0 = int(np.ceil((t_center - half_w - d_start) * fs - 1e-9))
    i1 = int(np.floor((t_center + half_w - d_start) * fs + 1e-9)) + 1
    if i0 < 0 or i1 > len(arr) or (i1 - i0) < 10:
        return None
    seg = arr[i0:i1]
    if not np.all(np.isfinite(seg)):
        return None
    return seg


def within_buzz_center(vals: np.ndarray, buzz_ids: np.ndarray) -> np.ndarray:
    out = np.full_like(vals, np.nan, dtype=float)
    for bi in np.unique(buzz_ids):
        m = (buzz_ids == bi) & np.isfinite(vals)
        if np.any(m):
            out[m] = vals[m] - float(np.mean(vals[m]))
    return out


def make_weights_az(dives: np.ndarray, runs: np.ndarray, mask: np.ndarray | None = None) -> np.ndarray:
    idxs = np.arange(len(dives)) if mask is None else np.flatnonzero(mask)
    by_cl = defaultdict(lambda: defaultdict(list))
    for i in idxs:
        by_cl[int(dives[i])][int(runs[i])].append(int(i))
    w = np.zeros(len(dives), dtype=float)
    n_cl = len(by_cl)
    if n_cl == 0:
        return w
    for dv, rmap in by_cl.items():
        n_r = len(rmap)
        for rid, ii in rmap.items():
            ww = 1.0 / (n_cl * n_r * len(ii))
            for i in ii:
                w[i] = ww
    return w


def within_dive_1d(y: np.ndarray, x: np.ndarray, dives: np.ndarray, w_base: np.ndarray, seed: int = SEED) -> dict:
    ok = np.isfinite(y) & np.isfinite(x) & (w_base > 0)
    idx = np.flatnonzero(ok)
    if len(idx) == 0:
        return {"n_windows": 0, "n_dives": 0}
    w = w_base[idx] / w_base[idx].sum()
    yy, xx, dv = y[idx], x[idx], dives[idx]
    u_dv = sorted(set(dv.tolist()))
    sxx, sxy = [], []
    for c in u_dv:
        m = dv == c
        wc = w[m] / w[m].sum()
        xc = xx[m] - float(np.dot(wc, xx[m]))
        yc = yy[m] - float(np.dot(wc, yy[m]))
        sxx.append(float(np.dot(w[m], xc * xc)))
        sxy.append(float(np.dot(w[m], xc * yc)))
    sxx = np.asarray(sxx, dtype=float)
    sxy = np.asarray(sxy, dtype=float)
    beta = float(sxy.sum() / sxx.sum())
    ch = np.random.default_rng(seed).integers(len(u_dv), size=(N_BOOT, len(u_dv)))
    bs = sxy[ch].sum(axis=1) / np.maximum(sxx[ch].sum(axis=1), 1e-20)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    lodo = (sxy.sum() - sxy) / np.maximum(sxx.sum() - sxx, 1e-20)
    return {
        "n_windows": int(len(idx)),
        "n_dives": int(len(u_dv)),
        "beta": beta,
        "dive_ci95": [float(lo), float(hi)],
        "p_boot_2s": min(1.0, float(2.0 * min(np.mean(bs >= 0), np.mean(bs <= 0)))),
        "lodo_range": [float(lodo.min()), float(lodo.max())],
    }


def paired_lag_diff(y: np.ndarray, xa: np.ndarray, xb: np.ndarray, dives: np.ndarray, w_base: np.ndarray, seed: int = SEED) -> dict:
    """Paired dive-bootstrap CI for beta(xa) - beta(xb) on common finite rows."""
    ok = np.isfinite(y) & np.isfinite(xa) & np.isfinite(xb) & (w_base > 0)
    idx = np.flatnonzero(ok)
    w = w_base[idx] / w_base[idx].sum()
    yy, a, b, dv = y[idx], xa[idx], xb[idx], dives[idx]
    u_dv = sorted(set(dv.tolist()))
    sa2, say, sb2, sby = [], [], [], []
    for c in u_dv:
        m = dv == c
        wc = w[m] / w[m].sum()
        yc = yy[m] - float(np.dot(wc, yy[m]))
        ac = a[m] - float(np.dot(wc, a[m]))
        bc = b[m] - float(np.dot(wc, b[m]))
        sa2.append(float(np.dot(w[m], ac * ac)))
        say.append(float(np.dot(w[m], ac * yc)))
        sb2.append(float(np.dot(w[m], bc * bc)))
        sby.append(float(np.dot(w[m], bc * yc)))
    sa2, say, sb2, sby = map(np.asarray, (sa2, say, sb2, sby))
    diff = float(say.sum() / sa2.sum() - sby.sum() / sb2.sum())
    ch = np.random.default_rng(seed).integers(len(u_dv), size=(N_BOOT, len(u_dv)))
    bs = say[ch].sum(axis=1) / np.maximum(sa2[ch].sum(axis=1), 1e-20) - sby[ch].sum(axis=1) / np.maximum(sb2[ch].sum(axis=1), 1e-20)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {
        "n_windows": int(len(idx)),
        "n_dives": int(len(u_dv)),
        "beta_a": float(say.sum() / sa2.sum()),
        "beta_b": float(sby.sum() / sb2.sum()),
        "diff": diff,
        "dive_ci95": [float(lo), float(hi)],
        "p_boot_2s": min(1.0, float(2.0 * min(np.mean(bs >= 0), np.mean(bs <= 0)))),
    }


def within_dive_ols(y: np.ndarray, X: np.ndarray, dives: np.ndarray, w_base: np.ndarray, names: tuple[str, ...], seed: int = SEED) -> dict:
    ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1) & (w_base > 0)
    idx = np.flatnonzero(ok)
    w = w_base[idx] / w_base[idx].sum()
    yy, XX, dv = y[idx], X[idx], dives[idx]
    u_dv = sorted(set(dv.tolist()))
    p = XX.shape[1]
    d_xtx = np.zeros((len(u_dv), p, p), dtype=float)
    d_xty = np.zeros((len(u_dv), p), dtype=float)
    for k, c in enumerate(u_dv):
        m = dv == c
        wm = w[m]
        wd = wm / wm.sum()
        xc = XX[m] - (wd @ XX[m])[None, :]
        yc = yy[m] - float(np.dot(wd, yy[m]))
        wxc = xc * wm[:, None]
        d_xtx[k] = wxc.T @ xc
        d_xty[k] = wxc.T @ yc
    beta = np.linalg.solve(d_xtx.sum(axis=0), d_xty.sum(axis=0))
    ch = np.random.default_rng(seed).integers(len(u_dv), size=(N_BOOT, len(u_dv)))
    boots = np.empty((N_BOOT, p), dtype=float)
    for b in range(N_BOOT):
        boots[b] = np.linalg.solve(d_xtx[ch[b]].sum(axis=0), d_xty[ch[b]].sum(axis=0))
    coefs = {}
    for j, nm in enumerate(names):
        lo, hi = np.percentile(boots[:, j], [2.5, 97.5])
        coefs[nm] = {
            "beta": float(beta[j]),
            "dive_ci95": [float(lo), float(hi)],
            "p_boot_2s": min(1.0, float(2.0 * min(np.mean(boots[:, j] >= 0), np.mean(boots[:, j] <= 0)))),
        }
    return {"n_windows": int(len(idx)), "n_dives": int(len(u_dv)), "coefs": coefs}


def read_azores(buzz_mat: Path, dive_mat: Path, echo_mat: Path, field: str) -> dict:
    if sha256_file(buzz_mat) != BUZZ_DIGEST:
        raise ValueError(f"Checksum mismatch: {buzz_mat.name}")
    if sha256_file(dive_mat) != DIVE_DIGEST:
        raise ValueError(f"Checksum mismatch: {dive_mat.name}")
    if sha256_file(echo_mat) != ECHO_DIGEST:
        raise ValueError(f"Checksum mismatch: {echo_mat.name}")

    buzzes = loadmat(str(buzz_mat), squeeze_me=True, struct_as_record=False)["buzz"]
    dives = loadmat(str(dive_mat), squeeze_me=True, struct_as_record=False)["diving"]
    echos = loadmat(str(echo_mat), squeeze_me=True, struct_as_record=False)["echo"]

    gaps_l, dive_l, run_l, bz_l, diur_l, bdist_l, log_ici_l = [], [], [], [], [], [], []
    lpr_l = {tau: [] for tau in LAGS_S}
    vs_l = {tau: [] for tau in LAGS_S}
    apitch_l, pitch_l, pacc_l = [], [], []
    dt_prey_l, pd_prev_l = [], []

    rid = 0
    for bi, b in enumerate(buzzes):
        times = np.atleast_1d(np.asarray(getattr(b, field), dtype=float)).ravel()
        if len(times) < 73:
            continue
        dv = int(getattr(b, "dive_no"))
        diur = str(getattr(b, "diurnal"))
        bdist = float(getattr(b, "bottom_dist"))
        d = dives[dv - 1]
        ec = echos[dv - 1]
        ds, fs = float(d.dive_start), float(d.depth_fs)
        depth = np.asarray(d.depth_data, dtype=float)
        pitch = np.asarray(d.pitch_data, dtype=float)
        pmt = np.atleast_1d(np.asarray(ec.prey_midtime, dtype=float)).ravel()
        pdst = np.atleast_1d(np.asarray(ec.prey_dist, dtype=float)).ravel()
        ok_p = np.isfinite(pmt) & np.isfinite(pdst)
        pmt_ok = pmt[ok_p]
        pdst_ok = pdst[ok_p]
        order = np.argsort(pmt_ok)
        pmt_ok = pmt_ok[order]
        pdst_ok = pdst_ok[order]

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
                tm = 0.5 * float(times[idx] + times[idx + 33])
                gaps_l.append(lg)
                dive_l.append(dv)
                run_l.append(rid)
                bz_l.append(bi)
                diur_l.append(diur)
                bdist_l.append(bdist)
                log_ici_l.append(float(np.log(np.median(lg))))

                for tau in LAGS_S:
                    sp = slice_box(pitch, tm + tau, ds, fs)
                    sd = slice_box(depth, tm + tau, ds, fs)
                    lpr_l[tau].append(float(np.log(float(np.mean(np.abs(np.diff(sp))) * fs) + 1e-4)) if sp is not None else float("nan"))
                    vs_l[tau].append(float(abs(float(np.mean(np.diff(sd))) * fs)) if sd is not None else float("nan"))

                sp0 = slice_box(pitch, tm, ds, fs)
                if sp0 is not None:
                    apitch_l.append(float(np.mean(np.abs(sp0))))
                    pitch_l.append(float(np.mean(sp0)))
                    pacc_l.append(float(np.log(float(np.mean(np.abs(np.diff(sp0, n=2))) * fs * fs) + 1e-4)))
                else:
                    apitch_l.append(float("nan"))
                    pitch_l.append(float("nan"))
                    pacc_l.append(float("nan"))

                if len(pmt_ok) > 0:
                    j = int(np.searchsorted(pmt_ok, tm, side="right")) - 1
                    if j >= 0:
                        dt = tm - float(pmt_ok[j])
                        dt_prey_l.append(dt)
                        pd_prev_l.append(float(pdst_ok[j]) if dt <= 30.0 else float("nan"))
                    else:
                        dt_prey_l.append(float("nan"))
                        pd_prev_l.append(float("nan"))
                else:
                    dt_prey_l.append(float("nan"))
                    pd_prev_l.append(float("nan"))
                added = True
            if added:
                rid += 1

    bz_arr = np.asarray(bz_l, dtype=np.int64)
    lpr = {t: np.asarray(lpr_l[t], dtype=float) for t in LAGS_S}
    vs = {t: np.asarray(vs_l[t], dtype=float) for t in LAGS_S}
    lpr_rel = {t: within_buzz_center(lpr[t], bz_arr) for t in LAGS_S}
    vs_rel = {t: within_buzz_center(vs[t], bz_arr) for t in LAGS_S}
    return {
        "gaps": np.asarray(gaps_l, dtype=float),
        "dive": np.asarray(dive_l, dtype=np.int64),
        "run": np.asarray(run_l, dtype=np.int64),
        "buzz_id": bz_arr,
        "diurnal": np.asarray(diur_l),
        "bottom_dist": np.asarray(bdist_l, dtype=float),
        "log_ici": np.asarray(log_ici_l, dtype=float),
        "lpr": lpr,
        "lpr_rel": lpr_rel,
        "abs_vs": vs,
        "abs_vs_rel": vs_rel,
        "abs_pitch_deg": np.asarray(apitch_l, dtype=float),
        "pitch_deg": np.asarray(pitch_l, dtype=float),
        "log_pitch_acc": np.asarray(pacc_l, dtype=float),
        "dt_prev_prey": np.asarray(dt_prey_l, dtype=float),
        "prey_dist_prev": np.asarray(pd_prev_l, dtype=float),
    }


def analyze_list(ds: dict) -> dict:
    nyq, s2 = quad_nyquist_and_s2(ds["gaps"])
    dives, runs = ds["dive"], ds["run"]
    w = make_weights_az(dives, runs)

    # Part 1: lag curves & paired differences
    lags_lpr = {f"{t:+.0f}": within_dive_1d(nyq, ds["lpr"][t], dives, w) for t in LAGS_S}
    lags_lpr_rel = {f"{t:+.0f}": within_dive_1d(nyq, ds["lpr_rel"][t], dives, w) for t in LAGS_S}
    lags_vs_rel = {f"{t:+.0f}": within_dive_1d(nyq, ds["abs_vs_rel"][t], dives, w) for t in LAGS_S}
    lags_s2_rel = {f"{t:+.0f}": within_dive_1d(s2, ds["lpr_rel"][t], dives, w) for t in LAGS_S}

    paired_rel = {
        "m1_minus_p1": paired_lag_diff(nyq, ds["lpr_rel"][-1.0], ds["lpr_rel"][1.0], dives, w),
        "m2_minus_p2": paired_lag_diff(nyq, ds["lpr_rel"][-2.0], ds["lpr_rel"][2.0], dives, w),
        "0_minus_m1": paired_lag_diff(nyq, ds["lpr_rel"][0.0], ds["lpr_rel"][-1.0], dives, w),
        "0_minus_p1": paired_lag_diff(nyq, ds["lpr_rel"][0.0], ds["lpr_rel"][1.0], dives, w),
    }
    paired_raw = {
        "m1_minus_p1": paired_lag_diff(nyq, ds["lpr"][-1.0], ds["lpr"][1.0], dives, w),
        "m2_minus_p2": paired_lag_diff(nyq, ds["lpr"][-2.0], ds["lpr"][2.0], dives, w),
        "0_minus_m1": paired_lag_diff(nyq, ds["lpr"][0.0], ds["lpr"][-1.0], dives, w),
        "0_minus_p1": paired_lag_diff(nyq, ds["lpr"][0.0], ds["lpr"][1.0], dives, w),
    }

    x3_raw = np.column_stack((ds["lpr"][-1.0], ds["lpr"][0.0], ds["lpr"][1.0]))
    x3_rel = np.column_stack((ds["lpr_rel"][-1.0], ds["lpr_rel"][0.0], ds["lpr_rel"][1.0]))
    ols3_raw = within_dive_ols(nyq, x3_raw, dives, w, ("lag_m1", "lag_0", "lag_p1"))
    ols3_rel = within_dive_ols(nyq, x3_rel, dives, w, ("lag_m1", "lag_0", "lag_p1"))

    # Part 2: kinematics at tau=0
    kin = {
        "abs_pitch_deg": within_dive_1d(nyq, ds["abs_pitch_deg"], dives, w),
        "pitch_deg": within_dive_1d(nyq, ds["pitch_deg"], dives, w),
        "log_pitch_acc": within_dive_1d(nyq, ds["log_pitch_acc"], dives, w),
        "abs_vs_0": within_dive_1d(nyq, ds["abs_vs"][0.0], dives, w),
        "log_ici": within_dive_1d(nyq, ds["log_ici"], dives, w),
        "abs_pitch_deg_rel": within_dive_1d(nyq, within_buzz_center(ds["abs_pitch_deg"], ds["buzz_id"]), dives, w),
        "log_pitch_acc_rel": within_dive_1d(nyq, within_buzz_center(ds["log_pitch_acc"], ds["buzz_id"]), dives, w),
    }
    x4 = np.column_stack((ds["lpr"][0.0], ds["abs_vs"][0.0], ds["abs_pitch_deg"], ds["log_ici"]))
    ols4 = within_dive_ols(nyq, x4, dives, w, ("lpr_0", "abs_vs_0", "abs_pitch_deg", "log_ici"))

    # Part 3: diurnal, bottom, prey echo context
    diur = ds["diurnal"]
    bd = ds["bottom_dist"]
    dtp = ds["dt_prev_prey"]
    log1p_pd = np.log1p(np.maximum(ds["prey_dist_prev"], 0.0))

    def ctx_summary(mask):
        wm = make_weights_az(dives, runs, mask)
        ok = wm > 0
        if not np.any(ok):
            return {"n_windows": 0, "n_dives": 0}
        return {
            "n_windows": int(np.count_nonzero(ok)),
            "n_dives": len(set(dives[ok].tolist())),
            "mean_nyq": float(np.dot(wm[ok], nyq[ok])),
            "mean_s2": float(np.dot(wm[ok], s2[ok])),
            "lpr_rel_0": within_dive_1d(nyq, ds["lpr_rel"][0.0], dives, wm),
        }

    context = {
        "day": ctx_summary(diur == "day"),
        "night": ctx_summary(diur == "night"),
        "near_bottom_lt100": ctx_summary(np.isfinite(bd) & (bd < 0.133)),
        "off_bottom_ge100": ctx_summary(np.isfinite(bd) & (bd >= 0.133)),
        "unknown_bottom": ctx_summary(~np.isfinite(bd)),
        "prey_recent_le10s": ctx_summary(np.isfinite(dtp) & (dtp <= 10.0)),
        "prey_older_gt10s": ctx_summary(np.isfinite(dtp) & (dtp > 10.0)),
        "log1p_prey_dist_slope": within_dive_1d(nyq, log1p_pd, dives, w),
    }

    return {
        "n_windows": int(len(nyq)),
        "n_dives": len(set(dives.tolist())),
        "overall_nyq": float(np.dot(w, nyq)),
        "lags_lpr_raw": lags_lpr,
        "lags_lpr_rel": lags_lpr_rel,
        "lags_abs_vs_rel": lags_vs_rel,
        "lags_s2_rel": lags_s2_rel,
        "paired_rel": paired_rel,
        "paired_raw": paired_raw,
        "ols3_raw": ols3_raw,
        "ols3_rel": ols3_rel,
        "kinematics_tau0": kin,
        "ols4_tau0": ols4,
        "context": context,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--buzz-mat", type=Path, required=True)
    ap.add_argument("--dive-mat", type=Path, required=True)
    ap.add_argument("--echo-mat", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    clbz60 = analyze_list(read_azores(args.buzz_mat, args.dive_mat, args.echo_mat, "CLbz60"))
    clbz = analyze_list(read_azores(args.buzz_mat, args.dive_mat, args.echo_mat, "CLbz"))

    # Frozen verdicts on CLbz60 lpr_rel
    b_m1 = clbz60["lags_lpr_rel"]["-1"]["beta"]
    b_0 = clbz60["lags_lpr_rel"]["+0"]["beta"]
    b_p1 = clbz60["lags_lpr_rel"]["+1"]["beta"]
    ci_m1 = clbz60["lags_lpr_rel"]["-1"]["dive_ci95"]
    ci_0 = clbz60["lags_lpr_rel"]["+0"]["dive_ci95"]
    ci_p1 = clbz60["lags_lpr_rel"]["+1"]["dive_ci95"]
    d1 = clbz60["paired_rel"]["m1_minus_p1"]["dive_ci95"]

    if d1[1] < 0.0 and ci_m1[1] < 0.0:
        v_order = "STEADY_GLIDE_FIRST"
    elif d1[0] > 0.0 and ci_p1[1] < 0.0:
        v_order = "NYQUIST_FIRST"
    elif ci_0[1] < 0.0 and b_0 < b_m1 and b_0 < b_p1 and (d1[0] <= 0.0 <= d1[1]):
        v_order = "SIMULTANEOUS_COUPLING"
    else:
        v_order = "UNCLEAR_ORDER"

    cx = clbz60["context"]
    b_day = cx["day"]["lpr_rel_0"]["beta"]
    b_ngt = cx["night"]["lpr_rel_0"]["beta"]
    b_nb = cx["near_bottom_lt100"]["lpr_rel_0"]["beta"]
    b_ob = cx["off_bottom_ge100"]["lpr_rel_0"]["beta"]
    if b_day < -0.10 and b_ngt < -0.10 and b_nb < 0.0 and b_ob < 0.0:
        v_ctx = "CONTEXT_INVARIANT"
    elif (b_day > 0.05 and b_ngt < -0.10) or (b_ngt > 0.05 and b_day < -0.10) or (b_nb > 0.05 and b_ob < -0.10) or (b_ob > 0.05 and b_nb < -0.10):
        v_ctx = "CONTEXT_SPECIFIC"
    else:
        v_ctx = "MIXED_CONTEXT"

    out = {
        "verdict_order": v_order,
        "verdict_context": v_ctx,
        "checksums": {
            "sw17_196a_buzz.mat": BUZZ_DIGEST,
            "sw17_196a_dive.mat": DIVE_DIGEST,
            "sw17_196a_echo.mat": ECHO_DIGEST,
        },
        "clbz60": clbz60,
        "clbz": clbz,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT_ORDER: {v_order} | VERDICT_CONTEXT: {v_ctx}")
    for nm, a in (("CLbz60", clbz60), ("CLbz", clbz)):
        print(f"=== {nm} n={a['n_windows']}/{a['n_dives']}dv ===")
        print("  lpr_rel lags:", " | ".join(f"{k}:{a['lags_lpr_rel'][k]['beta']:+.4f}[{a['lags_lpr_rel'][k]['dive_ci95'][0]:+.3f},{a['lags_lpr_rel'][k]['dive_ci95'][1]:+.3f}]" for k in ("-2", "-1", "+0", "+1", "+2")))
        print("  lpr_raw lags:", " | ".join(f"{k}:{a['lags_lpr_raw'][k]['beta']:+.4f}[{a['lags_lpr_raw'][k]['dive_ci95'][0]:+.3f},{a['lags_lpr_raw'][k]['dive_ci95'][1]:+.3f}]" for k in ("-2", "-1", "+0", "+1", "+2")))
        p1 = a["paired_rel"]["m1_minus_p1"]
        print(f"  paired_rel (-1 - +1)={p1['diff']:+.4f} [{p1['dive_ci95'][0]:+.4f},{p1['dive_ci95'][1]:+.4f}] p={p1['p_boot_2s']:.3f}")
        print("  ols3_rel:", {k: (round(v["beta"], 4), [round(x, 3) for x in v["dive_ci95"]]) for k, v in a["ols3_rel"]["coefs"].items()})
        print("  ols4_tau0:", {k: (round(v["beta"], 4), [round(x, 3) for x in v["dive_ci95"]]) for k, v in a["ols4_tau0"]["coefs"].items()})
        for ck in ("day", "night", "near_bottom_lt100", "off_bottom_ge100", "prey_recent_le10s", "prey_older_gt10s"):
            cv = a["context"][ck]
            print(f"  ctx {ck:18s}: w={cv['n_windows']:4d} d={cv['n_dives']:2d} nyq={cv['mean_nyq']:+.4f} lpr_rel={cv['lpr_rel_0']['beta']:+.4f}[{cv['lpr_rel_0']['dive_ci95'][0]:+.3f},{cv['lpr_rel_0']['dive_ci95'][1]:+.3f}]")
        pd = a["context"]["log1p_prey_dist_slope"]
        print(f"  log1p_prey_dist: w={pd['n_windows']} d={pd['n_dives']} b={pd['beta']:+.4f} [{pd['dive_ci95'][0]:+.3f},{pd['dive_ci95'][1]:+.3f}]")


if __name__ == "__main__":
    main()
