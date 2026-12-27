#!/usr/bin/env python3
"""Independent verification checker for norway-sel90-window-censoring.

Zero imports from score.py. Uses np.linalg.lstsq and independent loop/window
parsing to verify key Part 1 and Part 2 numbers to < 1e-9.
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


def lstsq_dur(im2: np.ndarray, ipr: np.ndarray, inx: np.ndarray, ip2: np.ndarray,
              pm1: np.ndarray, pi: np.ndarray, pp1: np.ndarray, di: np.ndarray) -> tuple[float, float] | None:
    X = np.column_stack([np.log10(ipr), np.log10(inx), pi, pm1, pp1, np.log10(im2), np.log10(ip2)])
    Xc = X - X.mean(axis=0)
    yc = di - di.mean()
    if float(np.linalg.cond(Xc.T @ Xc)) >= 1e8:
        return None
    b, *_ = np.linalg.lstsq(Xc, yc, rcond=None)
    return float(b[0]), float(b[1])


def verify_part1(zips_dir: Path) -> dict[str, float]:
    unpacked = zips_dir / "unpacked"
    btab = defaultdict(list)
    with (unpacked / "IsojunnoMiller_2018_btab.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("ind") and row["ind"] != "NA":
                btab[row["ind"]].append(row)

    by_t_prev = defaultdict(list)
    by_t_next = defaultdict(list)
    by_t_sh = defaultdict(list)
    by_t_lg = defaultdict(list)

    for tg in sorted(btab):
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
            keep = np.r_[True, np.diff(c) > 0.0]
            c, p, s, k = c[keep], p[keep], s[keep], k[keep]
            if len(c) < 10:
                continue
            ici = np.diff(c)
            n = len(ici)
            # Independent rolling 5-median via np.partition without sliding_window_view
            med = np.empty(n, float)
            med[0] = float(np.median(ici[:3]))
            med[1] = float(np.median(ici[:4]))
            med[n - 2] = float(np.median(ici[n - 4 :]))
            med[n - 1] = float(np.median(ici[n - 3 :]))
            win5 = np.stack([ici[:-4], ici[1:-3], ici[2:-2], ici[3:-1], ici[4:]], axis=1)
            med[2 : n - 2] = np.partition(win5, 2, axis=1)[:, 2]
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
            okq = (
                (km1 == 0) & (ki == 0) & (kp1 == 0)
                & np.isfinite(pm1) & np.isfinite(pi) & np.isfinite(pp1)
                & np.isfinite(sm1) & np.isfinite(si) & np.isfinite(sp1)
                & (im2 >= 0.005) & (ipr >= 0.005) & (inx >= 0.005) & (ip2 >= 0.005)
                & (np.abs(np.log10(ipr / im2)) <= 0.25)
                & (np.abs(np.log10(inx / ipr)) <= 0.25)
                & (np.abs(np.log10(ip2 / inx)) <= 0.25)
            )
            m1a = okq & (t_i >= ps) & (t_i <= pe) & (im2 <= 0.15) & (ipr <= 0.15) & (inx <= 0.15) & (ip2 <= 0.15)
            if int(m1a.sum()) >= 30:
                fit = lstsq_dur(im2[m1a], ipr[m1a], inx[m1a], ip2[m1a], pm1[m1a], pi[m1a], pp1[m1a], si[m1a] - pi[m1a])
                if fit is not None:
                    by_t_prev[tg].append(fit[0])
                    by_t_next[tg].append(fit[1])

            mb = okq & (im2 <= 0.25) & (ipr <= 0.25) & (inx <= 0.25) & (ip2 <= 0.25)
            msh = mb & (inx < 0.020)
            if int(msh.sum()) >= 15:
                fit = lstsq_dur(im2[msh], ipr[msh], inx[msh], ip2[msh], pm1[msh], pi[msh], pp1[msh], si[msh] - pi[msh])
                if fit is not None:
                    by_t_sh[tg].append(fit[1])
            mlg = mb & (inx >= 0.040)
            if int(mlg.sum()) >= 15:
                fit = lstsq_dur(im2[mlg], ipr[mlg], inx[mlg], ip2[mlg], pm1[mlg], pi[mlg], pp1[mlg], si[mlg] - pi[mlg])
                if fit is not None:
                    by_t_lg[tg].append(fit[1])

    return {
        "a_prev": float(np.mean([np.mean(by_t_prev[t]) for t in sorted(by_t_prev)])),
        "a_next": float(np.mean([np.mean(by_t_next[t]) for t in sorted(by_t_next)])),
        "a_next_short": float(np.mean([np.mean(by_t_sh[t]) for t in sorted(by_t_sh)])),
        "a_next_long": float(np.mean([np.mean(by_t_lg[t]) for t in sorted(by_t_lg)])),
    }


def _sign(val: float, thr: float = 0.005) -> int:
    if abs(val) <= thr:
        return 0
    return 1 if val > 0 else -1


def verify_part2(zips_dir: Path) -> dict[str, float]:
    D16 = np.column_stack((np.ones(16), np.arange(16, dtype=float)))
    D17 = np.column_stack((np.ones(17), np.arange(17, dtype=float)))
    runs_raw = defaultdict(list)
    runs_rp = defaultdict(list)
    runs_rb = defaultdict(list)
    dgs, dps = [], []

    for zname in ("data_sheet_2.zip", "data_sheet_3.zip"):
        with ZipFile(zips_dir / zname) as zf:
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
                for st_i, en_i in zip(cuts[:-1], cuts[1:]):
                    if en_i - st_i < 73 or ts[en_i - 1] - ts[st_i] < 3.0:
                        continue
                    f_i, e_i = np.searchsorted(ts[st_i:en_i], [ts[st_i] + 0.500, ts[en_i - 1] - 0.500]) + st_i
                    for w0 in range(f_i, e_i - 33, 34):
                        if not good[w0 : w0 + 34].all():
                            continue
                        lg = gaps[w0 : w0 + 33]
                        if not np.all((lg >= 0.012) & (lg <= 0.100)):
                            continue
                        y = np.log(lg)
                        pw = pp[w0 : w0 + 34]
                        sw = s9[w0 : w0 + 34]
                        key = (tg, int(st_i))

                        # Raw
                        y1, y2 = y[:16], y[17:]
                        r1 = y1 - D16 @ np.linalg.lstsq(D16, y1, rcond=None)[0]
                        r2 = y2 - D16 @ np.linalg.lstsq(D16, y2, rcond=None)[0]
                        dg1 = float(r1[::2].mean() - r1[1::2].mean())
                        dg2 = float(r2[1::2].mean() - r2[::2].mean())
                        runs_raw[key].append(_sign(dg1) * _sign(dg2))
                        dgs.extend([dg1, dg2])

                        # Mark parity for r_gap_p
                        rp1 = pw[:17] - D17 @ np.linalg.lstsq(D17, pw[:17], rcond=None)[0]
                        rp2 = pw[17:] - D17 @ np.linalg.lstsq(D17, pw[17:], rcond=None)[0]
                        dps.extend([float(rp1[::2].mean() - rp1[1::2].mean()),
                                    float(rp2[1::2].mean() - rp2[::2].mean())])

                        # Resid ppeak
                        Xp1 = np.column_stack([D16, pw[:16], pw[1:17]])
                        Xp2 = np.column_stack([D16, pw[17:33], pw[18:34]])
                        r1p = y1 - Xp1 @ np.linalg.lstsq(Xp1, y1, rcond=None)[0]
                        r2p = y2 - Xp2 @ np.linalg.lstsq(Xp2, y2, rcond=None)[0]
                        runs_rp[key].append(_sign(float(r1p[::2].mean() - r1p[1::2].mean())) *
                                            _sign(float(r2p[1::2].mean() - r2p[::2].mean())))

                        # Resid both
                        Xb1 = np.column_stack([Xp1, sw[:16], sw[1:17]])
                        Xb2 = np.column_stack([Xp2, sw[17:33], sw[18:34]])
                        r1b = y1 - Xb1 @ np.linalg.lstsq(Xb1, y1, rcond=None)[0]
                        r2b = y2 - Xb2 @ np.linalg.lstsq(Xb2, y2, rcond=None)[0]
                        runs_rb[key].append(_sign(float(r1b[::2].mean() - r1b[1::2].mean())) *
                                            _sign(float(r2b[1::2].mean() - r2b[::2].mean())))

    def agg(runs: dict) -> tuple[int, float]:
        by_d = defaultdict(list)
        for k in sorted(runs):
            by_d[k[0][:8]].append(k)
        days = [d for d, ks in sorted(by_d.items()) if len(ks) >= 10 and sum(len(runs[k]) for k in ks) >= 20]
        nw = sum(len(runs[k]) for d in days for k in by_d[d])
        dm = []
        for d in days:
            ks = by_d[d]
            tgs = {k[0] for k in ks}
            pt = {t: sum(1 for k in ks if k[0] == t) for t in tgs}
            dm.append(sum(np.mean(runs[k]) / (len(tgs) * pt[k[0]]) for k in ks))
        return int(nw), float(np.mean(dm))

    nw, sr = agg(runs_raw)
    _, sp = agg(runs_rp)
    _, sb = agg(runs_rb)
    dg_a = np.asarray(dgs, float)
    dp_a = np.asarray(dps, float)
    r_gp = float(np.corrcoef(dg_a, dp_a)[0, 1])
    return {
        "n_windows": float(nw),
        "score_raw": sr,
        "score_resid_ppeak": sp,
        "score_resid_both": sb,
        "r_gap_p": r_gp,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s243c-dir", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()
    for fn, exp in EXPECTED_SHA.items():
        got = sha256(args.s243c_dir / fn)
        if got != exp:
            raise ValueError(f"SHA mismatch for {fn}: {got}")

    res = json.loads(args.results.read_text(encoding="utf-8"))
    chk1 = verify_part1(args.s243c_dir)
    print("verify_part1 done", flush=True)
    chk2 = verify_part2(args.s243c_dir)
    print("verify_part2 done", flush=True)

    refs = {
        "a_prev": res["part1"]["test1a"]["dur_model"]["a_prev"]["mean"],
        "a_next": res["part1"]["test1a"]["dur_model"]["a_next"]["mean"],
        "a_next_short": res["part1"]["test1b_bands"]["short"]["a_next"]["mean"],
        "a_next_long": res["part1"]["test1b_bands"]["long"]["a_next"]["mean"],
        "n_windows": float(res["part2"]["test2b"]["score_raw"]["n_windows"]),
        "score_raw": res["part2"]["test2b"]["score_raw"]["mean"],
        "score_resid_ppeak": res["part2"]["test2b"]["score_resid_ppeak"]["mean"],
        "score_resid_both": res["part2"]["test2b"]["score_resid_both"]["mean"],
        "r_gap_p": res["part2"]["test2c_corr"]["pooled"]["r_gap_p"],
    }
    got = {**chk1, **chk2}
    max_diff = 0.0
    for k in refs:
        d = abs(got[k] - refs[k])
        max_diff = max(max_diff, d)
        print(f"CHECK {k:18s}: score={refs[k]:+.12f} check={got[k]:+.12f} diff={d:.3e}")
    print(f"MAX ABS DIFF: {max_diff:.3e}")
    if max_diff >= 1e-9:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
