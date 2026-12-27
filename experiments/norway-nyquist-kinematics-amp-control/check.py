"""Independent verifier for Norway S101B x S243C Nyquist kinematics & amplitude mediation.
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


def build_weights(days, tags, rstarts, mask):
    by_day = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for i in range(len(days)):
        if mask[i]:
            by_day[days[i]][tags[i]][rstarts[i]].append(i)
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


def wd_slope(y, x, days, w):
    pts = [(days[i], w[i], x[i], y[i]) for i in range(len(y)) if w[i] > 0 and np.isfinite(x[i]) and np.isfinite(y[i])]
    tw = sum(p[1] for p in pts)
    by_d = defaultdict(list)
    for p in pts:
        by_d[p[0]].append((p[1] / tw, p[2], p[3]))
    sxx, sxy = 0.0, 0.0
    for d, items in by_d.items():
        sw = sum(a[0] for a in items)
        xm = sum(a[0] * a[1] for a in items) / sw
        ym = sum(a[0] * a[2] for a in items) / sw
        for wi, xi, yi in items:
            sxx += wi * (xi - xm) ** 2
            sxy += wi * (xi - xm) * (yi - ym)
    return float(sxy / sxx)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet1", type=Path, required=True)
    parser.add_argument("--sheet2", type=Path, required=True)
    parser.add_argument("--sheet3", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    args = parser.parse_args()
    res = json.loads(args.results.read_text(encoding="utf-8"))

    btab = defaultdict(list)
    with ZipFile(args.sheet1) as zf:
        with io.TextIOWrapper(zf.open("IsojunnoMiller_2018_btab.csv"), encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["sfromtot"] in ("NA", "NaN", "") or r["duration"] in ("NA", "NaN", "") or r["pitch_var"] in ("NA", "NaN", ""):
                    continue
                t0 = float(r["sfromtot"])
                btab[r["ind"]].append((t0, t0 + float(r["duration"]), float(r["pitch_var"]), float(r["odba_rms"]), float(r["vspeed_mean"])))
    st_arrs = {}
    for tg, rows in btab.items():
        rows.sort(key=lambda x: x[0])
        st_arrs[tg] = np.array([x[0] for x in rows], dtype=float)

    g_l, pw_l, ew_l, tags, days, rstarts, mamp_l, pvar_l, odba_l, vs_l, nyq_l = [], [], [], [], [], [], [], [], [], [], []
    for zp in (args.sheet2, args.sheet3):
        with ZipFile(zp) as zf:
            for name in sorted(zf.namelist()):
                tg = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)[1]
                mat = loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=("sfromtot", "ppeak", "sel90", "clipped"))
                t, pk, en, cl = (np.asarray(mat[f]) for f in ("sfromtot", "ppeak", "sel90", "clipped"))
                g = np.diff(t)
                cuts = np.r_[0, np.flatnonzero((g <= 0) | (g > 0.200)) + 1, len(t)]
                good = (cl == 0) & np.isfinite(pk) & np.isfinite(en)
                rows_t = btab.get(tg, [])
                sa = st_arrs.get(tg, np.array([]))
                for st, sp in zip(cuts[:-1], cuts[1:]):
                    if sp - st < 73 or t[sp - 1] - t[st] < 3.0:
                        continue
                    f, e = np.searchsorted(t[st:sp], [t[st] + 0.500, t[sp - 1] - 0.500]) + st
                    for idx in range(int(f), int(e) - 33, 34):
                        lg = g[idx:idx + 33]
                        if not good[idx:idx + 34].all() or not np.all((lg >= 0.012) & (lg <= 0.100)):
                            continue
                        tm = float(0.5 * (t[idx] + t[idx + 33]))
                        if len(sa) == 0:
                            continue
                        j = int(np.searchsorted(sa, tm, side="right")) - 1
                        if not (j >= 0 and rows_t[j][0] <= tm <= rows_t[j][1]):
                            continue
                        pw = pk[idx:idx + 34].astype(float)
                        ew = en[idx:idx + 34].astype(float)
                        g_l.append(lg.astype(float))
                        pw_l.append(pw)
                        ew_l.append(ew)
                        tags.append(tg)
                        days.append(tg[:8])
                        rstarts.append(int(st))
                        mamp_l.append(max(abs(pw[::2].mean() - pw[1::2].mean()), abs(ew[::2].mean() - ew[1::2].mean())))
                        pvar_l.append(float(np.log(rows_t[j][2] + 1e-4)))
                        odba_l.append(float(np.log(rows_t[j][3])))
                        vs_l.append(abs(rows_t[j][4]))
                        nyq_l.append(nyq_spike(lg))

    n = len(g_l)
    g_a = np.asarray(g_l, dtype=float)
    pw_a = np.asarray(pw_l, dtype=float)
    ew_a = np.asarray(ew_l, dtype=float)
    mamp = np.asarray(mamp_l, dtype=float)
    pvar = np.asarray(pvar_l, dtype=float)
    odba = np.asarray(odba_l, dtype=float)
    vs = np.asarray(vs_l, dtype=float)
    nyq = np.asarray(nyq_l, dtype=float)

    # Dense-Gram 6x6 CV on ALL_28
    u_runs = sorted({(tags[i], rstarts[i]) for i in range(n)})
    rk_f = {k: i % 5 for i, k in enumerate(u_runs)}
    folds = np.array([rk_f[(tags[i], rstarts[i])] for i in range(n)], dtype=int)
    hg = np.stack((g_a[:, :16], g_a[:, 17:]), axis=1)
    pl_o, sl_o, pt_o, st_o = pw_a[:, :-1], ew_a[:, :-1], pw_a[:, 1:], ew_a[:, 1:]
    plc = np.stack((pl_o[:, :16] - pl_o[:, :16].mean(1, keepdims=True), pl_o[:, 17:] - pl_o[:, 17:].mean(1, keepdims=True)), axis=1)
    slc = np.stack((sl_o[:, :16] - sl_o[:, :16].mean(1, keepdims=True), sl_o[:, 17:] - sl_o[:, 17:].mean(1, keepdims=True)), axis=1)
    ptc = np.stack((pt_o[:, :16] - pt_o[:, :16].mean(1, keepdims=True), pt_o[:, 17:] - pt_o[:, 17:].mean(1, keepdims=True)), axis=1)
    stc = np.stack((st_o[:, :16] - st_o[:, :16].mean(1, keepdims=True), st_o[:, 17:] - st_o[:, 17:].mean(1, keepdims=True)), axis=1)
    hg_flat = hg.reshape(-1, 16).T
    bg, *_ = np.linalg.lstsq(D_LIN, hg_flat, rcond=None)
    y_ms = (1000.0 * (hg_flat - D_LIN @ bg).T).reshape(n, 2, 16)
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
            X = np.zeros((m, 72), dtype=float)
            rr = np.arange(m)
            X[rr, 6 * b1 + b2] = 1.0
            X[rr, 36 + 6 * b3 + b4] = 1.0
            xtx += X.T @ X
            xty += X.T @ y_ms[sl].ravel()
        coef = np.linalg.solve(xtx + 1e-6 * np.eye(72, dtype=float), xty)
        b1 = np.clip(np.searchsorted(e1, plc[te].ravel(), side="right"), 0, 5)
        b2 = np.clip(np.searchsorted(e2, slc[te].ravel(), side="right"), 0, 5)
        b3 = np.clip(np.searchsorted(e3, ptc[te].ravel(), side="right"), 0, 5)
        b4 = np.clip(np.searchsorted(e4, stc[te].ravel(), side="right"), 0, 5)
        pred[te] = (coef[6 * b1 + b2] + coef[36 + 6 * b3 + b4]).reshape(pred[te].shape)

    nyq_cv = np.empty(n, dtype=float)
    for i in range(n):
        ga = g_a[i].copy()
        ga[:16] = np.maximum(ga[:16] - 0.001 * pred[i, 0], 1e-4)
        ga[17:] = np.maximum(ga[17:] - 0.001 * pred[i, 1], 1e-4)
        nyq_cv[i] = nyq_spike(ga)

    w_all = build_weights(days, tags, rstarts, [True] * n)
    w_flat = build_weights(days, tags, rstarts, (mamp <= 0.15).tolist())
    w_o24 = build_weights(days, tags, rstarts, [t not in ECHO_4 for t in tags])

    checks = [
        ("n_matched_all28", float(res["n_total_windows"] - res["n_unmatched_windows"]), float(n)),
        ("all28_nyq_raw_mean", res["all28"]["means"]["nyquist_spike_raw"], float(np.dot(w_all, nyq))),
        ("all28_pitch_beta_raw", res["all28"]["slopes"]["nyquist_spike_raw"]["log_pitch_var"]["beta"], wd_slope(nyq, pvar, days, w_all)),
        ("all28_pitch_beta_cv6x6", res["all28"]["slopes"]["nyquist_spike_cv6x6"]["log_pitch_var"]["beta"], wd_slope(nyq_cv, pvar, days, w_all)),
        ("all28_pitch_beta_flat015", res["all28"]["slopes"]["nyquist_spike_flat015"]["log_pitch_var"]["beta"], wd_slope(nyq, pvar, days, w_flat)),
        ("all28_pitch_beta_mamp", res["all28"]["slopes"]["m_amp"]["log_pitch_var"]["beta"], wd_slope(mamp, pvar, days, w_all)),
        ("all28_vspeed_beta_raw", res["all28"]["slopes"]["nyquist_spike_raw"]["abs_vspeed"]["beta"], wd_slope(nyq, vs, days, w_all)),
        ("all28_odba_beta_raw", res["all28"]["slopes"]["nyquist_spike_raw"]["log_odba"]["beta"], wd_slope(nyq, odba, days, w_all)),
        ("other24_pitch_beta_raw", res["other24"]["slopes"]["nyquist_spike_raw"]["log_pitch_var"]["beta"], wd_slope(nyq, pvar, days, w_o24)),
    ]
    max_diff = 0.0
    for name, a, b in checks:
        d = abs(a - b)
        max_diff = max(max_diff, d)
        print(f"CHECK {name:26s}: score={a:+.12f} check={b:+.12f} diff={d:.3e}")
    print(f"MAX ABS DIFF: {max_diff:.3e}")
    if max_diff >= 1e-9:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
