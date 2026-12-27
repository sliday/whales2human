#!/usr/bin/env python3
"""Independent verifier for norway-t2513-nonlinear-amp-control.

Zero imports from score.py. Uses dense one-hot matrices for the 5x5 bin ridge
and explicit matrix solves to verify 8 key metrics to < 1e-9.
"""
from __future__ import annotations

import argparse
import hashlib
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
import scipy.io

EXPECTED_SHA = {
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


def verify(zips_dir: Path) -> dict[str, float]:
    D16 = np.column_stack((np.ones(16), np.arange(16.0)))
    D17 = np.column_stack((np.ones(17), np.arange(17.0)))
    Q16 = np.eye(16) - D16 @ np.linalg.pinv(D16)
    Q17 = np.eye(17) - D17 @ np.linalg.pinv(D17)
    P16 = np.tile([1.0, -1.0], 8) / 8.0
    e17 = np.array([1.0 if i % 2 == 0 else 0.0 for i in range(17)])
    o17 = 1.0 - e17
    M1 = e17 / e17.sum() - o17 / o17.sum()
    M2 = -M1

    def score_pair(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        s1 = np.where(np.abs(a @ P16) <= 0.005, 0, np.sign(a @ P16))
        s2 = np.where(np.abs(-(b @ P16)) <= 0.005, 0, np.sign(-(b @ P16)))
        return (s1 * s2).astype(float)

    def cubic(Z: np.ndarray) -> np.ndarray:
        Zc = np.clip(Z, -4.0, 4.0)
        cols = []
        for j in range(4):
            z = Zc[:, j]
            cols.extend([z, z ** 2, z ** 3])
        cols.extend([Zc[:, 0] * Zc[:, 2], Zc[:, 1] * Zc[:, 3], Zc[:, 0] * Zc[:, 1], Zc[:, 2] * Zc[:, 3]])
        return np.column_stack(cols)

    def rpred(Xtr: np.ndarray, ytr: np.ndarray, Xte: np.ndarray) -> np.ndarray:
        mu = Xtr.mean(axis=0)
        ym = ytr.mean()
        Xc = Xtr - mu
        w = np.linalg.solve(Xc.T @ Xc + np.eye(Xc.shape[1]), Xc.T @ (ytr - ym))
        return (Xte - mu) @ w + ym

    def dense_bin(Ftr: np.ndarray, ytr: np.ndarray, Fte: np.ndarray) -> np.ndarray:
        qs = [np.quantile(Ftr[:, j], [1/6, 2/6, 3/6, 4/6, 5/6]) for j in range(4)]

        def build(F: np.ndarray) -> np.ndarray:
            bp = 6 * np.searchsorted(qs[0], F[:, 0], side="right") + np.searchsorted(qs[1], F[:, 1], side="right")
            bs = 36 + 6 * np.searchsorted(qs[2], F[:, 2], side="right") + np.searchsorted(qs[3], F[:, 3], side="right")
            M = np.zeros((len(F), 72), float)
            idx = np.arange(len(F))
            M[idx, bp] = 1.0
            M[idx, bs] = 1.0
            return M

        # Solve in chunks if large, exact dense Gram matrix
        ym = ytr.mean()
        yc = ytr - ym
        A = np.eye(72, dtype=float)
        b = np.zeros(72, dtype=float)
        for i0 in range(0, len(Ftr), 16384):
            Mc = build(Ftr[i0 : i0 + 16384])
            A += Mc.T @ Mc
            b += Mc.T @ yc[i0 : i0 + 16384]
        w = np.linalg.solve(A, b)
        out = np.empty(len(Fte), float)
        for i0 in range(0, len(Fte), 16384):
            out[i0 : i0 + 16384] = build(Fte[i0 : i0 + 16384]) @ w + ym
        return out

    store = defaultdict(list)
    tags_all, rids_all = [], []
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
                gs, ps, ss, rs = [], [], [], []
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
                        rs.append(int(a))
                G, P, S, R = np.asarray(gs), np.asarray(ps), np.asarray(ss), np.asarray(rs, np.int64)
                y1, y2 = np.log(G[:, :16]) @ Q16, np.log(G[:, 17:]) @ Q16
                g_all = np.c_[G[:, :16], G[:, 17:]]
                y_all = 1000.0 * np.c_[G[:, :16] @ Q16, G[:, 17:] @ Q16]
                p1, p2 = P[:, :17], P[:, 17:]
                s1, s2 = S[:, :17], S[:, 17:]
                dp1, dp2 = p1 - p1.mean(1, keepdims=True), p2 - p2.mean(1, keepdims=True)
                ds1, ds2 = s1 - s1.mean(1, keepdims=True), s2 - s2.mean(1, keepdims=True)
                Fhc = np.stack([np.c_[dp1[:, :16], dp2[:, :16]], np.c_[dp1[:, 1:], dp2[:, 1:]],
                                np.c_[ds1[:, :16], ds2[:, :16]], np.c_[ds1[:, 1:], ds2[:, 1:]]], axis=2)
                Fab = np.stack([np.c_[p1[:, :16], p2[:, :16]], np.c_[p1[:, 1:], p2[:, 1:]],
                                np.c_[s1[:, :16], s2[:, :16]], np.c_[s1[:, 1:], s2[:, 1:]]], axis=2)
                ur = np.unique(R)
                rmap = {int(r): i % 5 for i, r in enumerate(ur)}
                wf = np.array([rmap[int(r)] for r in R])
                pl, pc, pb, pa = (np.empty_like(y_all) for _ in range(4))
                for f in range(5):
                    te, tr = wf == f, wf != f
                    nt = int(te.sum())
                    yt = y_all[tr].reshape(-1)
                    ht, he = Fhc[tr].reshape(-1, 4), Fhc[te].reshape(-1, 4)
                    at, ae = Fab[tr].reshape(-1, 4), Fab[te].reshape(-1, 4)
                    mh, sh = ht.mean(0), np.maximum(ht.std(0), 1e-9)
                    ma, sa = at.mean(0), np.maximum(at.std(0), 1e-9)
                    pl[te] = rpred((ht - mh) / sh, yt, (he - mh) / sh).reshape(nt, 32)
                    pc[te] = rpred(cubic((ht - mh) / sh), yt, cubic((he - mh) / sh)).reshape(nt, 32)
                    pb[te] = dense_bin(ht, yt, he).reshape(nt, 32)
                    pa[te] = rpred(cubic((at - ma) / sa), yt, cubic((ae - ma) / sa)).reshape(nt, 32)

                def sc_corr(pms: np.ndarray) -> np.ndarray:
                    lg = np.log(np.maximum(g_all - 0.001 * pms, 1e-4))
                    return score_pair(lg[:, :16] @ Q16, lg[:, 16:] @ Q16)

                store["raw"].append(score_pair(y1, y2))
                store["lin"].append(sc_corr(pl))
                store["cub"].append(sc_corr(pc))
                store["bin"].append(sc_corr(pb))
                store["acub"].append(sc_corr(pa))
                fl = (
                    (np.abs((p1 @ Q17) @ M1) <= 0.15) & (np.abs((p2 @ Q17) @ M2) <= 0.15)
                    & (np.abs((s1 @ Q17) @ M1) <= 0.15) & (np.abs((s2 @ Q17) @ M2) <= 0.15)
                )
                store["flat"].append(fl)
                tags_all.extend([tg] * len(G))
                rids_all.append(R)

    A = {k: np.concatenate(v) for k, v in store.items()}
    T = np.asarray(tags_all)
    R = np.concatenate(rids_all)
    o24 = ~np.isin(T, sorted(ECHO_4))

    def agg(vals: np.ndarray, mask: np.ndarray) -> tuple[int, float]:
        rv = defaultdict(list)
        for v, tg, rid in zip(vals[mask], T[mask], R[mask]):
            rv[(str(tg), int(rid))].append(float(v))
        bd = defaultdict(list)
        for key in sorted(rv):
            bd[key[0][:8]].append(key)
        ds = [d for d, ks in sorted(bd.items()) if len(ks) >= 10 and sum(len(rv[key]) for key in ks) >= 20]
        if not ds:
            ds = sorted(bd.keys())
        nw = sum(len(rv[key]) for d in ds for key in bd[d])
        dm = []
        for d in ds:
            ks = bd[d]
            tset = {key[0] for key in ks}
            pt = {t: sum(1 for key in ks if key[0] == t) for t in tset}
            dm.append(sum(np.mean(rv[key]) / (len(tset) * pt[key[0]]) for key in ks))
        return int(nw), float(np.mean(dm))

    nf, sf = agg(A["raw"], o24 & A["flat"])
    return {
        "other24_score_raw": agg(A["raw"], o24)[1],
        "other24_cv_linear": agg(A["lin"], o24)[1],
        "other24_cv_cubic": agg(A["cub"], o24)[1],
        "other24_cv_bin": agg(A["bin"], o24)[1],
        "other24_cv_abs_cubic": agg(A["acub"], o24)[1],
        "other24_flat015_nwin": float(nf),
        "other24_flat015_score": sf,
        "all28_cv_cubic": agg(A["cub"], np.ones(len(T), bool))[1],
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
    o = res["groups"]["OTHER_24"]
    refs = {
        "other24_score_raw": o["sc_raw"]["mean"],
        "other24_cv_linear": o["sc_cv_linear"]["mean"],
        "other24_cv_cubic": o["sc_cv_cubic"]["mean"],
        "other24_cv_bin": o["sc_cv_bin"]["mean"],
        "other24_cv_abs_cubic": o["sc_cv_abs_cubic"]["mean"],
        "other24_flat015_nwin": float(o["flat_amp_015"]["n_windows"]),
        "other24_flat015_score": o["flat_amp_015"]["mean"],
        "all28_cv_cubic": res["groups"]["ALL_28"]["sc_cv_cubic"]["mean"],
    }
    got = verify(args.s243c_dir)
    mx = 0.0
    for k in refs:
        d = abs(got[k] - refs[k])
        mx = max(mx, d)
        print(f"CHECK {k:24s}: score={refs[k]:+.12f} check={got[k]:+.12f} diff={d:.3e}")
    print(f"MAX ABS DIFF: {mx:.3e}")
    if mx >= 1e-9:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
