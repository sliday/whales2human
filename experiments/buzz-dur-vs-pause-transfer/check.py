#!/usr/bin/env python3
"""Independent checker for experiments/buzz-dur-vs-pause-transfer/score.py.

Zero imports from score.py. Independently recomputes CETI 2024 buzz_dur &
post_pause contrasts (speed3d, vspeed), unit-FE OLS slopes, and Azores
sw17_196a buzz_dur v_abs_buzz and dpitch_buzz against results.json.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy.io as sio


def num(s: str | None) -> float | None:
    if s is None or s == "":
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def ma_loop(arr: np.ndarray, half: int) -> np.ndarray:
    n = len(arr)
    out = np.zeros(n, dtype=np.float64)
    for k in range(-half, half + 1):
        out += arr[np.clip(np.arange(n) + k, 0, n - 1)]
    return out / float(2 * half + 1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ceti", type=Path, required=True)
    ap.add_argument("--sw17-dir", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    rows = []
    with args.ceti.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            bd, pb, sp = num(r["buzz_duration_s"]), num(r["post_buzz_pause_s"]), num(r["speed_3d_mps"])
            if None in (bd, pb, sp):
                continue
            rows.append((r["unit_id"], bd, pb, sp, num(r["vertical_speed_mps"])))

    md = 0.0
    for key, idx, cut in [("ceti_buzz_dur", 1, 5.0), ("ceti_post_pause", 2, 3.0)]:
        lo: dict[str, list] = defaultdict(list)
        hi: dict[str, list] = defaultdict(list)
        for rw in rows:
            (lo if rw[idx] <= cut else hi)[rw[0]].append(rw)
        units = sorted(set(lo) & set(hi))
        d_sp = float(np.mean([np.mean([x[3] for x in hi[u]]) - np.mean([x[3] for x in lo[u]]) for u in units]))
        d_vs = float(np.mean([np.mean([x[4] for x in hi[u] if x[4] is not None]) - np.mean([x[4] for x in lo[u] if x[4] is not None]) for u in units]))
        for nm, got, exp in [("speed3d", d_sp, ref[key]["d_speed3d"]["mean"]), ("vspeed", d_vs, ref[key]["d_vspeed"]["mean"])]:
            err = abs(got - exp); md = max(md, err)
            print(f"CHECK {key:15s} {nm:7s}: {got:+.12f} vs {exp:+.12f} (diff={err:.3e})")

    units = sorted({r[0] for r in rows})
    um = {u: i for i, u in enumerate(units)}
    xm = np.zeros((len(rows), len(units) + 2), dtype=np.float64)
    yv = np.zeros(len(rows), dtype=np.float64)
    for i, (u, bd, pb, sp, _) in enumerate(rows):
        xm[i, um[u]] = 1.0
        xm[i, len(units)] = 1.0 if bd > 5.0 else 0.0
        xm[i, len(units) + 1] = 1.0 if pb > 3.0 else 0.0
        yv[i] = sp
    bt, *_ = np.linalg.lstsq(xm, yv, rcond=None)
    for nm, got, exp in [
        ("beta_buzz_dur", float(bt[len(units)]), ref["ceti_g1_unit_fe_ols"]["beta_buzz_dur"]),
        ("beta_post_pause", float(bt[len(units) + 1]), ref["ceti_g1_unit_fe_ols"]["beta_post_pause"]),
    ]:
        err = abs(got - exp); md = max(md, err)
        print(f"CHECK OLS             {nm:15s}: {got:+.12f} vs {exp:+.12f} (diff={err:.3e})")

    wh = sio.loadmat(args.sw17_dir / "sw17_196a_data.mat", simplify_cells=True)["whale"]
    dv = sio.loadmat(args.sw17_dir / "sw17_196a_dive.mat", simplify_cells=True)["diving"]
    lo_az, hi_az = [], []
    for w, d in zip(wh, dv):
        t = np.asarray(w["CLreg"], dtype=np.float64).ravel()
        bs = np.asarray(w["buzz_start"], dtype=np.float64).ravel()
        be = np.asarray(w["buzz_end"], dtype=np.float64).ravel()
        p = np.asarray(d["depth_data"], dtype=np.float64).ravel()
        pitch = np.asarray(d["pitch_data"], dtype=np.float64).ravel()
        fs = float(np.asarray(d["depth_fs"]).flat[0])
        ds = float(np.asarray(d["dive_start"]).flat[0])
        de = ds + (len(pitch) - 1) / fs
        if not np.all(np.isfinite(pitch)) or len(t) == 0:
            continue
        k1 = max(1, int(round(fs)))
        pp = np.pad(p, (k1, k1), mode="edge")
        va = np.abs(pp[2 * k1 :] - pp[:-2 * k1]) / (2.0 * k1 / fs)
        dp = pitch - ma_loop(pitch, k1)
        for a, b in zip(bs, be):
            a, b = float(a), float(b)
            if not (math.isfinite(a) and math.isfinite(b) and b > a and a >= ds and b <= de):
                continue
            ix = int(np.searchsorted(t, b, side="right"))
            if ix >= len(t) or not (0.0 <= float(t[ix] - b) <= 60.0):
                continue
            i0 = max(0, int(math.ceil((a - ds) * fs)))
            i1 = min(len(p) - 1, int(math.floor((b - ds) * fs)))
            if i1 < i0:
                continue
            item = (float(np.mean(va[i0 : i1 + 1])), math.sqrt(float(np.mean(dp[i0 : i1 + 1] ** 2))))
            (lo_az if (b - a) <= 5.0 else hi_az).append(item)
    assert len(lo_az) == ref["azores_g2_buzzes"]["buzz_dur"]["n_lo"]
    assert len(hi_az) == ref["azores_g2_buzzes"]["buzz_dur"]["n_hi"]
    for ci, nm in enumerate(("v_abs", "dpitch")):
        got = float(np.mean([x[ci] for x in hi_az]) - np.mean([x[ci] for x in lo_az]))
        exp = ref["azores_g2_buzzes"]["buzz_dur"][f"ev_d_{nm}"]
        err = abs(got - exp); md = max(md, err)
        print(f"CHECK AZ buzz_dur     ev_d_{nm:8s}: {got:+.12f} vs {exp:+.12f} (diff={err:.3e})")

    print(f"MAX ABS DIFF: {md:.3e}")
    assert md < 1e-9, f"Diff exceeded 1e-9: {md}"


if __name__ == "__main__":
    main()
