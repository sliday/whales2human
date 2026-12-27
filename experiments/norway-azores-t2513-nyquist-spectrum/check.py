"""Independent verifier for quadratic-detrended Nyquist spectrum.
Zero imports from score.py; uses np.linalg.lstsq, explicit cosine/sine DFT sums, dense Gram CV, and scalar loops.
"""
import argparse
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
C_VEC = np.array([1.0, -4.0, 6.0, -4.0, 1.0]) / 16.0
QS = np.array([1, 2, 3, 4, 5], dtype=float) / 6.0
IDX16 = np.arange(16, dtype=float)
COS_M = np.cos(2.0 * np.pi * np.outer(np.arange(1, 9), IDX16) / 16.0)
SIN_M = np.sin(2.0 * np.pi * np.outer(np.arange(1, 9), IDX16) / 16.0)


def lag_c(r1, r2):
    v1 = float(np.mean(r1 * r1))
    v2 = float(np.mean(r2 * r2))
    rk = []
    for k in range(2, 7):
        a1 = float(np.mean(r1[:-k] * r1[k:]) / v1) if v1 > 1e-20 else 0.0
        a2 = float(np.mean(r2[:-k] * r2[k:]) / v2) if v2 > 1e-20 else 0.0
        rk.append(0.5 * (a1 + a2))
    return float(np.dot(C_VEC, rk))


def dft_spec(r):
    re_p = COS_M @ r
    im_p = -SIN_M @ r
    pw = re_p * re_p + im_p * im_p
    den = float(2.0 * pw[:7].sum() + pw[7])
    return (15.0 * pw / den) if den > 1e-20 else np.zeros(8, dtype=float)


def win_metrics(g):
    logs = np.log(g)
    h1, h2 = logs[:16], logs[17:]
    bl1, *_ = np.linalg.lstsq(D_LIN, h1, rcond=None)
    bl2, *_ = np.linalg.lstsq(D_LIN, h2, rcond=None)
    lin_l = lag_c(h1 - D_LIN @ bl1, h2 - D_LIN @ bl2)
    bq1, *_ = np.linalg.lstsq(D_QUAD, h1, rcond=None)
    bq2, *_ = np.linalg.lstsq(D_QUAD, h2, rcond=None)
    q1, q2 = h1 - D_QUAD @ bq1, h2 - D_QUAD @ bq2
    quad_l = lag_c(q1, q2)
    sp = 0.5 * (dft_spec(q1) + dft_spec(q2))
    return lin_l, quad_l, float(sp[7]), float(sp[7] - sp[6])


def agg_s243c(rows):
    by_run = defaultdict(list)
    for tag, st, vals in rows:
        by_run[(tag, st)].append(vals)
    by_day = defaultdict(list)
    for k in sorted(by_run):
        by_day[k[0][:8]].append(k)
    days = [d for d in sorted(by_day) if len(by_day[d]) >= 10 and sum(len(by_run[k]) for k in by_day[d]) >= 20]
    d_vals = []
    for d in days:
        keys = by_day[d]
        tags = {k[0] for k in keys}
        pt = {t: sum(1 for k in keys if k[0] == t) for t in tags}
        acc = np.zeros(4, dtype=float)
        for k in keys:
            w = 1.0 / (len(tags) * pt[k[0]])
            acc += np.asarray(by_run[k], dtype=float).mean(axis=0) * w
        d_vals.append(acc)
    return np.asarray(d_vals, dtype=float).mean(axis=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet2", type=Path, required=True)
    parser.add_argument("--sheet3", type=Path, required=True)
    parser.add_argument("--buzz-mat", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    args = parser.parse_args()
    res = json.loads(args.results.read_text(encoding="utf-8"))

    all_rows, amp050_rows, other_gaps = [], [], []
    for p in (args.sheet2, args.sheet3):
        with ZipFile(p) as zf:
            for name in sorted(zf.namelist()):
                tag = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)[1]
                mat = loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=("sfromtot", "ppeak", "sel90", "clipped"))
                t, pk, en, cl = (np.asarray(mat[k]) for k in ("sfromtot", "ppeak", "sel90", "clipped"))
                g = np.diff(t)
                cuts = np.r_[0, np.flatnonzero((g <= 0) | (g > 0.200)) + 1, len(t)]
                good = (cl == 0) & np.isfinite(pk) & np.isfinite(en)
                for st, sp in zip(cuts[:-1], cuts[1:]):
                    if sp - st < 73 or t[sp - 1] - t[st] < 3.0:
                        continue
                    f, e = np.searchsorted(t[st:sp], [t[st] + 0.500, t[sp - 1] - 0.500]) + st
                    for idx in range(int(f), int(e) - 33, 34):
                        lg = g[idx:idx + 33]
                        if not good[idx:idx + 34].all() or not np.all((lg >= 0.012) & (lg <= 0.100)):
                            continue
                        pw = pk[idx:idx + 34].astype(float)
                        ew = en[idx:idx + 34].astype(float)
                        vals = win_metrics(lg)
                        all_rows.append((tag, int(st), vals))
                        ma = max(abs(pw[::2].mean() - pw[1::2].mean()), abs(ew[::2].mean() - ew[1::2].mean()))
                        if ma > 0.50:
                            amp050_rows.append((tag, int(st), vals))
                        if tag not in ECHO_4:
                            other_gaps.append((tag, int(st), lg.astype(float), pw, ew))

    m_all = agg_s243c(all_rows)
    m_amp = agg_s243c(amp050_rows)

    # Independent dense-Gram 6x6 CV on OTHER_24
    rkeys = sorted({(r[0], r[1]) for r in other_gaps})
    rk_to_fold = {k: i % 5 for i, k in enumerate(rkeys)}
    n_o = len(other_gaps)
    g_o = np.asarray([r[2] for r in other_gaps], dtype=float)
    pl_o = np.asarray([r[3][:-1] for r in other_gaps], dtype=float)
    sl_o = np.asarray([r[4][:-1] for r in other_gaps], dtype=float)
    pt_o = np.asarray([r[3][1:] for r in other_gaps], dtype=float)
    st_o = np.asarray([r[4][1:] for r in other_gaps], dtype=float)
    folds = np.array([rk_to_fold[(r[0], r[1])] for r in other_gaps], dtype=int)

    hg = np.stack((g_o[:, :16], g_o[:, 17:]), axis=1)
    plc = np.stack((pl_o[:, :16] - pl_o[:, :16].mean(1, keepdims=True), pl_o[:, 17:] - pl_o[:, 17:].mean(1, keepdims=True)), axis=1)
    slc = np.stack((sl_o[:, :16] - sl_o[:, :16].mean(1, keepdims=True), sl_o[:, 17:] - sl_o[:, 17:].mean(1, keepdims=True)), axis=1)
    ptc = np.stack((pt_o[:, :16] - pt_o[:, :16].mean(1, keepdims=True), pt_o[:, 17:] - pt_o[:, 17:].mean(1, keepdims=True)), axis=1)
    stc = np.stack((st_o[:, :16] - st_o[:, :16].mean(1, keepdims=True), st_o[:, 17:] - st_o[:, 17:].mean(1, keepdims=True)), axis=1)
    hg_flat = hg.reshape(-1, 16).T
    beta_g, *_ = np.linalg.lstsq(D_LIN, hg_flat, rcond=None)
    y_ms = (1000.0 * (hg_flat - D_LIN @ beta_g).T).reshape(n_o, 2, 16)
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
            yy = y_ms[sl].ravel()
            xtx += X.T @ X
            xty += X.T @ yy
        coef = np.linalg.solve(xtx + 1e-6 * np.eye(72, dtype=float), xty)
        b1 = np.clip(np.searchsorted(e1, plc[te].ravel(), side="right"), 0, 5)
        b2 = np.clip(np.searchsorted(e2, slc[te].ravel(), side="right"), 0, 5)
        b3 = np.clip(np.searchsorted(e3, ptc[te].ravel(), side="right"), 0, 5)
        b4 = np.clip(np.searchsorted(e4, stc[te].ravel(), side="right"), 0, 5)
        pred[te] = (coef[6 * b1 + b2] + coef[36 + 6 * b3 + b4]).reshape(pred[te].shape)

    cv_rows = []
    for i in range(n_o):
        ga = g_o[i].copy()
        ga[:16] = np.maximum(ga[:16] - 0.001 * pred[i, 0], 1e-4)
        ga[17:] = np.maximum(ga[17:] - 0.001 * pred[i, 1], 1e-4)
        cv_rows.append((other_gaps[i][0], other_gaps[i][1], win_metrics(ga)))
    m_ocv = agg_s243c(cv_rows)

    # Azores CLbz
    mat = loadmat(str(args.buzz_mat), squeeze_me=True, struct_as_record=False)
    by_dive = defaultdict(lambda: defaultdict(list))
    rid = 0
    for b in mat["buzz"]:
        t = np.atleast_1d(np.asarray(b.CLbz, dtype=float)).ravel()
        dv = int(b.dive_no)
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
                by_dive[dv][rid].append(win_metrics(lg))
                any_add = True
            if any_add:
                rid += 1
    az_d = []
    for dv in sorted(by_dive):
        rm = [np.asarray(v, dtype=float).mean(axis=0) for v in by_dive[dv].values()]
        az_d.append(np.asarray(rm, dtype=float).mean(axis=0))
    m_az = np.asarray(az_d, dtype=float).mean(axis=0)

    checks = [
        ("s243c_all_lin_lag", res["s243c"]["all28_raw"]["metrics"]["lin_lag_contrast"]["mean"], float(m_all[0])),
        ("s243c_all_quad_lag", res["s243c"]["all28_raw"]["metrics"]["quad_lag_contrast"]["mean"], float(m_all[1])),
        ("s243c_all_nyq_spike", res["s243c"]["all28_raw"]["metrics"]["nyquist_spike"]["mean"], float(m_all[3])),
        ("s243c_amp050_nyq_spike", res["s243c"]["amp_gt_050_all28"]["metrics"]["nyquist_spike"]["mean"], float(m_amp[3])),
        ("s243c_other_cv_nyq_spike", res["s243c"]["other24_cv6x6"]["metrics"]["nyquist_spike"]["mean"], float(m_ocv[3])),
        ("az_clbz_quad_lag", res["azores"]["clbz"]["metrics"]["quad_lag_contrast"]["mean"], float(m_az[1])),
        ("az_clbz_s8", res["azores"]["clbz"]["metrics"]["s8"]["mean"], float(m_az[2])),
        ("az_clbz_nyq_spike", res["azores"]["clbz"]["metrics"]["nyquist_spike"]["mean"], float(m_az[3])),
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
