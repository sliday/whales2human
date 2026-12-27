"""Independent zero-import verifier for azores-nyquist-causal-order."""
import argparse
import hashlib
import json
import math
import os
from collections import defaultdict
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np
from scipy.io import loadmat

BUZZ_SHA = "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2"
DIVE_SHA = "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"
ECHO_SHA = "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def dft_nyq(r16: np.ndarray) -> float:
    n = np.arange(16, dtype=float)
    p = []
    for k in range(1, 9):
        ang = 2.0 * math.pi * k * n / 16.0
        re_s = float(np.dot(r16, np.cos(ang)))
        im_s = float(np.dot(r16, np.sin(ang)))
        p.append(re_s * re_s + im_s * im_s)
    den = 2.0 * sum(p[:7]) + p[7]
    return 15.0 * (p[7] - p[6]) / den if den > 1e-20 else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--buzz-mat", type=Path, required=True)
    ap.add_argument("--dive-mat", type=Path, required=True)
    ap.add_argument("--echo-mat", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    assert sha(args.buzz_mat) == BUZZ_SHA
    assert sha(args.dive_mat) == DIVE_SHA
    assert sha(args.echo_mat) == ECHO_SHA

    buzzes = loadmat(str(args.buzz_mat), squeeze_me=True, struct_as_record=False)["buzz"]
    dives = loadmat(str(args.dive_mat), squeeze_me=True, struct_as_record=False)["diving"]

    x16 = np.linspace(-1.0, 1.0, 16)
    dq = np.column_stack((np.ones(16), x16, x16 * x16))
    qq = np.eye(16) - dq @ np.linalg.lstsq(dq, np.eye(16), rcond=None)[0]

    nyqs, dvs, rns, bzs, diurs, lprs = [], [], [], [], [], {-1.0: [], 0.0: [], 1.0: []}
    rid = 0
    for bi, b in enumerate(buzzes):
        ts = np.atleast_1d(np.asarray(b.CLbz60, dtype=float)).ravel()
        if len(ts) < 73:
            continue
        dv = int(b.dive_no)
        d = dives[dv - 1]
        ds, fs = float(d.dive_start), float(d.depth_fs)
        pt = np.asarray(d.pitch_data, dtype=float)
        g = np.diff(ts)
        cuts = [0] + [int(i) + 1 for i in np.flatnonzero((g <= 0) | (g > 0.200))] + [len(ts)]
        for a, e0 in zip(cuts[:-1], cuts[1:]):
            if e0 - a < 73 or ts[e0 - 1] - ts[a] < 3.0:
                continue
            f, end = np.searchsorted(ts[a:e0], [ts[a] + 0.5, ts[e0 - 1] - 0.5]) + a
            added = False
            for idx in range(int(f), int(end) - 33, 34):
                lg = g[idx:idx + 33]
                if not np.all((lg >= 0.012) & (lg <= 0.100)):
                    continue
                tm = 0.5 * float(ts[idx] + ts[idx + 33])
                nyqs.append(0.5 * (dft_nyq(qq @ np.log(lg[:16])) + dft_nyq(qq @ np.log(lg[17:]))))
                dvs.append(dv); rns.append(rid); bzs.append(bi); diurs.append(str(b.diurnal))
                for tau in (-1.0, 0.0, 1.0):
                    i0 = int(math.ceil((tm + tau - 0.5 - ds) * fs - 1e-9))
                    i1 = int(math.floor((tm + tau + 0.5 - ds) * fs + 1e-9)) + 1
                    if i0 < 0 or i1 > len(pt) or i1 - i0 < 10 or not np.all(np.isfinite(pt[i0:i1])):
                        lprs[tau].append(float("nan"))
                    else:
                        lprs[tau].append(math.log(float(np.mean(np.abs(np.diff(pt[i0:i1]))) * fs) + 1e-4))
                added = True
            if added:
                rid += 1

    nyqs = np.asarray(nyqs); dvs = np.asarray(dvs); rns = np.asarray(rns); bzs = np.asarray(bzs); diurs = np.asarray(diurs)
    assert len(nyqs) == ref["clbz60"]["n_windows"]

    def weights_for(mask):
        bd = defaultdict(lambda: defaultdict(list))
        for i in np.flatnonzero(mask):
            bd[int(dvs[i])][int(rns[i])].append(int(i))
        w = np.zeros(len(nyqs))
        for dv, rm in bd.items():
            for rn, ii in rm.items():
                ww = 1.0 / (len(bd) * len(rm) * len(ii))
                for i in ii:
                    w[i] = ww
        return w

    w_all = weights_for(np.ones(len(nyqs), dtype=bool))
    lpr_rel = {}
    for tau in (-1.0, 0.0, 1.0):
        arr = np.asarray(lprs[tau])
        rel = np.full_like(arr, np.nan)
        for bi in np.unique(bzs):
            m = (bzs == bi) & np.isfinite(arr)
            if np.any(m):
                rel[m] = arr[m] - float(np.mean(arr[m]))
        lpr_rel[tau] = rel

    def slope_1d(x, wb):
        ok = np.isfinite(x) & (wb > 0)
        idx = np.flatnonzero(ok)
        ww = wb[idx] / wb[idx].sum()
        yc = nyqs[idx].copy(); xc = x[idx].copy()
        for dv in sorted(set(dvs[idx].tolist())):
            m = dvs[idx] == dv
            wd = ww[m] / ww[m].sum()
            yc[m] -= float(np.dot(wd, yc[m]))
            xc[m] -= float(np.dot(wd, xc[m]))
        return float(np.dot(ww, xc * yc) / np.dot(ww, xc * xc))

    diffs = []
    for tau, key in ((-1.0, "-1"), (0.0, "+0"), (1.0, "+1")):
        diffs.append(abs(slope_1d(lpr_rel[tau], w_all) - ref["clbz60"]["lags_lpr_rel"][key]["beta"]))
    diffs.append(abs(slope_1d(lpr_rel[0.0], weights_for(diurs == "day")) - ref["clbz60"]["context"]["day"]["lpr_rel_0"]["beta"]))
    diffs.append(abs(slope_1d(lpr_rel[0.0], weights_for(diurs == "night")) - ref["clbz60"]["context"]["night"]["lpr_rel_0"]["beta"]))

    # Direct lstsq 3-lag OLS check
    X3 = np.column_stack((lpr_rel[-1.0], lpr_rel[0.0], lpr_rel[1.0]))
    ok3 = np.all(np.isfinite(X3), axis=1) & (w_all > 0)
    idx3 = np.flatnonzero(ok3)
    ww3 = w_all[idx3] / w_all[idx3].sum()
    Xc = X3[idx3].copy(); yc = nyqs[idx3].copy()
    for dv in sorted(set(dvs[idx3].tolist())):
        m = dvs[idx3] == dv
        wd = ww3[m] / ww3[m].sum()
        Xc[m] -= wd @ X3[idx3[m]]
        yc[m] -= float(np.dot(wd, nyqs[idx3[m]]))
    sw = np.sqrt(ww3)
    b3 = np.linalg.lstsq(Xc * sw[:, None], yc * sw, rcond=None)[0]
    for j, nm in enumerate(("lag_m1", "lag_0", "lag_p1")):
        diffs.append(abs(float(b3[j]) - ref["clbz60"]["ols3_rel"]["coefs"][nm]["beta"]))

    mx = max(diffs)
    print(f"CHECKED {len(diffs)} quantities | MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-12


if __name__ == "__main__":
    main()
