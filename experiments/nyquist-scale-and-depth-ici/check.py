"""Independent verifier for Iteration 59 (Azores pitch scale & Norway joint depth x ICI OLS).
Zero imports from score.py; uses np.linalg.lstsq, explicit cosine/sine DFT sums, dense Gram CV, and scalar loops.
"""
import argparse
import csv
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

ECHO_4 = {"sw09_142a", "sw09_153a", "sw09_160a", "sw16_136a"}
X16 = np.linspace(-1.0, 1.0, 16)
D_LIN = np.column_stack((np.ones(16), X16))
D_QUAD = np.column_stack((np.ones(16), X16, X16 * X16))
IDX16 = np.arange(16, dtype=float)
COS_M = np.cos(2.0 * np.pi * np.outer(np.arange(1, 9), IDX16) / 16.0)
SIN_M = np.sin(2.0 * np.pi * np.outer(np.arange(1, 9), IDX16) / 16.0)
QS = np.array([1, 2, 3, 4, 5], dtype=float) / 6.0


def nyq_spike(g):
    lg = np.log(g)
    h1, h2 = lg[:16], lg[17:]
    b1, *_ = np.linalg.lstsq(D_QUAD, h1, rcond=None)
    b2, *_ = np.linalg.lstsq(D_QUAD, h2, rcond=None)

    def sp(r):
        re_p = COS_M @ r
        im_p = -SIN_M @ r
        pw = re_p * re_p + im_p * im_p
        den = float(2.0 * pw[:7].sum() + pw[7])
        return (15.0 * pw / den) if den > 1e-20 else np.zeros(8, dtype=float)

    s = 0.5 * (sp(h1 - D_QUAD @ b1) + sp(h2 - D_QUAD @ b2))
    return float(s[7] - s[6])


def wd_1d(y, x, cl, w):
    pts = [(cl[i], w[i], x[i], y[i]) for i in range(len(y)) if w[i] > 0 and np.isfinite(x[i]) and np.isfinite(y[i])]
    tw = sum(p[1] for p in pts)
    by_c = defaultdict(list)
    for p in pts:
        by_c[p[0]].append((p[1] / tw, p[2], p[3]))
    sxx = sxy = 0.0
    for items in by_c.values():
        sw = sum(a[0] for a in items)
        xm = sum(a[0] * a[1] for a in items) / sw
        ym = sum(a[0] * a[2] for a in items) / sw
        for wi, xi, yi in items:
            sxx += wi * (xi - xm) ** 2
            sxy += wi * (xi - xm) * (yi - ym)
    return float(sxy / sxx)


def wd_joint(y, X, days, w):
    ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1) & (w > 0)
    idx = np.flatnonzero(ok)
    ww = w[idx] / w[idx].sum()
    dd = [days[i] for i in idx]
    xc_all, yc_all = [], []
    for d in sorted(set(dd)):
        m = np.array([x == d for x in dd])
        wm = ww[m]
        wd = wm / wm.sum()
        xc = X[idx[m]] - (wd @ X[idx[m]])[None, :]
        yc = y[idx[m]] - float(np.dot(wd, y[idx[m]]))
        sw = np.sqrt(wm)
        xc_all.append(xc * sw[:, None])
        yc_all.append(yc * sw)
    A = np.vstack(xc_all)
    b = np.concatenate(yc_all)
    coef, *_ = np.linalg.lstsq(A, b, rcond=None)
    return coef


def make_w_s243c(days, tags, rstarts, mask):
    by_d = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for i in range(len(days)):
        if mask[i]:
            by_d[days[i]][tags[i]][rstarts[i]].append(i)
    vd = sorted(d for d in by_d if sum(len(t) for t in by_d[d].values()) >= 10 and sum(len(ii) for t in by_d[d].values() for ii in t.values()) >= 20)
    w = np.zeros(len(days), dtype=float)
    for d in vd:
        tm = by_d[d]
        for tg, rm in tm.items():
            for rs, idxs in rm.items():
                ww = 1.0 / (len(vd) * len(tm) * len(rm) * len(idxs))
                for i in idxs:
                    w[i] = ww
    return w


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--buzz-mat", type=Path, required=True)
    parser.add_argument("--dive-mat", type=Path, required=True)
    parser.add_argument("--sheet1", type=Path, required=True)
    parser.add_argument("--sheet2", type=Path, required=True)
    parser.add_argument("--sheet3", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    args = parser.parse_args()
    res = json.loads(args.results.read_text(encoding="utf-8"))

    # Azores CLbz60
    buzzes = loadmat(str(args.buzz_mat), squeeze_me=True, struct_as_record=False)["buzz"]
    dives = loadmat(str(args.dive_mat), squeeze_me=True, struct_as_record=False)["diving"]
    az_rows = []
    rid = 0
    for bi, b in enumerate(buzzes):
        t = np.atleast_1d(np.asarray(b.CLbz60, dtype=float)).ravel()
        dv = int(b.dive_no)
        d = dives[dv - 1]
        ds, fs = float(d.dive_start), float(d.depth_fs)
        pt = np.asarray(d.pitch_data, dtype=float)
        dp = np.asarray(d.depth_data, dtype=float)
        i0b = max(0, int(np.floor((float(b.start) - ds) * fs)))
        i1b = min(len(pt), int(np.ceil((float(b.end) - ds) * fs)) + 1)
        bpv = float(np.log(float(np.var(pt[i0b:i1b] * np.pi / 180.0, ddof=0)) + 1e-4)) if (i1b - i0b >= 3 and np.all(np.isfinite(pt[i0b:i1b]))) else float("nan")
        if len(t) < 73:
            continue
        g = np.diff(t)
        cuts = np.r_[0, np.flatnonzero((g <= 0) | (g > 0.200)) + 1, len(t)]
        for st, sp in zip(cuts[:-1], cuts[1:]):
            if sp - st < 73 or t[sp - 1] - t[st] < 3.0:
                continue
            f, e = np.searchsorted(t[st:sp], [t[st] + 0.500, t[sp - 1] - 0.500]) + st
            any_add = False
            for idx in range(int(f), int(e) - 33, 34):
                lg = g[idx:idx + 33]
                if not np.all((lg >= 0.012) & (lg <= 0.100)):
                    continue
                i0 = max(0, int(np.floor((t[idx] - ds) * fs)))
                i1 = min(len(dp), int(np.ceil((t[idx + 33] - ds) * fs)) + 1)
                if i1 - i0 >= 3 and np.all(np.isfinite(pt[i0:i1])) and np.all(np.isfinite(dp[i0:i1])):
                    lpr = float(np.log(float(np.mean(np.abs(np.diff(pt[i0:i1]))) * fs) + 1e-4))
                    dkm = float(np.mean(dp[i0:i1]) / 1000.0)
                else:
                    lpr = dkm = float("nan")
                az_rows.append((dv, rid, bi, nyq_spike(lg), bpv, lpr, dkm))
                any_add = True
            if any_add:
                rid += 1
    by_bz = defaultdict(list)
    for r in az_rows:
        if np.isfinite(r[5]):
            by_bz[r[2]].append(r[5])
    bz_m = {k: float(np.mean(v)) for k, v in by_bz.items()}
    by_dv = defaultdict(lambda: defaultdict(list))
    for i, r in enumerate(az_rows):
        by_dv[r[0]][r[1]].append(i)
    w_az = np.zeros(len(az_rows), dtype=float)
    for dv, rm in by_dv.items():
        for rr, idxs in rm.items():
            ww = 1.0 / (len(by_dv) * len(rm) * len(idxs))
            for i in idxs:
                w_az[i] = ww
    az_cl = [r[0] for r in az_rows]
    az_y = [r[3] for r in az_rows]
    az_bpv_b = wd_1d(az_y, [r[4] for r in az_rows], az_cl, w_az)
    az_rel_b = wd_1d(az_y, [r[5] - bz_m[r[2]] if np.isfinite(r[5]) else float("nan") for r in az_rows], az_cl, w_az)
    az_dep_b = wd_1d(az_y, [r[6] for r in az_rows], az_cl, w_az)

    # Norway S101B x S243C
    btab = defaultdict(list)
    with ZipFile(args.sheet1) as zf:
        with io.TextIOWrapper(zf.open("IsojunnoMiller_2018_btab.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["sfromtot"] in ("NA", "NaN", "") or r["duration"] in ("NA", "NaN", "") or r["pitch_var"] in ("NA", "NaN", ""):
                    continue
                t0 = float(r["sfromtot"])
                btab[r["ind"]].append((t0, t0 + float(r["duration"]), float(r["pitch_var"]), float(r["odba_rms"]), float(r["depth_mean"])))
    sa = {}
    for tg, rows in btab.items():
        rows.sort(key=lambda x: x[0])
        sa[tg] = np.array([x[0] for x in rows], dtype=float)
    gl, pwl, ewl, tags, days, rstarts, mamp_l, Xl, nyq_l = [], [], [], [], [], [], [], [], []
    for zp in (args.sheet2, args.sheet3):
        with ZipFile(zp) as zf:
            for name in sorted(zf.namelist()):
                tg = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)[1]
                mat = loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=("sfromtot", "ppeak", "sel90", "clipped"))
                t, pk, en, cl = (np.asarray(mat[f]) for f in ("sfromtot", "ppeak", "sel90", "clipped"))
                g = np.diff(t)
                cuts = np.r_[0, np.flatnonzero((g <= 0) | (g > 0.200)) + 1, len(t)]
                good = (cl == 0) & np.isfinite(pk) & np.isfinite(en)
                rt = btab.get(tg, [])
                sarr = sa.get(tg, np.array([]))
                for st, sp in zip(cuts[:-1], cuts[1:]):
                    if sp - st < 73 or t[sp - 1] - t[st] < 3.0:
                        continue
                    f, e = np.searchsorted(t[st:sp], [t[st] + 0.500, t[sp - 1] - 0.500]) + st
                    for idx in range(int(f), int(e) - 33, 34):
                        lg = g[idx:idx + 33]
                        if not good[idx:idx + 34].all() or not np.all((lg >= 0.012) & (lg <= 0.100)):
                            continue
                        tm = float(0.5 * (t[idx] + t[idx + 33]))
                        if len(sarr) == 0:
                            continue
                        j = int(np.searchsorted(sarr, tm, side="right")) - 1
                        if not (j >= 0 and rt[j][0] <= tm <= rt[j][1]):
                            continue
                        pw = pk[idx:idx + 34].astype(float)
                        ew = en[idx:idx + 34].astype(float)
                        gl.append(lg.astype(float))
                        pwl.append(pw)
                        ewl.append(ew)
                        tags.append(tg)
                        days.append(tg[:8])
                        rstarts.append(int(st))
                        mamp_l.append(max(abs(pw[::2].mean() - pw[1::2].mean()), abs(ew[::2].mean() - ew[1::2].mean())))
                        Xl.append((rt[j][4] / 1000.0, float(np.log(np.median(lg))), float(np.log(rt[j][2] + 1e-4)), float(np.log(rt[j][3]))))
                        nyq_l.append(nyq_spike(lg))

    n = len(gl)
    g_a, pw_a, ew_a = np.asarray(gl), np.asarray(pwl), np.asarray(ewl)
    Xa, mamp, nyq = np.asarray(Xl), np.asarray(mamp_l), np.asarray(nyq_l)

    # Dense-Gram CV on ALL_28
    u_runs = sorted({(tags[i], rstarts[i]) for i in range(n)})
    rk_f = {k: i % 5 for i, k in enumerate(u_runs)}
    folds = np.array([rk_f[(tags[i], rstarts[i])] for i in range(n)], dtype=int)
    hg = np.stack((g_a[:, :16], g_a[:, 17:]), axis=1)
    pl_o, sl_o, pt_o, st_o = pw_a[:, :-1], ew_a[:, :-1], pw_a[:, 1:], ew_a[:, 1:]
    plc = np.stack((pl_o[:, :16] - pl_o[:, :16].mean(1, keepdims=True), pl_o[:, 17:] - pl_o[:, 17:].mean(1, keepdims=True)), axis=1)
    slc = np.stack((sl_o[:, :16] - sl_o[:, :16].mean(1, keepdims=True), sl_o[:, 17:] - sl_o[:, 17:].mean(1, keepdims=True)), axis=1)
    ptc = np.stack((pt_o[:, :16] - pt_o[:, :16].mean(1, keepdims=True), pt_o[:, 17:] - pt_o[:, 17:].mean(1, keepdims=True)), axis=1)
    stc = np.stack((st_o[:, :16] - st_o[:, :16].mean(1, keepdims=True), st_o[:, 17:] - st_o[:, 17:].mean(1, keepdims=True)), axis=1)
    hf = hg.reshape(-1, 16).T
    bg, *_ = np.linalg.lstsq(D_LIN, hf, rcond=None)
    y_ms = (1000.0 * (hf - D_LIN @ bg).T).reshape(n, 2, 16)
    pred = np.zeros_like(y_ms)
    for fold in range(5):
        te = folds == fold
        tr = ~te
        e1 = np.quantile(plc[tr].ravel(), QS)
        e2 = np.quantile(slc[tr].ravel(), QS)
        e3 = np.quantile(ptc[tr].ravel(), QS)
        e4 = np.quantile(stc[tr].ravel(), QS)
        xtx = np.zeros((72, 72), dtype=float)
        xty = np.zeros(72, dtype=float)
        tr_idx = np.flatnonzero(tr)
        for s0 in range(0, len(tr_idx), 2000):
            sl = tr_idx[s0:s0 + 2000]
            b1 = np.clip(np.searchsorted(e1, plc[sl].ravel(), side="right"), 0, 5)
            b2 = np.clip(np.searchsorted(e2, slc[sl].ravel(), side="right"), 0, 5)
            b3 = np.clip(np.searchsorted(e3, ptc[sl].ravel(), side="right"), 0, 5)
            b4 = np.clip(np.searchsorted(e4, stc[sl].ravel(), side="right"), 0, 5)
            m = len(b1)
            Xm = np.zeros((m, 72), dtype=float)
            rr = np.arange(m)
            Xm[rr, 6 * b1 + b2] = 1.0
            Xm[rr, 36 + 6 * b3 + b4] = 1.0
            xtx += Xm.T @ Xm
            xty += Xm.T @ y_ms[sl].ravel()
        coef = np.linalg.solve(xtx + 1e-6 * np.eye(72, dtype=float), xty)
        b1 = np.clip(np.searchsorted(e1, plc[te].ravel(), side="right"), 0, 5)
        b2 = np.clip(np.searchsorted(e2, slc[te].ravel(), side="right"), 0, 5)
        b3 = np.clip(np.searchsorted(e3, ptc[te].ravel(), side="right"), 0, 5)
        b4 = np.clip(np.searchsorted(e4, stc[te].ravel(), side="right"), 0, 5)
        pred[te] = (coef[6 * b1 + b2] + coef[36 + 6 * b3 + b4]).reshape(pred[te].shape)
    nyq_cv = np.array([nyq_spike(np.r_[np.maximum(g_a[i, :16] - 0.001 * pred[i, 0], 1e-4), g_a[i, 16], np.maximum(g_a[i, 17:] - 0.001 * pred[i, 1], 1e-4)]) for i in range(n)])

    w_all = make_w_s243c(days, tags, rstarts, [True] * n)
    w_o24 = make_w_s243c(days, tags, rstarts, [t not in ECHO_4 for t in tags])
    c_raw = wd_joint(nyq, Xa, days, w_all)
    c_cv = wd_joint(nyq_cv, Xa, days, w_all)
    c_mamp = wd_joint(mamp, Xa, days, w_all)
    c_oraw = wd_joint(nyq, Xa, days, w_o24)

    checks = [
        ("az_clbz60_buzz_pvar_beta", res["azores_clbz60"]["nyq_slopes_within_dive"]["buzz_log_pitch_var"]["beta"], az_bpv_b),
        ("az_clbz60_rel_prate_beta", res["azores_clbz60"]["nyq_slopes_within_dive"]["win_log_pitch_rate_rel"]["beta"], az_rel_b),
        ("az_clbz60_depth_beta", res["azores_clbz60"]["nyq_slopes_within_dive"]["depth_km"]["beta"], az_dep_b),
        ("s243c_all_joint_depth_raw", res["norway_all28"]["joint_ols"]["nyquist_spike_raw"]["coefs"]["depth_km"]["beta"], float(c_raw[0])),
        ("s243c_all_joint_ici_raw", res["norway_all28"]["joint_ols"]["nyquist_spike_raw"]["coefs"]["log_ici"]["beta"], float(c_raw[1])),
        ("s243c_all_joint_depth_cv", res["norway_all28"]["joint_ols"]["nyquist_spike_cv6x6"]["coefs"]["depth_km"]["beta"], float(c_cv[0])),
        ("s243c_all_joint_depth_mamp", res["norway_all28"]["joint_ols"]["m_amp"]["coefs"]["depth_km"]["beta"], float(c_mamp[0])),
        ("s243c_other_joint_depth_raw", res["norway_other24"]["joint_ols"]["nyquist_spike_raw"]["coefs"]["depth_km"]["beta"], float(c_oraw[0])),
    ]
    max_diff = 0.0
    for name, a, b in checks:
        d = abs(a - b)
        max_diff = max(max_diff, d)
        print(f"CHECK {name:28s}: score={a:+.12f} check={b:+.12f} diff={d:.3e}")
    print(f"MAX ABS DIFF: {max_diff:.3e}")
    if max_diff >= 1e-9:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
