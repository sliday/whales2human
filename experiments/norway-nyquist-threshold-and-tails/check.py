"""Independent zero-import verifier for norway-nyquist-threshold-and-tails."""
import argparse
import bisect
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
            for r in csv.DictReader(fh):
                if r["sfromtot"] in ("NA", "NaN", "") or r["duration"] in ("NA", "NaN", "") or r["pitch_var"] in ("NA", "NaN", ""):
                    continue
                t0 = float(r["sfromtot"])
                btab[r["ind"]].append((t0, t0 + float(r["duration"]), float(r["depth_mean"])))
    starts = {}
    for tg, rows in btab.items():
        rows.sort(key=lambda x: x[0])
        starts[tg] = [x[0] for x in rows]

    x16 = np.linspace(-1.0, 1.0, 16)
    dq = np.column_stack((np.ones(16), x16, x16 * x16))
    qq = np.eye(16) - dq @ np.linalg.lstsq(dq, np.eye(16), rcond=None)[0]
    u = np.array([(-1.0) ** i for i in range(16)], dtype=float)
    ur_ = u - dq @ np.linalg.lstsq(dq, u, rcond=None)[0]
    ur_ /= math.sqrt(float(np.dot(ur_, ur_)))

    gaps, pl, sl, tags, days, rstarts, dkm, ici = [], [], [], [], [], [], [], []
    for zp in (args.sheet2, args.sheet3):
        with ZipFile(zp) as zf:
            for nm in sorted(zf.namelist()):
                tg = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", nm)[1]
                m = loadmat(io.BytesIO(zf.read(nm)), squeeze_me=True, variable_names=("sfromtot", "ppeak", "sel90", "clipped"))
                ts, pk, en, cl = (np.asarray(m[k]) for k in ("sfromtot", "ppeak", "sel90", "clipped"))
                g = np.diff(ts)
                cuts = [0] + [int(i) + 1 for i in np.flatnonzero((g <= 0) | (g > 0.200))] + [len(ts)]
                good = (cl == 0) & np.isfinite(pk) & np.isfinite(en)
                rlist = btab.get(tg, []); slist = starts.get(tg, [])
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
                        gaps.append(lg.astype(float))
                        pl.append(pk[idx:idx + 33].astype(float))
                        sl.append(en[idx:idx + 33].astype(float))
                        tags.append(tg); days.append(tg[:8]); rstarts.append(int(a))
                        dkm.append(rlist[j][2] / 1000.0); ici.append(1000.0 * float(np.median(lg)))

    gaps = np.asarray(gaps); pl = np.asarray(pl); tags = np.asarray(tags)
    days = np.asarray(days); rstarts = np.asarray(rstarts); dkm = np.asarray(dkm); ici = np.asarray(ici)
    log_ici = np.log(ici / 1000.0)

    # Nyquist raw
    logs = np.log(gaps)
    f1 = np.fft.rfft(logs[:, :16] @ qq.T, axis=1)[:, 1:]
    f2 = np.fft.rfft(logs[:, 17:] @ qq.T, axis=1)[:, 1:]
    p1 = f1.real ** 2 + f1.imag ** 2; p2 = f2.real ** 2 + f2.imag ** 2
    nyq = 0.5 * (
        15.0 * (p1[:, 7] - p1[:, 6]) / (2.0 * p1[:, :7].sum(axis=1) + p1[:, 7])
        + 15.0 * (p2[:, 7] - p2[:, 6]) / (2.0 * p2[:, :7].sum(axis=1) + p2[:, 7])
    )

    # dp_start_lms & phi_ici_ppeak
    dp = np.zeros(len(tags)); phi_p = np.zeros(len(tags))
    for sl_ in (slice(0, 16), slice(17, 33)):
        qg = logs[:, sl_] @ qq.T
        qp = pl[:, sl_] @ qq.T
        pg = qg @ ur_
        sgn = np.where(pg >= 0.0, 1.0, -1.0)
        dp += 0.5 * sgn * (pl[:, sl_][:, ::2].mean(axis=1) - pl[:, sl_][:, 1::2].mean(axis=1))
        phi_p += 0.5 * (pg / np.linalg.norm(qg, axis=1)) * ((qp @ ur_) / np.linalg.norm(qp, axis=1))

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
    u_days = sorted(set(days[w_all > 0].tolist()))

    # Direct lstsq LODO check (zero Gram-subtraction shortcut!)
    def lodo_direct(Xmat):
        se = 0.0
        for d_out in u_days:
            tr_idx = np.flatnonzero((w_all > 0) & (days != d_out))
            te_idx = np.flatnonzero((w_all > 0) & (days == d_out))
            yc_tr = nyq[tr_idx].copy(); Xc_tr = Xmat[tr_idx].copy()
            for d in u_days:
                if d == d_out: continue
                m = days[tr_idx] == d
                wd = w_all[tr_idx[m]] / w_all[tr_idx[m]].sum()
                yc_tr[m] -= float(np.dot(wd, yc_tr[m]))
                Xc_tr[m] -= wd @ Xc_tr[m]
            sw = np.sqrt(w_all[tr_idx])
            beta = np.linalg.lstsq(Xc_tr * sw[:, None], yc_tr * sw, rcond=None)[0]
            wte = w_all[te_idx] / w_all[te_idx].sum()
            yc_te = nyq[te_idx] - float(np.dot(wte, nyq[te_idx]))
            Xc_te = Xmat[te_idx] - (wte @ Xmat[te_idx])[None, :]
            res = yc_te - Xc_te @ beta
            se += float(np.dot(w_all[te_idx], res * res))
        return se / float(w_all.sum())

    diffs = []
    diffs.append(abs(lodo_direct(log_ici[:, None]) - ref["lodo_nyq_with_ici"]["m0_mse"]))
    diffs.append(abs(lodo_direct(np.column_stack((log_ici, dkm))) - ref["lodo_nyq_with_ici"]["m1_linear"]["mse"]))
    best_k = ref["lodo_nyq_with_ici"]["best_step_40_60"]
    c_best = float(best_k)
    diffs.append(abs(lodo_direct(np.column_stack((log_ici, (dkm >= c_best).astype(float)))) - ref["lodo_nyq_with_ici"]["m2_steps"][best_k]["mse"]))
    diffs.append(abs(lodo_direct(np.column_stack((log_ici, dkm, (dkm >= 0.50).astype(float)))) - ref["lodo_nyq_with_ici"]["m3_lin_step_050"]["mse"]))

    # Tail mean/median checks for OTHER_24 lt_18ms and ge_32ms
    m_oth = ~np.isin(tags, list(ECHO_4))
    for bn, lo, hi in (("lt_18ms", -math.inf, 18.0), ("ge_32ms", 32.0, math.inf)):
        bm = m_oth & (nyq > 1.0) & (ici >= lo) & (ici < hi)
        wb = weights_for(bm)
        ok = (wb > 0) & np.isfinite(dp) & np.isfinite(phi_p)
        wn = wb[ok] / wb[ok].sum()
        diffs.append(abs(float(np.dot(wn, dp[ok])) - ref["tails_hi_nyq"]["OTHER_24"][bn]["dp_mean"]))
        diffs.append(abs(float(np.dot(wn, (phi_p[ok] < 0).astype(float))) - ref["tails_hi_nyq"]["OTHER_24"][bn]["frac_echo_pol"]))

    assert len(tags) == ref["n_windows"]
    mx = max(diffs)
    print(f"CHECKED {len(diffs)} quantities | MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-12


if __name__ == "__main__":
    main()
