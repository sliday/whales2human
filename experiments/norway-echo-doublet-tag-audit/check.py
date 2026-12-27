#!/usr/bin/env python3
"""Independent fast verifier for norway-echo-doublet-tag-audit.

Zero imports from score.py. Uses batched np.linalg.qr on centered predictors
(with lstsq fallback on ill-conditioned half-windows) to verify 9 metrics to < 1e-9.
"""
from __future__ import annotations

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
import scipy.io

EXPECTED_SHA = {
    "Data_Sheet_1.ZIP": "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
    "data_sheet_2.zip": "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "data_sheet_3.zip": "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
}
ECHO_4 = {"sw09_153a", "sw16_136a", "sw09_142a", "sw09_160a"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pf(s: str | None) -> float | None:
    if not s or s in ("NA", "NaN"):
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def qr_resid_batch(y: np.ndarray, X_raw: np.ndarray) -> np.ndarray:
    yc = y - y.mean(axis=1, keepdims=True)
    Xc = X_raw - X_raw.mean(axis=1, keepdims=True)
    Q, R = np.linalg.qr(Xc, mode="reduced")
    diag_min = np.min(np.abs(np.diagonal(R, axis1=1, axis2=2)), axis=1)
    proj = np.einsum("bik,bi->bk", Q, yc)
    res = yc - np.einsum("bik,bk->bi", Q, proj)
    bad = np.flatnonzero(~np.isfinite(diag_min) | (diag_min <= 1e-9))
    for i in bad:
        b, *_ = np.linalg.lstsq(Xc[i], yc[i], rcond=None)
        res[i] = yc[i] - Xc[i] @ b
    return res


def verify_part1(zips_dir: Path) -> dict[str, float]:
    D16 = np.column_stack((np.ones(16), np.arange(16.0)))
    Q16 = np.eye(16) - D16 @ np.linalg.pinv(D16)
    P16 = np.tile([1.0, -1.0], 8) / 8.0

    gs, ps, ss, tgs, rids = [], [], [], [], []
    for fn in ("data_sheet_2.zip", "data_sheet_3.zip"):
        with ZipFile(zips_dir / fn) as zf:
            for name in sorted(zf.namelist()):
                m = re.fullmatch(r"C_table_(sw\d{2}_\d{3}[a-z]+)\.mat", name)
                if not m:
                    continue
                tg = m[1]
                mat = scipy.io.loadmat(io.BytesIO(zf.read(name)), squeeze_me=True,
                                       variable_names=("sfromtot", "ppeak", "sel90", "clipped"))
                ts, pp, s9, ck = (np.asarray(mat[f], float if f != "clipped" else np.int64)
                                  for f in ("sfromtot", "ppeak", "sel90", "clipped"))
                gaps = np.diff(ts)
                cuts = np.r_[0, np.flatnonzero((gaps <= 0.0) | (gaps > 0.200)) + 1, len(ts)]
                good = (ck == 0) & np.isfinite(pp) & np.isfinite(s9)
                for a, b in zip(cuts[:-1], cuts[1:]):
                    if b - a < 73 or ts[b - 1] - ts[a] < 3.0:
                        continue
                    fi, ei = np.searchsorted(ts[a:b], [ts[a] + 0.500, ts[b - 1] - 0.500]) + a
                    for w0 in range(fi, ei - 33, 34):
                        if not good[w0 : w0 + 34].all():
                            continue
                        lg = gaps[w0 : w0 + 33]
                        if not np.all((lg >= 0.012) & (lg <= 0.100)):
                            continue
                        gs.append(lg)
                        ps.append(pp[w0 : w0 + 34])
                        ss.append(s9[w0 : w0 + 34])
                        tgs.append(tg)
                        rids.append(int(a))

    G = np.asarray(gs, float)
    P = np.asarray(ps, float)
    S = np.asarray(ss, float)
    T = np.asarray(tgs)
    R = np.asarray(rids, np.int64)
    n = len(G)
    L = np.log(G)
    y1, y2 = L[:, :16], L[:, 17:]
    dg1 = (y1 @ Q16) @ P16
    dg2 = -(y2 @ Q16) @ P16
    sg1 = np.where(np.abs(dg1) <= 0.005, 0, np.sign(dg1)).astype(int)
    sg2 = np.where(np.abs(dg2) <= 0.005, 0, np.sign(dg2)).astype(int)
    sc_raw = (sg1 * sg2).astype(float)

    k = np.broadcast_to(np.arange(16.0)[None, :, None], (n, 16, 1))
    Xb1 = np.concatenate([k, P[:, :16, None], P[:, 1:17, None], S[:, :16, None], S[:, 1:17, None]], axis=2)
    Xb2 = np.concatenate([k, P[:, 17:33, None], P[:, 18:34, None], S[:, 17:33, None], S[:, 18:34, None]], axis=2)
    r1b = qr_resid_batch(y1, Xb1)
    r2b = qr_resid_batch(y2, Xb2)
    s1b = np.where(np.abs(r1b @ P16) <= 0.005, 0, np.sign(r1b @ P16)).astype(int)
    s2b = np.where(np.abs(-(r2b @ P16)) <= 0.005, 0, np.sign(-(r2b @ P16))).astype(int)
    sc_rb = (s1b * s2b).astype(float)

    # Opener-closer dp_open per tag
    p1, p2 = P[:, :17], P[:, 17:]
    dpo1 = np.where(sg1 < 0, (p1[:, 0:16:2] - p1[:, 1:17:2]).mean(axis=1),
                    np.where(sg1 > 0, (p1[:, 1:16:2] - p1[:, 2:17:2]).mean(axis=1), np.nan))
    dpo2 = np.where(sg2 < 0, (p2[:, 1:16:2] - p2[:, 2:17:2]).mean(axis=1),
                    np.where(sg2 > 0, (p2[:, 0:16:2] - p2[:, 1:17:2]).mean(axis=1), np.nan))

    # Delay diff_fp_gap per tag
    pr1 = np.median(G[:, :16].reshape(n, 8, 2).sum(axis=2), axis=1)
    pr2 = np.median(G[:, 17:].reshape(n, 8, 2).sum(axis=2), axis=1)
    okd = (sg1 * sg2 == 1) & (np.maximum(pr1, pr2) / np.minimum(pr1, pr2) >= 1.15)
    d1 = np.where(sg1 > 0, np.median(G[:, 1:16:2], axis=1), np.median(G[:, 0:16:2], axis=1))
    d2 = np.where(sg1 > 0, np.median(G[:, 17:33:2], axis=1), np.median(G[:, 18:33:2], axis=1))
    ldr = np.log(d2 / d1)
    dfp = np.where(okd, np.abs(ldr - np.log(pr2 / pr1)) - np.abs(ldr), np.nan)

    def day_agg(vals: np.ndarray, mask: np.ndarray) -> float:
        rv = defaultdict(list)
        for v, tg, rid in zip(vals[mask], T[mask], R[mask]):
            rv[(str(tg), int(rid))].append(float(v))
        bd = defaultdict(list)
        for key in sorted(rv):
            bd[key[0][:8]].append(key)
        ds = [d for d, ks in sorted(bd.items()) if len(ks) >= 10 and sum(len(rv[key]) for key in ks) >= 20]
        dm = []
        for d in ds:
            ks = bd[d]
            tset = {key[0] for key in ks}
            pt = {t: sum(1 for key in ks if key[0] == t) for t in tset}
            dm.append(sum(np.mean(rv[key]) / (len(tset) * pt[key[0]]) for key in ks))
        return float(np.mean(dm))

    e4_m = np.isin(T, sorted(ECHO_4))
    o24_m = ~e4_m

    def tag_mean_val(arr1: np.ndarray, arr2: np.ndarray | None, tset: set[str]) -> float:
        out = []
        for tg in sorted(tset):
            tm = T == tg
            v = np.r_[arr1[tm], arr2[tm]] if arr2 is not None else arr1[tm]
            v = v[np.isfinite(v)]
            if len(v):
                out.append(float(v.mean()))
        return float(np.mean(out))

    all_tags = set(tgs)
    return {
        "echo4_score_raw": day_agg(sc_raw, e4_m),
        "other24_score_raw": day_agg(sc_raw, o24_m),
        "other24_score_resid_both": day_agg(sc_rb, o24_m),
        "echo4_dp_open": tag_mean_val(dpo1, dpo2, ECHO_4),
        "other24_dp_open": tag_mean_val(dpo1, dpo2, all_tags - ECHO_4),
        "echo4_diff_fp_gap": tag_mean_val(dfp, None, ECHO_4),
        "other24_diff_fp_gap": tag_mean_val(dfp, None, all_tags - ECHO_4),
    }


def verify_part2(zips_dir: Path) -> dict[str, float]:
    unpacked = zips_dir / "unpacked"
    btab = defaultdict(list)
    with (unpacked / "IsojunnoMiller_2018_btab.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("ind") and r["ind"] != "NA":
                btab[r["ind"]].append(r)

    by_t_gs, by_t_tw = defaultdict(list), defaultdict(list)
    for tg in sorted(btab):
        if tg in ECHO_4:
            continue
        mp = unpacked / f"C_table_{tg}.mat"
        if not mp.exists():
            continue
        mat = scipy.io.loadmat(str(mp), simplify_cells=True)
        st = np.asarray(mat["sfromtot"], float).ravel()
        pp = np.asarray(mat["ppeak"], float).ravel()
        s9 = np.asarray(mat["sel90"], float).ravel()
        ck = np.asarray(mat["clipped"], np.int64).ravel()
        ok = np.isfinite(st)
        st, pp, s9, ck = st[ok], pp[ok], s9[ok], ck[ok]
        idx = np.argsort(st, kind="stable")
        st, pp, s9, ck = st[idx], pp[idx], s9[idx], ck[idx]
        for r in btab[tg]:
            t0, dur = pf(r.get("sfromtot")), pf(r.get("duration"))
            if t0 is None or dur is None or dur <= 0.0:
                continue
            i0, i1 = np.searchsorted(st, [t0, t0 + dur + 0.01])
            c, p, s, k = st[i0:i1], pp[i0:i1], s9[i0:i1], ck[i0:i1]
            if len(c) < 10:
                continue
            kp = np.r_[True, np.diff(c) > 0.0]
            c, p, s, k = c[kp], p[kp], s[kp], k[kp]
            if len(c) < 10:
                continue
            ici = np.diff(c)
            n = len(ici)
            med = np.empty(n, float)
            med[0], med[1] = np.median(ici[:3]), np.median(ici[:4])
            med[n - 2], med[n - 1] = np.median(ici[n - 4 :]), np.median(ici[n - 3 :])
            med[2 : n - 2] = np.partition(np.stack([ici[:-4], ici[1:-3], ici[2:-2], ici[3:-1], ici[4:]], axis=1), 2, axis=1)[:, 2]
            rate = 1.0 / med
            tmid = 0.5 * (c[:-1] + c[1:])
            hi = np.flatnonzero(rate >= 0.75 * np.percentile(rate, 90))
            if len(hi) == 0:
                continue
            ps, pe = float(tmid[hi[0]]), float(tmid[hi[-1]])
            t_i = c[2:-2]
            im2, ipr, inx, ip2 = ici[:-3], ici[1:-2], ici[2:-1], ici[3:]
            pm1, pi, pp1 = p[1:-3], p[2:-2], p[3:-1]
            sm1, si, sp1 = s[1:-3], s[2:-2], s[3:-1]
            km1, ki, kp1 = k[1:-3], k[2:-2], k[3:-1]
            mk = (
                (t_i >= ps) & (t_i <= pe)
                & (im2 >= 0.005) & (im2 <= 0.15) & (ipr >= 0.005) & (ipr <= 0.15)
                & (inx >= 0.005) & (inx <= 0.15) & (ip2 >= 0.005) & (ip2 <= 0.15)
                & (km1 == 0) & (ki == 0) & (kp1 == 0)
                & np.isfinite(pm1) & np.isfinite(pi) & np.isfinite(pp1)
                & np.isfinite(sm1) & np.isfinite(si) & np.isfinite(sp1)
                & (np.abs(np.log10(ipr / im2)) <= 0.25)
                & (np.abs(np.log10(inx / ipr)) <= 0.25)
                & (np.abs(np.log10(ip2 / inx)) <= 0.25)
            )
            if int(mk.sum()) < 30:
                continue
            X = np.column_stack([pi[mk], pm1[mk], pp1[mk], 1000.0 * im2[mk], 1000.0 * ip2[mk]])
            Xc = X - X.mean(axis=0)
            if float(np.linalg.cond(Xc.T @ Xc)) >= 1e8:
                continue
            Y = 10000.0 * np.column_stack([ipr[mk], inx[mk], ipr[mk] + inx[mk]])
            Yc = Y - Y.mean(axis=0)
            B, *_ = np.linalg.lstsq(Xc, Yc, rcond=None)
            X51 = np.column_stack([np.log10(ipr[mk]), np.log10(inx[mk]), pi[mk], pm1[mk], pp1[mk], np.log10(im2[mk]), np.log10(ip2[mk])])
            if float(np.linalg.cond((X51 - X51.mean(axis=0)).T @ (X51 - X51.mean(axis=0)))) >= 1e8:
                continue
            by_t_gs[tg].append(float(B[0, 2]))
            by_t_tw[tg].append(0.5 * (float(B[0, 1]) - float(B[0, 0])))
    return {
        "other24_g_sum": float(np.mean([np.mean(by_t_gs[t]) for t in sorted(by_t_gs)])),
        "other24_tw_est": float(np.mean([np.mean(by_t_tw[t]) for t in sorted(by_t_tw)])),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s243c-dir", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()
    for fn, exp in EXPECTED_SHA.items():
        if sha256(args.s243c_dir / fn) != exp:
            raise ValueError(f"SHA mismatch: {fn}")
    res = json.loads(args.results.read_text(encoding="utf-8"))
    g = res["part1_t2513_groups"]["groups"]
    p2 = res["part2_plateau_groups"]
    refs = {
        "echo4_score_raw": g["ECHO_4"]["score_raw"]["mean"],
        "other24_score_raw": g["OTHER_24"]["score_raw"]["mean"],
        "other24_score_resid_both": g["OTHER_24"]["score_resid_both"]["mean"],
        "echo4_dp_open": g["ECHO_4"]["opener_closer"]["dp_open_tag_mean"],
        "other24_dp_open": g["OTHER_24"]["opener_closer"]["dp_open_tag_mean"],
        "echo4_diff_fp_gap": g["ECHO_4"]["delay_gap"]["tag_mean_dfp"],
        "other24_diff_fp_gap": g["OTHER_24"]["delay_gap"]["tag_mean_dfp"],
        "other24_g_sum": p2["OTHER_24"]["g_sum"]["mean"],
        "other24_tw_est": p2["OTHER_24"]["tw_est"]["mean"],
    }
    got = {**verify_part1(args.s243c_dir), **verify_part2(args.s243c_dir)}
    mx = 0.0
    for k in refs:
        d = abs(got[k] - refs[k])
        mx = max(mx, d)
        print(f"CHECK {k:25s}: score={refs[k]:+.12f} check={got[k]:+.12f} diff={d:.3e}")
    print(f"MAX ABS DIFF: {mx:.3e}")
    if mx >= 1e-9:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
