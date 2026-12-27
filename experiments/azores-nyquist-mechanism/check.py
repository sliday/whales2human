"""Independent verifier for Azores sw17_196a Nyquist & S2 mechanism test.
Zero imports from score.py; uses np.linalg.lstsq, explicit cosine/sine DFT sums, and scalar loops.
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
D_QUAD = np.column_stack((np.ones(16), X16, X16 * X16))
IDX16 = np.arange(16, dtype=float)
COS_M = np.cos(2.0 * np.pi * np.outer(np.arange(1, 9), IDX16) / 16.0)
SIN_M = np.sin(2.0 * np.pi * np.outer(np.arange(1, 9), IDX16) / 16.0)


def dft_spec(r):
    re_p = COS_M @ r
    im_p = -SIN_M @ r
    pw = re_p * re_p + im_p * im_p
    den = float(2.0 * pw[:7].sum() + pw[7])
    return (15.0 * pw / den) if den > 1e-20 else np.zeros(8, dtype=float)


def nyq_spike(g):
    lg = np.log(g)
    h1, h2 = lg[:16], lg[17:]
    b1, *_ = np.linalg.lstsq(D_QUAD, h1, rcond=None)
    b2, *_ = np.linalg.lstsq(D_QUAD, h2, rcond=None)
    s = 0.5 * (dft_spec(h1 - D_QUAD @ b1) + dft_spec(h2 - D_QUAD @ b2))
    return float(s[7] - s[6])


def weighted_slope(rows, within):
    # rows: list of (cl, run, x, y)
    by_cl = defaultdict(lambda: defaultdict(list))
    for c, r, x, y in rows:
        if np.isfinite(x) and np.isfinite(y):
            by_cl[c][r].append((x, y))
    n_cl = len(by_cl)
    pts = []
    for c, rmap in by_cl.items():
        n_r = len(rmap)
        for r, vals in rmap.items():
            ww = 1.0 / (n_cl * n_r * len(vals))
            for x, y in vals:
                pts.append((c, ww, x, y))
    if within:
        cm = {}
        for c in by_cl:
            sub = [p for p in pts if p[0] == c]
            sw = sum(p[1] for p in sub)
            cm[c] = (sum(p[1] * p[2] for p in sub) / sw, sum(p[1] * p[3] for p in sub) / sw)
        sxx = sum(p[1] * (p[2] - cm[p[0]][0]) ** 2 for p in pts)
        sxy = sum(p[1] * (p[2] - cm[p[0]][0]) * (p[3] - cm[p[0]][1]) for p in pts)
    else:
        xm = sum(p[1] * p[2] for p in pts)
        ym = sum(p[1] * p[3] for p in pts)
        sxx = sum(p[1] * (p[2] - xm) ** 2 for p in pts)
        sxy = sum(p[1] * (p[2] - xm) * (p[3] - ym) for p in pts)
    return float(sxy / sxx)


def group_diff(rows, pred_a, pred_b):
    ca, cb = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))
    for rec in rows:
        c, r, y = rec[0], rec[1], rec[2]
        if pred_a(rec):
            ca[c][r].append(y)
        if pred_b(rec):
            cb[c][r].append(y)
    ma = float(np.mean([np.mean([np.mean(v) for v in rm.values()]) for rm in ca.values()]))
    mb = float(np.mean([np.mean([np.mean(v) for v in rm.values()]) for rm in cb.values()]))
    return ma - mb


def load_az(buzz_mat, dive_mat, field):
    buzzes = loadmat(str(buzz_mat), squeeze_me=True, struct_as_record=False)["buzz"]
    dives = loadmat(str(dive_mat), squeeze_me=True, struct_as_record=False)["diving"]
    rows = []
    rid = 0
    for b in buzzes:
        t = np.atleast_1d(np.asarray(getattr(b, field), dtype=float)).ravel()
        ref = np.sort(np.atleast_1d(np.asarray(b.CLbz, dtype=float)).ravel())
        dv = int(b.dive_no)
        bd = float(b.bottom_dist)
        d = dives[dv - 1]
        ds, fs = float(d.dive_start), float(d.depth_fs)
        pt = np.asarray(d.pitch_data, dtype=float)
        if len(t) < 73:
            continue
        g = np.diff(t)
        cuts = np.r_[0, np.flatnonzero((g <= 0) | (g > 0.200)) + 1, len(t)]
        for st, sp in zip(cuts[:-1], cuts[1:]):
            if sp - st < 73 or t[sp - 1] - t[st] < 3.0:
                continue
            r0, span = float(t[st]), float(t[sp - 1] - t[st])
            f, e = np.searchsorted(t[st:sp], [r0 + 0.500, t[sp - 1] - 0.500]) + st
            any_add = False
            for idx in range(int(f), int(e) - 33, 34):
                lg = g[idx:idx + 33]
                if not np.all((lg >= 0.012) & (lg <= 0.100)):
                    continue
                wt = t[idx:idx + 34]
                ex = int(any(np.min(np.abs(ref - x)) > 0.002 for x in wt)) if field == "CLbz60" else 0
                i0 = max(0, int(np.floor((wt[0] - ds) * fs)))
                i1 = min(len(pt), int(np.ceil((wt[-1] - ds) * fs)) + 1)
                lpr = float(np.log(np.mean(np.abs(np.diff(pt[i0:i1]))) * fs + 1e-4)) if (i1 - i0 >= 3 and np.all(np.isfinite(pt[i0:i1]))) else float("nan")
                lb = float(np.log(bd)) if (np.isfinite(bd) and bd > 0) else float("nan")
                u = float((0.5 * (wt[0] + wt[-1]) - r0) / span)
                rows.append((dv, rid, nyq_spike(lg), ex, lb, float(np.log(np.median(lg))), lpr, u))
                any_add = True
            if any_add:
                rid += 1
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--buzz-mat", type=Path, required=True)
    parser.add_argument("--dive-mat", type=Path, required=True)
    parser.add_argument("--sheet2", type=Path, required=True)
    parser.add_argument("--sheet3", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    args = parser.parse_args()
    res = json.loads(args.results.read_text(encoding="utf-8"))

    r_clbz = load_az(args.buzz_mat, args.dive_mat, "CLbz")
    r_60 = load_az(args.buzz_mat, args.dive_mat, "CLbz60")
    extra_frac = float(np.mean([r[3] for r in r_60]))
    extra_diff = group_diff(r_60, lambda r: r[3] == 1, lambda r: r[3] == 0)
    bdist_beta = weighted_slope([(r[0], r[1], r[4], r[2]) for r in r_60], within=False)
    ici_beta = weighted_slope([(r[0], r[1], r[5], r[2]) for r in r_60], within=True)
    pitch_beta = weighted_slope([(r[0], r[1], r[6], r[2]) for r in r_60], within=True)
    u_diff = group_diff(r_60, lambda r: r[7] >= 2.0 / 3.0, lambda r: r[7] < 1.0 / 3.0)

    # S243C OTHER_24 within-day log_ici slope
    by_day = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    rid = 0
    for p in (args.sheet2, args.sheet3):
        with ZipFile(p) as zf:
            for name in sorted(zf.namelist()):
                tag = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)[1]
                if tag in ECHO_4:
                    continue
                day = tag[:8]
                mat = loadmat(io.BytesIO(zf.read(name)), squeeze_me=True, variable_names=("sfromtot", "ppeak", "sel90", "clipped"))
                t, pk, en, cl = (np.asarray(mat[k]) for k in ("sfromtot", "ppeak", "sel90", "clipped"))
                g = np.diff(t)
                cuts = np.r_[0, np.flatnonzero((g <= 0) | (g > 0.200)) + 1, len(t)]
                good = (cl == 0) & np.isfinite(pk) & np.isfinite(en)
                for st, sp in zip(cuts[:-1], cuts[1:]):
                    if sp - st < 73 or t[sp - 1] - t[st] < 3.0:
                        continue
                    f, e = np.searchsorted(t[st:sp], [t[st] + 0.500, t[sp - 1] - 0.500]) + st
                    any_add = False
                    for idx in range(int(f), int(e) - 33, 34):
                        lg = g[idx:idx + 33]
                        if not good[idx:idx + 34].all() or not np.all((lg >= 0.012) & (lg <= 0.100)):
                            continue
                        by_day[day][tag][rid].append((float(np.log(np.median(lg))), nyq_spike(lg)))
                        any_add = True
                    if any_add:
                        rid += 1
    pts = []
    n_d = len(by_day)
    for d, tmap in by_day.items():
        n_t = len(tmap)
        for tg, rmap in tmap.items():
            n_r = len(rmap)
            for rr, vals in rmap.items():
                ww = 1.0 / (n_d * n_t * n_r * len(vals))
                for x, y in vals:
                    pts.append((d, ww, x, y))
    cm = {}
    for d in by_day:
        sub = [p for p in pts if p[0] == d]
        sw = sum(p[1] for p in sub)
        cm[d] = (sum(p[1] * p[2] for p in sub) / sw, sum(p[1] * p[3] for p in sub) / sw)
    s_ici_beta = float(
        sum(p[1] * (p[2] - cm[p[0]][0]) * (p[3] - cm[p[0]][1]) for p in pts)
        / sum(p[1] * (p[2] - cm[p[0]][0]) ** 2 for p in pts)
    )

    checks = [
        ("clbz_nwin", float(res["azores_clbz"]["n_windows"]), float(len(r_clbz))),
        ("clbz60_nwin", float(res["azores_clbz60"]["n_windows"]), float(len(r_60))),
        ("clbz60_extra_frac", res["azores_clbz60"]["extra_frac"], extra_frac),
        ("clbz60_extra_diff_nyq", res["azores_clbz60"]["extra_diff_nyquist_spike"]["diff"], extra_diff),
        ("clbz60_bdist_beta", res["azores_clbz60"]["slopes_nyquist_spike"]["log_bdist_between"]["beta"], bdist_beta),
        ("clbz60_ici_beta", res["azores_clbz60"]["slopes_nyquist_spike"]["log_ici_within"]["beta"], ici_beta),
        ("clbz60_pitch_beta", res["azores_clbz60"]["slopes_nyquist_spike"]["log_pitch_rate_within"]["beta"], pitch_beta),
        ("clbz60_u_diff_nyq", res["azores_clbz60"]["u_phase_nyq_diff_late_minus_early"]["diff"], u_diff),
        ("s243c_other_ici_beta", res["s243c_other24"]["slopes_nyquist_spike"]["log_ici_within_day"]["beta"], s_ici_beta),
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
