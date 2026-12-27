#!/usr/bin/env python3
"""Zero-import independent verifier for Azores sw17_196a click-level sub-phases."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np
import scipy.io

EXP_SHA = {
    "sw17_196a_buzz.mat": "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2",
    "sw17_196a_data.mat": "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004",
    "sw17_196a_echo.mat": "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf",
}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def rmed5(vals: np.ndarray) -> np.ndarray:
    n = vals.size
    buf = np.full(n + 4, np.nan, dtype=np.float64)
    buf[2 : 2 + n] = vals
    mat = np.column_stack([buf[k : k + n] for k in range(5)])
    return np.nanmedian(mat, axis=1)


def seg_buzz(clicks: np.ndarray, frac: float = 0.70) -> tuple[float, float, float, float, float]:
    c = np.sort(clicks[np.isfinite(clicks)])
    d = np.diff(c)
    keep = d > 1e-6
    tl = c[:-1][keep]
    tr = c[1:][keep]
    rate = 1.0 / d[keep]
    s = rmed5(rate)
    p90 = float(np.percentile(s, 90.0))
    med = float(np.median(rate))
    hi = np.flatnonzero(s >= frac * p90)
    a, b = int(hi[0]), int(hi[-1])
    return float(tl[a] - tl[0]), float(tr[b] - tl[a]), float(tr[-1] - tr[b]), med, p90


def ols_pooled(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    Xd = np.column_stack([np.ones(X.shape[0]), X])
    beta, _, _, _ = np.linalg.lstsq(Xd, y, rcond=None)
    return beta[1:]


def ols_fe(X: np.ndarray, y: np.ndarray, g: np.ndarray) -> np.ndarray:
    Xc = X.copy()
    yc = y.copy()
    for gi in np.unique(g):
        m = g == gi
        Xc[m] -= np.mean(Xc[m], axis=0)
        yc[m] -= float(np.mean(yc[m]))
    beta, _, _, _ = np.linalg.lstsq(Xc, yc, rcond=None)
    return beta


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--results", required=True)
    args = ap.parse_args()

    for fn, want in EXP_SHA.items():
        got = sha256_of(os.path.join(args.data_dir, fn))
        assert got == want, f"{fn} sha mismatch: {got}"

    res = json.load(open(args.results, encoding="utf-8"))
    bz = scipy.io.loadmat(os.path.join(args.data_dir, "sw17_196a_buzz.mat"), squeeze_me=True, struct_as_record=False)["buzz"]
    da = scipy.io.loadmat(os.path.join(args.data_dir, "sw17_196a_data.mat"), squeeze_me=True, struct_as_record=False)["whale"]
    wmap = {int(w.dive_no): w for w in da}

    by_d: dict[int, list] = {}
    for b in bz:
        by_d.setdefault(int(b.dive_no), []).append(b)

    recs = []
    for dn, bl in sorted(by_d.items()):
        bl = sorted(bl, key=lambda x: float(x.start))
        clreg = np.sort(np.atleast_1d(np.asarray(wmap[dn].CLreg, dtype=np.float64)).ravel())
        clreg = clreg[np.isfinite(clreg)]
        for i in range(len(bl) - 1):
            b0, b1 = bl[i], bl[i + 1]
            ramp, plat, term, med, p90 = seg_buzz(np.atleast_1d(np.asarray(b0.CLbz, dtype=np.float64)).ravel())
            after = clreg[clreg > float(b0.end)]
            tr = float(after[0])
            pause = tr - float(b0.end)
            srch = float(b1.start) - tr
            ttnb = float(b1.start) - float(b0.end)
            recs.append((dn, math.log1p(ramp), math.log1p(plat), math.log1p(term), float(b0.depth), math.log(med), math.log(p90), math.log(srch), math.log(pause), ttnb))

    g = np.array([r[0] for r in recs], dtype=np.int64)
    X = np.array([[r[1], r[2], r[3], r[4], r[5], r[6]] for r in recs], dtype=np.float64)
    ys = np.array([r[7] for r in recs], dtype=np.float64)
    yp = np.array([r[8] for r in recs], dtype=np.float64)
    tt = np.array([r[9] for r in recs], dtype=np.float64)
    m600 = tt <= 600.0

    bs = ols_pooled(X, ys)
    bp = ols_pooled(X, yp)
    bs_fe = ols_fe(X, ys, g)
    bp_fe = ols_fe(X, yp, g)
    bs_600 = ols_pooled(X[m600], ys[m600])

    checks = [
        ("n_pairs", float(len(recs)), float(res["counts"]["n_pairs"])),
        ("n_dives_with_pairs", float(np.unique(g).size), float(res["counts"]["n_dives_with_pairs"])),
        ("main_search_term", float(bs[2]), float(res["main"]["log_next_search"]["coefs"]["log1p_term"]["beta"])),
        ("main_pause_term", float(bp[2]), float(res["main"]["log_pause"]["coefs"]["log1p_term"]["beta"])),
        ("main_pause_ramp", float(bp[0]), float(res["main"]["log_pause"]["coefs"]["log1p_ramp"]["beta"])),
        ("main_search_ramp", float(bs[0]), float(res["main"]["log_next_search"]["coefs"]["log1p_ramp"]["beta"])),
        ("main_search_depth", float(bs[3]), float(res["main"]["log_next_search"]["coefs"]["depth_m"]["beta"])),
        ("dive_fe_search_term", float(bs_fe[2]), float(res["sensitivities"]["S_DIVE_FE_search"]["coefs"]["log1p_term"]["beta"])),
        ("dive_fe_pause_term", float(bp_fe[2]), float(res["sensitivities"]["S_DIVE_FE_pause"]["coefs"]["log1p_term"]["beta"])),
        ("cap600_search_term", float(bs_600[2]), float(res["sensitivities"]["S_CAP_600_search"]["coefs"]["log1p_term"]["beta"])),
    ]

    max_diff = 0.0
    for name, got, want in checks:
        d = abs(got - want)
        max_diff = max(max_diff, d)
        ok = d < 1e-12
        print(f"[{'OK' if ok else 'FAIL'}] {name:22s} got={got:+.12f} want={want:+.12f} diff={d:.3e}")
        if not ok:
            sys.exit(1)
    print(f"CHECK {len(checks)}/{len(checks)} MAX ABS DIFF: {max_diff:.3e}")


if __name__ == "__main__":
    main()
