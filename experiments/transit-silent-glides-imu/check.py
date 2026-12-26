#!/usr/bin/env python3
"""Independent checker for experiments/transit-silent-glides-imu (zero imports
from score.py). Recomputes S06 primary (pooled, asc, desc), G1 depth-matched
delta_odba/delta_dpitch, and G5 sw17_196a delta_dpitch.
"""
from __future__ import annotations

import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy.io as sio

EXCL = {"sw16_134a", "sw15_078b"}
SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def ma1(x: np.ndarray, w: int) -> np.ndarray:
    h = w // 2
    p = np.pad(x.astype(np.float64), (h, h), mode="edge")
    return np.convolve(p, np.ones(w, dtype=np.float64) / w, mode="valid")


def mask_iv(n: int, ivs, fs: float, off: float = 0.0) -> np.ndarray:
    m = np.zeros(n, bool)
    for a, b in ivs:
        if b > a:
            i0 = max(0, int(math.ceil((a - off) * fs)))
            i1 = min(n - 1, int(math.floor((b - off) * fs)))
            if i1 >= i0:
                m[i0 : i1 + 1] = True
    return m


def contrast(pm, am, p, dp, fs, od=None, dm=False):
    fin = np.isfinite(p) & np.isfinite(dp) & (np.isfinite(od) if od is not None else True)
    pm = pm & fin
    am = am & fin & ~pm
    if not dm:
        if pm.sum() < int(round(5 * fs)) or am.sum() < int(round(20 * fs)):
            return None
        d_dp = 0.5 * math.log(float(np.mean(dp[pm] ** 2)) / float(np.mean(dp[am] ** 2)))
        d_od = math.log(float(np.mean(od[pm])) / float(np.mean(od[am]))) if od is not None else math.nan
        return d_od, d_dp
    bins = np.floor(p / 50.0).astype(np.int64)
    ms = int(round(2 * fs))
    wt = so = sd = 0.0
    for b in np.unique(bins[pm]):
        mp = pm & (bins == b)
        ma = am & (bins == b)
        if mp.sum() < ms or ma.sum() < ms:
            continue
        w = float(mp.sum())
        sd += w * 0.5 * math.log(float(np.mean(dp[mp] ** 2)) / float(np.mean(dp[ma] ** 2)))
        if od is not None:
            so += w * math.log(float(np.mean(od[mp])) / float(np.mean(od[ma])))
        wt += w
    return ((so / wt if od is not None else math.nan), sd / wt) if wt > 0 else None


def main():
    cl_p, s06_d, sw_d = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    assert sha(cl_p) == SHA_CLALL
    mats = {p.name.split("prh")[0]: p for p in sorted(s06_d.glob("*.mat")) if p.name.split("prh")[0] not in EXCL}
    rt, rz = defaultdict(list), defaultdict(list)
    with cl_p.open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            ps = line.split()
            if len(ps) < 4 or ps[1] == "NA" or ps[3] == "NA":
                continue
            tg = ps[2].strip('"')
            if tg in mats:
                tv, zv = float(ps[1]), float(ps[3])
                if math.isfinite(tv) and math.isfinite(zv):
                    rt[tg].append(tv); rz[tg].append(zv)

    loaded = {}
    for tg in sorted(rt):
        m = sio.loadmat(mats[tg], simplify_cells=True)
        fs = float(np.asarray(m["fs"]).flat[0])
        w = int(round(5 * fs))
        if w % 2 == 0:
            w += 1
        aw = np.asarray(m["Aw"], float)
        pi = np.asarray(m["pitch"], float).ravel()
        pp = np.asarray(m["p"], float).ravel()
        od = sum(np.abs(aw[:, j] - ma1(aw[:, j], w)) for j in range(3))
        dp = pi - ma1(pi, w)
        loaded[tg] = (fs, pp, od, dp)

    for label, lm, dm in [("PRIM", "pooled", False), ("ASC", "asc", False), ("DESC", "desc", False), ("G1", "pooled", True)]:
        to, td_l, nl = [], [], 0
        for tg in sorted(loaded):
            fs, pp, od, dp = loaded[tg]
            ord_ = np.argsort(rt[tg], kind="mergesort")
            t = np.asarray(rt[tg])[ord_]; z = np.asarray(rz[tg])[ord_]
            sp = np.where(np.diff(t) > 600.0)[0] + 1
            vs = []
            for s, e in zip(np.r_[0, sp], np.r_[sp, len(t)]):
                t0, z0 = t[int(s):int(e)], z[int(s):int(e)]
                if z0.max() < 200.0:
                    continue
                im = int(np.argmax(z0)); hi = 0.75 * float(z0.max())
                for li, (tl, zl) in enumerate([(t0[:im+1], z0[:im+1]), (t0[im:], z0[im:])]):
                    if (lm == "asc" and li == 0) or (lm == "desc" and li == 1):
                        continue
                    ml = zl <= hi
                    if ml.sum() < 20:
                        continue
                    dt = np.diff(tl); v = ml[:-1] & ml[1:]
                    if dt[v].sum() < 60.0:
                        continue
                    piv = [(float(tl[k]), float(tl[k+1])) for k in np.flatnonzero(v & (dt > 2.50))]
                    aiv = [(float(tl[k]), float(tl[k+1])) for k in np.flatnonzero(v & (dt <= 2.50))]
                    g = contrast(mask_iv(len(pp), piv, fs), mask_iv(len(pp), aiv, fs), pp, dp, fs, od, dm)
                    if g is not None:
                        vs.append(g); nl += 1
            if vs:
                to.append(float(np.mean([x[0] for x in vs])))
                td_l.append(float(np.mean([x[1] for x in vs])))
        print(f"{label:4s}: tags={len(to)} legs={nl} odba={np.mean(to):.12f} dpitch={np.mean(td_l):.12f}")

    wh = sio.loadmat(sw_d / "sw17_196a_data.mat", simplify_cells=True)["whale"]
    dv = sio.loadmat(sw_d / "sw17_196a_dive.mat", simplify_cells=True)["diving"]
    sv = []
    for w_, d_ in zip(wh, dv):
        t = np.asarray(w_["CLreg"], float).ravel()
        z = np.asarray(w_["CLreg_depth"], float).ravel()
        bz = [(float(a), float(b)) for a, b in zip(np.asarray(w_["buzz_start"]).ravel(), np.asarray(w_["buzz_end"]).ravel()) if math.isfinite(a) and math.isfinite(b)]
        pp = np.asarray(d_["depth_data"], float).ravel()
        pi = np.asarray(d_["pitch_data"], float).ravel()
        fs = float(np.asarray(d_["depth_fs"]).flat[0]); ds = float(np.asarray(d_["dive_start"]).flat[0])
        if len(t) < 2 or not np.any(np.isfinite(z)) or float(np.nanmax(z)) < 200.0 or not np.all(np.isfinite(pi)):
            continue
        ww = int(round(5 * fs))
        if ww % 2 == 0:
            ww += 1
        dp = pi - ma1(pi, ww)
        im = int(np.nanargmax(z)); hi = 0.75 * float(np.nanmax(z))
        for tl, zl in ((t[:im+1], z[:im+1]), (t[im:], z[im:])):
            ml = np.isfinite(zl) & (zl <= hi)
            if ml.sum() < 20:
                continue
            dt = np.diff(tl); v = ml[:-1] & ml[1:]
            if dt[v].sum() < 60.0:
                continue
            piv = [(float(tl[k]), float(tl[k+1])) for k in np.flatnonzero(v & (dt > 2.50)) if not any(be + 1.0 >= tl[k] and bs - 1.0 <= tl[k+1] for bs, be in bz)]
            aiv = [(float(tl[k]), float(tl[k+1])) for k in np.flatnonzero(v & (dt <= 2.50))]
            g = contrast(mask_iv(len(pp), piv, fs, ds), mask_iv(len(pp), aiv, fs, ds), pp, dp, fs, None, False)
            if g is not None:
                sv.append(g[1])
    print(f"G5  : legs={len(sv)} dpitch={np.mean(sv):.12f}")


if __name__ == "__main__":
    main()
