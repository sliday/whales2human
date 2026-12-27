#!/usr/bin/env python3
"""Independent verification checker for azores-t2513-phase-transfer.

Zero imports from score.py. Uses np.linalg.lstsq and scalar aggregation to verify
8 metrics to < 1e-9.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy.io

EXPECTED_SHA = "d62e28bd05bfb7c9d1ede1f973c5716268e57d3ee0993db7f5824ea7428954a2"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check_stream(bz: np.ndarray, field: str) -> dict[str, float]:
    D = np.column_stack((np.ones(16), np.arange(16.0)))
    C = np.array([1.0, -4.0, 6.0, -4.0, 1.0]) / 16.0
    runs_p = defaultdict(list)
    runs_l = defaultdict(list)
    runs_o = defaultdict(list)
    runs_d = defaultdict(list)

    for bi, b in enumerate(bz):
        cl = np.asarray(b[field], float).ravel()
        if cl.ndim != 1 or len(cl) < 73 or not np.isfinite(cl).all():
            continue
        dv = int(np.asarray(b["dive_no"]).ravel()[0])
        gp = np.diff(cl)
        cuts = np.r_[0, np.flatnonzero((gp <= 0.0) | (gp > 0.200)) + 1, len(cl)]
        for a, c in zip(cuts[:-1], cuts[1:]):
            if c - a < 73 or cl[c - 1] - cl[a] < 3.0:
                continue
            fi, ei = np.searchsorted(cl[a:c], [cl[a] + 0.500, cl[c - 1] - 0.500]) + a
            for w0 in range(fi, ei - 33, 34):
                lg = gp[w0 : w0 + 33]
                if not np.all((lg >= 0.012) & (lg <= 0.100)):
                    continue
                logs = np.log(lg)
                h1, h2 = logs[:16], logs[17:]
                r1 = h1 - D @ np.linalg.lstsq(D, h1, rcond=None)[0]
                r2 = h2 - D @ np.linalg.lstsq(D, h2, rcond=None)[0]
                d1 = float(r1[::2].mean() - r1[1::2].mean())
                d2 = float(r2[1::2].mean() - r2[::2].mean())
                s1 = 0 if abs(d1) <= 0.005 else (1 if d1 > 0 else -1)
                s2 = 0 if abs(d2) <= 0.005 else (1 if d2 > 0 else -1)
                rk = (dv, bi, int(a))
                runs_p[rk].append(float(s1 * s2))

                v1, v2 = float((r1 * r1).mean()), float((r2 * r2).mean())
                pr1 = np.array([float((r1[:-k] * r1[k:]).mean()) / v1 if v1 > 1e-20 else 0.0 for k in range(2, 7)])
                pr2 = np.array([float((r2[:-k] * r2[k:]).mean()) / v2 if v2 > 1e-20 else 0.0 for k in range(2, 7)])
                runs_l[rk].append(0.5 * float(C @ pr1 + C @ pr2))

                om = False
                for i in range(2, 31):
                    nb = np.r_[lg[i - 2 : i], lg[i + 1 : i + 3]]
                    if nb.max() / nb.min() <= 1.20 and 1.85 <= lg[i] / np.median(nb) <= 2.15:
                        om = True
                        break
                if not om:
                    runs_o[rk].append(float(s1 * s2))

                if s1 * s2 == 1:
                    g1, g2 = lg[:16], lg[17:]
                    sp = int(s1 > 0)
                    dd1 = float(np.median(g1[sp::2]))
                    dd2 = float(np.median(g2[1 - sp :: 2]))
                    pp1 = float(np.median(g1.reshape(-1, 2).sum(axis=1)))
                    pp2 = float(np.median(g2.reshape(-1, 2).sum(axis=1)))
                    if max(pp1, pp2) / min(pp1, pp2) >= 1.15:
                        ldr = math.log(dd2 / dd1)
                        runs_d[rk].append(abs(ldr - math.log(pp2 / pp1)) - abs(ldr))

    def dmean(rd: dict) -> tuple[int, int, float]:
        bd = defaultdict(list)
        for rk in sorted(rd):
            bd[rk[0]].append(rk)
        ds = sorted(bd)
        nw = sum(len(rd[rk]) for d in ds for rk in bd[d])
        return nw, len(ds), float(np.mean([np.mean([np.mean(rd[rk]) for rk in bd[d]]) for d in ds]))

    nw, nd, sc = dmean(runs_p)
    _, _, lg_m = dmean(runs_l)
    _, _, om_m = dmean(runs_o)
    _, _, df_m = dmean(runs_d)
    return {"nwin": float(nw), "ndives": float(nd), "score": sc, "lag": lg_m, "omit": om_m, "diff_fp": df_m}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--buzz-mat", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()
    if sha256(args.buzz_mat) != EXPECTED_SHA:
        raise ValueError("SHA mismatch")
    res = json.loads(args.results.read_text(encoding="utf-8"))
    bz = scipy.io.loadmat(str(args.buzz_mat), simplify_cells=True)["buzz"]
    c1 = check_stream(bz, "CLbz")
    c60 = check_stream(bz, "CLbz60")

    refs = {
        "clbz_nwin": float(res["clbz"]["primary"]["n_windows"]),
        "clbz_ndives": float(res["clbz"]["primary"]["n_dives"]),
        "clbz_score": res["clbz"]["primary"]["mean"],
        "clbz_lag": res["clbz"]["lag"]["mean"],
        "clbz_omit_score": res["clbz"]["omission_clean"]["mean"],
        "clbz_diff_fp": res["clbz"]["delay"]["diff_fp"]["mean"],
        "clbz60_nwin": float(res["clbz60"]["primary"]["n_windows"]),
        "clbz60_score": res["clbz60"]["primary"]["mean"],
    }
    got = {
        "clbz_nwin": c1["nwin"],
        "clbz_ndives": c1["ndives"],
        "clbz_score": c1["score"],
        "clbz_lag": c1["lag"],
        "clbz_omit_score": c1["omit"],
        "clbz_diff_fp": c1["diff_fp"],
        "clbz60_nwin": c60["nwin"],
        "clbz60_score": c60["score"],
    }
    mx = 0.0
    for k in refs:
        d = abs(got[k] - refs[k])
        mx = max(mx, d)
        print(f"CHECK {k:16s}: score={refs[k]:+.12f} check={got[k]:+.12f} diff={d:.3e}")
    print(f"MAX ABS DIFF: {mx:.3e}")
    if mx >= 1e-9:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
