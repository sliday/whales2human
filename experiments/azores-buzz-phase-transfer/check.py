#!/usr/bin/env python3
"""Independent verification for experiments/azores-buzz-phase-transfer.

Zero imports from score.py. Independently recomputes Test 1 (vertical_speed FE
diff), Test 2 (abs_dpitch FE diff), and Test 3 (log_pause 3-phase FE
term - plat diff) and asserts agreement with results.json to < 1e-9.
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


def _sha(p: Path) -> str:
    return hashlib.file_digest(p.open("rb"), "sha256").hexdigest()


def _fe(rows: list[dict], yk: str, xks: list[str]) -> np.ndarray:
    g = defaultdict(list)
    for r in rows:
        g[r["d"]].append(r)
    ys, xs = [], []
    for k in sorted(g):
        ds = g[k]
        if len(ds) < 2:
            continue
        y = np.array([d[yk] for d in ds], dtype=float)
        x = np.column_stack([np.array([d[c] for d in ds], dtype=float) for c in xks])
        ys.append(y - y.mean())
        xs.append(x - x.mean(axis=0))
    b, *_ = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)
    return b


def _z(rows: list[dict], cols: list[str]) -> None:
    for c in cols:
        a = np.array([r[c] for r in rows], dtype=float)
        mu, sd = float(a.mean()), float(a.std(ddof=0))
        for r in rows:
            r[f"z_{c}"] = (r[c] - mu) / sd


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--buzz", required=True, type=Path)
    ap.add_argument("--dive", required=True, type=Path)
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    assert _sha(args.buzz) == res["checksums"]["sw17_196a_buzz.mat"]
    assert _sha(args.dive) == res["checksums"]["sw17_196a_dive.mat"]
    assert _sha(args.data) == res["checksums"]["sw17_196a_data.mat"]

    bz = scipy.io.loadmat(str(args.buzz), simplify_cells=True)["buzz"]
    dv = scipy.io.loadmat(str(args.dive), simplify_cells=True)["diving"]
    wh = scipy.io.loadmat(str(args.data), simplify_cells=True)["whale"]

    r2 = []
    for b in bz:
        cl = np.sort(np.asarray(b["CLbz"], dtype=float).ravel())
        cl = cl[np.isfinite(cl)]
        ici = np.diff(cl)
        cl = np.r_[cl[0], cl[1:][ici > 0]]
        ici = np.diff(cl)
        rate = np.array([1.0 / np.median(ici[max(0, i - 2) : min(len(ici), i + 3)]) for i in range(len(ici))])
        tm = 0.5 * (cl[:-1] + cl[1:])
        hi = np.flatnonzero(rate >= 0.75 * np.percentile(rate, 90))
        rm = float(tm[hi[0]] - cl[0])
        pl = float(tm[hi[-1]] - tm[hi[0]])
        te = float(cl[-1] - tm[hi[-1]])
        pr = float(cl[-1] - tm[hi[0]])

        dn = int(b["dive_no"]) - 1
        d = dv[dn]
        be = float(b["end"])
        bs = float(b["start"])
        clreg = np.sort(np.asarray(wh[dn]["CLreg"], dtype=float).ravel())
        af = clreg[np.isfinite(clreg) & (clreg > be)]
        if len(af) == 0:
            continue
        fs = float(d["depth_fs"])
        ds0 = float(d["dive_start"])
        dep = np.asarray(d["depth_data"], dtype=float).ravel()
        pit = np.asarray(d["pitch_data"], dtype=float).ravel()
        i0 = max(0, int(round((bs - ds0) * fs)))
        i1 = min(len(dep), int(round((be - ds0) * fs)))
        dz = np.abs(np.diff(dep[i0:i1])) * fs
        dp = np.abs(np.diff(pit[i0:i1])) * fs
        ok = np.isfinite(dz) & np.isfinite(dp)
        if rm <= 0 or pr <= 0:
            continue
        r2.append(
            {
                "d": str(int(b["dive_no"])),
                "lr": math.log(rm),
                "lpr": math.log(pr),
                "lpl": math.log(pl) if pl > 0 else None,
                "lte": math.log(te) if te > 0 else None,
                "dep": float(b["depth"]),
                "lpa": math.log1p(float(af[0] - be)),
                "vs": float(dz[ok].mean()),
                "ap": float(dp[ok].mean()),
            }
        )
    r3 = [dict(r) for r in r2 if r["lpl"] is not None and r["lte"] is not None]
    _z(r2, ["lr", "lpr", "dep", "lpa"])
    _z(r3, ["lr", "lpl", "lte", "dep", "lpa"])

    b1 = _fe(r2, "vs", ["z_lr", "z_lpr", "z_dep", "z_lpa"])
    b2 = _fe(r2, "ap", ["z_lr", "z_lpr", "z_dep", "z_lpa"])
    b3 = _fe(r3, "lpa", ["z_lr", "z_lpl", "z_lte", "z_dep"])

    p = res["primary_075"]
    diffs = {
        "t1_diff": abs(float(b1[1] - b1[0]) - p["test1_vertical_speed_fe"]["diff"]["est"]),
        "t2_diff": abs(float(b2[1] - b2[0]) - p["test2_abs_dpitch_fe"]["diff"]["est"]),
        "t3_diff": abs(float(b3[2] - b3[1]) - p["test3_log_pause_3phase_fe"]["diff"]["est"]),
    }
    mx = max(diffs.values())
    print("DIFFS:", {k: f"{v:.3e}" for k, v in diffs.items()})
    print(f"MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-9, f"Check failed: {mx}"


if __name__ == "__main__":
    main()
