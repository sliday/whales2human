"""Independent verifier for Norway vs Azores T-2513 lag-contrast decomposition.
Zero imports from score.py; uses np.linalg.lstsq, explicit dense 72-col Gram matrix, and scalar loops.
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
X_DES = np.column_stack((np.ones(16), np.arange(16, dtype=float)))
P_VEC = np.array([1.0 if i % 2 == 0 else -1.0 for i in range(16)])
C_VEC = np.array([1.0, -4.0, 6.0, -4.0, 1.0]) / 16.0
QS = np.array([1, 2, 3, 4, 5], dtype=float) / 6.0


def win_stats(g):
    logs = np.log(g)
    h1 = logs[:16]
    h2 = logs[17:]
    b1, *_ = np.linalg.lstsq(X_DES, h1, rcond=None)
    b2, *_ = np.linalg.lstsq(X_DES, h2, rcond=None)
    r1 = h1 - X_DES @ b1
    r2 = h2 - X_DES @ b2
    d1 = float(np.dot(P_VEC, r1) / 8.0)
    d2 = float(-np.dot(P_VEC, r2) / 8.0)
    s1 = 0 if abs(d1) <= 0.005 else (1 if d1 > 0 else -1)
    s2 = 0 if abs(d2) <= 0.005 else (1 if d2 > 0 else -1)
    v1 = float(np.mean(r1 * r1))
    v2 = float(np.mean(r2 * r2))
    xprod = (d1 * d2) / (4.0 * np.sqrt(v1 * v2)) if (v1 > 1e-20 and v2 > 1e-20) else 0.0
    rk = []
    for k in range(2, 7):
        a1 = float(np.mean(r1[:-k] * r1[k:]) / v1) if v1 > 1e-20 else 0.0
        a2 = float(np.mean(r2[:-k] * r2[k:]) / v2) if v2 > 1e-20 else 0.0
        rk.append(0.5 * (a1 + a2))
    lc = float(np.dot(C_VEC, rk))
    return float(s1 * s2), float(xprod), lc


def agg_s243c(rows, min_r=10, min_w=20):
    by_run = defaultdict(list)
    for tag, start, vals in rows:
        by_run[(tag, start)].append(vals)
    by_day = defaultdict(list)
    for k in sorted(by_run):
        by_day[k[0][:8]].append(k)
    days = [d for d in sorted(by_day) if len(by_day[d]) >= min_r and sum(len(by_run[k]) for k in by_day[d]) >= min_w]
    d_prim, d_xprod, d_lag = [], [], []
    n_w = 0
    for d in days:
        keys = by_day[d]
        tags = {k[0] for k in keys}
        pt = {t: sum(1 for k in keys if k[0] == t) for t in tags}
        sp, sx, sl = 0.0, 0.0, 0.0
        for k in keys:
            arr = np.asarray(by_run[k], dtype=float)
            w = 1.0 / (len(tags) * pt[k[0]])
            sp += float(arr[:, 0].mean()) * w
            sx += float(arr[:, 1].mean()) * w
            sl += float(arr[:, 2].mean()) * w
            n_w += len(arr)
        d_prim.append(sp)
        d_xprod.append(sx)
        d_lag.append(sl)
    return n_w, float(np.mean(d_prim)), float(np.mean(d_xprod)), float(np.mean(d_lag))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sheet2", type=Path, required=True)
    parser.add_argument("--sheet3", type=Path, required=True)
    parser.add_argument("--buzz-mat", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    args = parser.parse_args()
    res = json.loads(args.results.read_text(encoding="utf-8"))

    all_rows, flat_rows, other_gaps = [], [], []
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
                        if not good[idx:idx + 34].all():
                            continue
                        if not np.all((lg >= 0.012) & (lg <= 0.100)):
                            continue
                        pw = pk[idx:idx + 34].astype(float)
                        ew = en[idx:idx + 34].astype(float)
                        vals = win_stats(lg)
                        all_rows.append((tag, int(st), vals))
                        ma = max(abs(pw[::2].mean() - pw[1::2].mean()), abs(ew[::2].mean() - ew[1::2].mean()))
                        if ma <= 0.15:
                            flat_rows.append((tag, int(st), vals))
                        if tag not in ECHO_4:
                            other_gaps.append((tag, int(st), lg.astype(float), pw, ew))

    _, s_all_prim, _, s_all_lag = agg_s243c(all_rows)
    s_flat_nwin, s_flat_prim, s_flat_xprod, s_flat_lag = agg_s243c(flat_rows)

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

    # Half-wise centering & linear detrending via lstsq
    hg = np.stack((g_o[:, :16], g_o[:, 17:]), axis=1)
    plc = np.stack((pl_o[:, :16] - pl_o[:, :16].mean(1, keepdims=True), pl_o[:, 17:] - pl_o[:, 17:].mean(1, keepdims=True)), axis=1)
    slc = np.stack((sl_o[:, :16] - sl_o[:, :16].mean(1, keepdims=True), sl_o[:, 17:] - sl_o[:, 17:].mean(1, keepdims=True)), axis=1)
    ptc = np.stack((pt_o[:, :16] - pt_o[:, :16].mean(1, keepdims=True), pt_o[:, 17:] - pt_o[:, 17:].mean(1, keepdims=True)), axis=1)
    stc = np.stack((st_o[:, :16] - st_o[:, :16].mean(1, keepdims=True), st_o[:, 17:] - st_o[:, 17:].mean(1, keepdims=True)), axis=1)
    # Solve (16, N*2) via lstsq
    hg_flat = hg.reshape(-1, 16).T
    beta_g, *_ = np.linalg.lstsq(X_DES, hg_flat, rcond=None)
    y_ms = (1000.0 * (hg_flat - X_DES @ beta_g).T).reshape(n_o, 2, 16)

    pred = np.zeros_like(y_ms)
    for fold in range(5):
        te = folds == fold
        tr = ~te
        e1 = np.quantile(plc[tr].ravel(), QS)
        e2 = np.quantile(slc[tr].ravel(), QS)
        e3 = np.quantile(ptc[tr].ravel(), QS)
        e4 = np.quantile(stc[tr].ravel(), QS)
        # Dense accumulation in chunks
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
        cv_rows.append((other_gaps[i][0], other_gaps[i][1], win_stats(ga)))
    _, _, _, s_cv_other_lag = agg_s243c(cv_rows)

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
                by_dive[dv][rid].append(win_stats(lg))
                any_add = True
            if any_add:
                rid += 1
    az_xp, az_lc = [], []
    for dv in sorted(by_dive):
        rm = [np.asarray(vals, dtype=float).mean(axis=0) for vals in by_dive[dv].values()]
        arr = np.asarray(rm, dtype=float)
        az_xp.append(float(arr[:, 1].mean()))
        az_lc.append(float(arr[:, 2].mean()))

    checks = [
        ("s243c_all_primary", res["s243c"]["all28_raw"]["metrics"]["primary"]["mean"], s_all_prim),
        ("s243c_all_lag", res["s243c"]["all28_raw"]["metrics"]["lag_contrast"]["mean"], s_all_lag),
        ("s243c_flat_nwin", float(res["s243c"]["dose_all28"]["flat_015"]["n_windows"]), float(s_flat_nwin)),
        ("s243c_flat_primary", res["s243c"]["dose_all28"]["flat_015"]["metrics"]["primary"]["mean"], s_flat_prim),
        ("s243c_flat_lag", res["s243c"]["dose_all28"]["flat_015"]["metrics"]["lag_contrast"]["mean"], s_flat_lag),
        ("s243c_flat_cross_prod", res["s243c"]["dose_all28"]["flat_015"]["metrics"]["cross_half_prod"]["mean"], s_flat_xprod),
        ("s243c_cv_other24_lag", res["s243c"]["other24_cv6x6"]["metrics"]["lag_contrast"]["mean"], s_cv_other_lag),
        ("az_clbz_lag", res["azores"]["clbz"]["metrics"]["lag_contrast"]["mean"], float(np.mean(az_lc))),
        ("az_clbz_cross_prod", res["azores"]["clbz"]["metrics"]["cross_half_prod"]["mean"], float(np.mean(az_xp))),
    ]
    max_diff = 0.0
    for name, a, b in checks:
        d = abs(a - b)
        max_diff = max(max_diff, d)
        print(f"CHECK {name:24s}: score={a:+.12f} check={b:+.12f} diff={d:.3e}")
    print(f"MAX ABS DIFF: {max_diff:.3e}")
    if max_diff >= 1e-9:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
