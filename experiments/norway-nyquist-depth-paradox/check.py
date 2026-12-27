"""Independent zero-import verifier for norway-nyquist-depth-paradox."""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

for _v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np
from scipy.io import loadmat

S101B_SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
S243C_SHAS = (
    "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
)
ECHO_4 = frozenset(("sw09_142a", "sw09_153a", "sw09_160a", "sw16_136a"))


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def dft_spec_explicit(r16: np.ndarray) -> np.ndarray:
    """Explicit cosine/sine DFT power spectrum normalized to sum 2*p[1..7]+p[8] == 15."""
    n = np.arange(16, dtype=float)
    p = np.zeros(8, dtype=float)
    for k in range(1, 9):
        ang = 2.0 * math.pi * k * n / 16.0
        re_s = float(np.dot(r16, np.cos(ang)))
        im_s = float(np.dot(r16, np.sin(ang)))
        p[k - 1] = re_s * re_s + im_s * im_s
    den = 2.0 * float(np.sum(p[:7])) + float(p[7])
    return 15.0 * p / den if den > 1e-20 else np.zeros(8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet1", type=Path, required=True)
    ap.add_argument("--sheet2", type=Path, required=True)
    ap.add_argument("--sheet3", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    assert sha(args.sheet1) == S101B_SHA
    assert sha(args.sheet2) == S243C_SHAS[0]
    assert sha(args.sheet3) == S243C_SHAS[1]

    btab = defaultdict(list)
    with ZipFile(args.sheet1) as zf:
        with io.TextIOWrapper(zf.open("IsojunnoMiller_2018_btab.csv"), encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["sfromtot"] in ("NA", "NaN", "") or row["duration"] in ("NA", "NaN", "") or row["pitch_var"] in ("NA", "NaN", ""):
                    continue
                t0 = float(row["sfromtot"])
                hv = float("nan") if row["head_var"] in ("NA", "NaN", "") else float(row["head_var"])
                btab[row["ind"]].append((t0, t0 + float(row["duration"]), float(row["pitch_var"]), float(row["odba_rms"]), float(row["depth_mean"]), hv))
    starts = {}
    for tg, rows in btab.items():
        rows.sort(key=lambda r: r[0])
        starts[tg] = [r[0] for r in rows]

    import bisect
    x16 = np.linspace(-1.0, 1.0, 16)
    d_lin = np.column_stack((np.ones(16), x16))
    d_quad = np.column_stack((np.ones(16), x16, x16 * x16))
    qlin = np.eye(16) - d_lin @ np.linalg.lstsq(d_lin, np.eye(16), rcond=None)[0]
    qquad = np.eye(16) - d_quad @ np.linalg.lstsq(d_quad, np.eye(16), rcond=None)[0]
    u = np.array([(-1.0) ** i for i in range(16)], dtype=float)
    uq = np.linalg.lstsq(d_quad, u, rcond=None)[0]
    u_res = u - d_quad @ uq
    u_res /= math.sqrt(float(np.dot(u_res, u_res)))

    gaps, pl, sl, pt, st, tags, days, rstarts, mamp, X7 = [], [], [], [], [], [], [], [], [], []
    for zp in (args.sheet2, args.sheet3):
        with ZipFile(zp) as zf:
            for nm in sorted(zf.namelist()):
                tg = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", nm)[1]
                m = loadmat(io.BytesIO(zf.read(nm)), squeeze_me=True, variable_names=("sfromtot", "ppeak", "sel90", "clipped"))
                ts, pk, en, cl = (np.asarray(m[k]) for k in ("sfromtot", "ppeak", "sel90", "clipped"))
                g = np.diff(ts)
                cuts = [0] + [int(i) + 1 for i in np.flatnonzero((g <= 0) | (g > 0.200))] + [len(ts)]
                good = (cl == 0) & np.isfinite(pk) & np.isfinite(en)
                rlist = btab.get(tg, [])
                slist = starts.get(tg, [])
                for a, b in zip(cuts[:-1], cuts[1:]):
                    if b - a < 73 or ts[b - 1] - ts[a] < 3.0:
                        continue
                    f = bisect.bisect_left(ts[a:b], ts[a] + 0.5) + a
                    e = bisect.bisect_left(ts[a:b], ts[b - 1] - 0.5) + a
                    for idx in range(f, e - 33, 34):
                        lg = g[idx:idx + 33]
                        if not good[idx:idx + 34].all() or not np.all((lg >= 0.012) & (lg <= 0.100)):
                            continue
                        tm = 0.5 * float(ts[idx] + ts[idx + 33])
                        if not slist:
                            continue
                        j = bisect.bisect_right(slist, tm) - 1
                        if not (j >= 0 and rlist[j][0] <= tm <= rlist[j][1]):
                            continue
                        pw = pk[idx:idx + 34].astype(float)
                        ew = en[idx:idx + 34].astype(float)
                        lhv = math.log(rlist[j][5] + 1e-4) if math.isfinite(rlist[j][5]) else float("nan")
                        gaps.append(lg.astype(float))
                        pl.append(pw[:-1]); sl.append(ew[:-1]); pt.append(pw[1:]); st.append(ew[1:])
                        tags.append(tg); days.append(tg[:8]); rstarts.append(int(a))
                        mamp.append(max(abs(float(pw[::2].mean() - pw[1::2].mean())), abs(float(ew[::2].mean() - ew[1::2].mean()))))
                        X7.append((
                            rlist[j][4] / 1000.0,
                            math.log(float(np.median(lg))),
                            (float(np.median(pw)) - 160.0) / 10.0,
                            float(np.median(ew - pw)) / 10.0,
                            math.log(rlist[j][2] + 1e-4),
                            lhv,
                            math.log(rlist[j][3]),
                        ))

    gaps = np.asarray(gaps); pl = np.asarray(pl); sl = np.asarray(sl); pt = np.asarray(pt); st = np.asarray(st)
    tags = np.asarray(tags); days = np.asarray(days); rstarts = np.asarray(rstarts); mamp = np.asarray(mamp); X7 = np.asarray(X7)

    # Explicit DFT check on first 50 windows, vectorized elsewhere
    def qspec(gm):
        logs = np.log(gm)
        q1 = logs[:, :16] @ qquad.T
        q2 = logs[:, 17:] @ qquad.T
        f1 = np.fft.rfft(q1, axis=1)[:, 1:]
        f2 = np.fft.rfft(q2, axis=1)[:, 1:]
        p1 = f1.real ** 2 + f1.imag ** 2
        p2 = f2.real ** 2 + f2.imag ** 2
        s1 = 15.0 * p1 / (2.0 * p1[:, :7].sum(axis=1) + p1[:, 7])[:, None]
        s2 = 15.0 * p2 / (2.0 * p2[:, :7].sum(axis=1) + p2[:, 7])[:, None]
        return 0.5 * ((s1[:, 7] - s1[:, 6]) + (s2[:, 7] - s2[:, 6]))

    nyq_raw = qspec(gaps)
    diffs = []
    # 1. Explicit DFT check on first 5 windows
    for i in range(5):
        s_e = 0.5 * (dft_spec_explicit(qquad @ np.log(gaps[i, :16])) + dft_spec_explicit(qquad @ np.log(gaps[i, 17:])))
        diffs.append(abs((s_e[7] - s_e[6]) - nyq_raw[i]))

    # 2. Dense 72-col Gram matrix cv6x6
    qs = np.array([1, 2, 3, 4, 5], dtype=float) / 6.0
    h_g = np.stack((gaps[:, :16], gaps[:, 17:]), axis=1)
    h_pl = np.stack((pl[:, :16], pl[:, 17:]), axis=1); h_sl = np.stack((sl[:, :16], sl[:, 17:]), axis=1)
    h_pt = np.stack((pt[:, :16], pt[:, 17:]), axis=1); h_st = np.stack((st[:, :16], st[:, 17:]), axis=1)
    plc = h_pl - h_pl.mean(axis=2, keepdims=True); slc = h_sl - h_sl.mean(axis=2, keepdims=True)
    ptc = h_pt - h_pt.mean(axis=2, keepdims=True); stc = h_st - h_st.mean(axis=2, keepdims=True)
    y_ms = 1000.0 * np.einsum("ij,wnj->wni", qlin, h_g)
    ur = sorted({(str(tags[i]), int(rstarts[i])) for i in range(len(tags))})
    rm = {k: i % 5 for i, k in enumerate(ur)}
    folds = np.array([rm[(str(tags[i]), int(rstarts[i]))] for i in range(len(tags))])
    pred = np.zeros_like(y_ms)
    for fd in range(5):
        te = folds == fd; tr = ~te
        epl = np.quantile(plc[tr].ravel(), qs); esl = np.quantile(slc[tr].ravel(), qs)
        ept = np.quantile(ptc[tr].ravel(), qs); est = np.quantile(stc[tr].ravel(), qs)
        ltr = 6 * np.clip(np.searchsorted(epl, plc[tr].ravel(), side="right"), 0, 5) + np.clip(np.searchsorted(esl, slc[tr].ravel(), side="right"), 0, 5)
        ttr = 36 + 6 * np.clip(np.searchsorted(ept, ptc[tr].ravel(), side="right"), 0, 5) + np.clip(np.searchsorted(est, stc[tr].ravel(), side="right"), 0, 5)
        yt = y_ms[tr].ravel()
        G = np.zeros((72, 72)); rhs = np.zeros(72)
        np.add.at(G, (ltr, ltr), 1.0); np.add.at(G, (ttr, ttr), 1.0)
        np.add.at(G, (ltr, ttr), 1.0); np.add.at(G, (ttr, ltr), 1.0)
        np.add.at(rhs, ltr, yt); np.add.at(rhs, ttr, yt)
        beta = np.linalg.solve(G + 1e-6 * np.eye(72), rhs)
        lte = 6 * np.clip(np.searchsorted(epl, plc[te].ravel(), side="right"), 0, 5) + np.clip(np.searchsorted(esl, slc[te].ravel(), side="right"), 0, 5)
        tte = 36 + 6 * np.clip(np.searchsorted(ept, ptc[te].ravel(), side="right"), 0, 5) + np.clip(np.searchsorted(est, stc[te].ravel(), side="right"), 0, 5)
        pred[te] = (beta[lte] + beta[tte]).reshape(pred[te].shape)
    adj = gaps.copy()
    adj[:, :16] = np.maximum(h_g[:, 0, :] - 0.001 * pred[:, 0, :], 1e-4)
    adj[:, 17:] = np.maximum(h_g[:, 1, :] - 0.001 * pred[:, 1, :], 1e-4)
    nyq_cv = qspec(adj)

    # 3. Direct phasor & t_short / t_long
    phi_p = np.zeros(len(tags)); phi_s = np.zeros(len(tags)); phi_d = np.zeros(len(tags))
    t_s = np.zeros(len(tags)); t_l = np.zeros(len(tags))
    for sl_ in (slice(0, 16), slice(17, 33)):
        qg = np.log(gaps[:, sl_]) @ qquad.T
        qp = pl[:, sl_] @ qquad.T
        qs_ = sl[:, sl_] @ qquad.T
        qd = (sl[:, sl_] - pl[:, sl_]) @ qquad.T
        pg = qg @ u_res
        cg = pg / np.linalg.norm(qg, axis=1)
        cp = (qp @ u_res) / np.linalg.norm(qp, axis=1)
        cs = (qs_ @ u_res) / np.linalg.norm(qs_, axis=1)
        cd = (qd @ u_res) / np.linalg.norm(qd, axis=1)
        phi_p += 0.5 * cg * cp
        phi_s += 0.5 * cg * cs
        phi_d += 0.5 * cg * cd
        sgn = np.where(pg >= 0.0, 1.0, -1.0)
        me = 1000.0 * np.median(gaps[:, sl_][:, ::2], axis=1)
        mo = 1000.0 * np.median(gaps[:, sl_][:, 1::2], axis=1)
        t_l += 0.5 * np.where(sgn > 0, me, mo)
        t_s += 0.5 * np.where(sgn > 0, mo, me)

    # 4. Pair A check
    def check_pair_a(arr, name):
        by_t = defaultdict(lambda: ([], []))
        for i in range(len(tags)):
            if not math.isfinite(arr[i]):
                continue
            d = X7[i, 0]
            if d < 0.45:
                by_t[str(tags[i])][0].append(i)
            elif d > 0.55:
                by_t[str(tags[i])][1].append(i)
        ds_ = []
        for tg in sorted(by_t):
            a, b = by_t[tg]
            if len(a) >= 10 and len(b) >= 10:
                ma = defaultdict(list); mb = defaultdict(list)
                for i in a: ma[int(rstarts[i])].append(arr[i])
                for i in b: mb[int(rstarts[i])].append(arr[i])
                ds_.append(float(np.mean([np.mean(v) for v in mb.values()])) - float(np.mean([np.mean(v) for v in ma.values()])))
        diffs.append(abs(float(np.mean(ds_)) - ref["pair_a_500m_all28"][name]["mean_diff"]))

    for arr, nm in ((nyq_raw, "nyq_raw"), (nyq_cv, "nyq_cv6x6"), (mamp, "m_amp"), (phi_p, "phi_ici_ppeak"), (phi_s, "phi_ici_sel90"), (phi_d, "phi_ici_dur")):
        check_pair_a(arr, nm)

    # 5. Day-weighted OLS7 (depth_km, log_ici) via np.linalg.lstsq
    def weights_for(mask):
        bd = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        for i in np.flatnonzero(mask):
            bd[str(days[i])][str(tags[i])][int(rstarts[i])].append(i)
        vd = sorted(d for d in bd if sum(len(t) for t in bd[d].values()) >= 10 and sum(len(ii) for t in bd[d].values() for ii in t.values()) >= 20)
        w = np.zeros(len(tags))
        for d in vd:
            for tg, rm_ in bd[d].items():
                for rs, ii in rm_.items():
                    ww = 1.0 / (len(vd) * len(bd[d]) * len(rm_) * len(ii))
                    for i in ii:
                        w[i] = ww
        return w

    w_all = weights_for(np.ones(len(tags), dtype=bool))
    ok = np.all(np.isfinite(X7), axis=1) & (w_all > 0)
    idx = np.flatnonzero(ok)
    w = w_all[idx] / w_all[idx].sum()
    dd = days[idx]; XX = X7[idx]; yy = nyq_raw[idx]
    Xc = XX.copy(); yc = yy.copy()
    for d in sorted(set(dd.tolist())):
        m = dd == d
        wd = w[m] / w[m].sum()
        Xc[m] -= wd @ XX[m]
        yc[m] -= float(np.dot(wd, yy[m]))
    sw = np.sqrt(w)
    b7 = np.linalg.lstsq(Xc * sw[:, None], yc * sw, rcond=None)[0]
    diffs.append(abs(float(b7[0]) - ref["ols7_all28"]["nyq_raw"]["coefs"]["depth_km"]["beta"]))
    diffs.append(abs(float(b7[1]) - ref["ols7_all28"]["nyq_raw"]["coefs"]["log_ici"]["beta"]))

    # 6. Scaling slope check
    w_hi = weights_for(nyq_raw > 1.0)
    ok_h = w_hi > 0
    wh = w_hi[ok_h] / w_hi[ok_h].sum()
    dh = days[ok_h]
    xh = np.log(t_l[ok_h]).copy(); yh = np.log(t_s[ok_h]).copy()
    for d in sorted(set(dh.tolist())):
        m = dh == d
        wd = wh[m] / wh[m].sum()
        xh[m] -= float(np.dot(wd, xh[m]))
        yh[m] -= float(np.dot(wd, yh[m]))
    bs = float(np.dot(wh, xh * yh) / np.dot(wh, xh * xh))
    diffs.append(abs(bs - ref["scaling_hi_nyq"]["ALL_28_hi_nyq"]["beta"]))

    # 7. Exact window count
    assert len(tags) == ref["n_windows"], f"{len(tags)} != {ref['n_windows']}"
    max_diff = max(diffs)
    print(f"CHECKED {len(diffs)} quantities | MAX ABS DIFF: {max_diff:.3e}")
    assert max_diff < 1e-12, f"Tolerance exceeded: {max_diff}"


if __name__ == "__main__":
    main()
