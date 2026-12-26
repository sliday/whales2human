#!/usr/bin/env python3
"""Independent checker for experiments/s590z-buzz-braking-regimes/score.py.

Zero imports from score.py. Independently recomputes DSWP primary contrasts
(braking, speed3d, vspeed, roll_deg, dir_flip, depth) and CETI 2024 contrasts
(speed3d, roll_deg, depth) against results.json.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


def num(s: str | None) -> float | None:
    if s is None or s == "":
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s590z-dir", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    max_d = {}
    with (args.s590z_dir / "trajectory_index.csv").open("r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            v = num(r["max_depth_m"])
            if v is not None:
                max_d[r["dive_id"]] = v

    d_lo: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    d_hi: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    ns = nl = 0
    with (args.s590z_dir / "buzz_events.csv").open("r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            bd = num(r["buzz_duration_s"]); pb = num(r["post_buzz_pause_s"]); dp = num(r["avg_depth_m"])
            md = max_d.get(r["dive_id"])
            if None in (bd, pb, dp, md):
                continue
            tg = bd + pb
            if 5.0 < tg <= 8.0:
                bucket = d_lo[r["individual_id"]]; ns += 1
            elif tg > 8.0:
                bucket = d_hi[r["individual_id"]]; nl += 1
            else:
                continue
            pv, qv = num(r["pre_buzz_vertical_velocity_m_s"]), num(r["post_buzz_vertical_velocity_m_s"])
            if pv is not None and qv is not None:
                bucket["braking"].append(abs(qv) - abs(pv))
            for col, k in [("avg_speed_3d_m_s", "speed3d"), ("avg_vertical_speed_m_s", "vspeed"), ("avg_roll_speed_deg_s", "roll_deg"), ("avg_depth_m", "depth")]:
                v = num(r[col])
                if v is not None:
                    bucket[k].append(v)
            b0, b1 = num(r["vertical_direction_before"]), num(r["vertical_direction_after"])
            if b0 is not None and b1 is not None:
                bucket["dir_flip"].append(1.0 if b0 != b1 else 0.0)

    assert ns == ref["dswp_primary"]["n_lo"] and nl == ref["dswp_primary"]["n_hi"]
    grps = sorted(set(d_lo) & set(d_hi))
    md_err = 0.0
    for k in ("braking", "speed3d", "vspeed", "roll_deg", "dir_flip", "depth"):
        diffs = [float(np.mean(d_hi[g][k]) - np.mean(d_lo[g][k])) for g in grps if d_lo[g][k] and d_hi[g][k]]
        got = float(np.mean(diffs))
        exp = ref["dswp_primary"][f"d_{k}"]["mean"]
        err = abs(got - exp); md_err = max(md_err, err)
        print(f"CHECK DSWP d_{k:8s}: {got:+.12f} vs {exp:+.12f} (diff={err:.3e})")

    c_lo: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    c_hi: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    cns = cnl = 0
    with (args.s590z_dir / "ceti2024_buzz_features.csv").open("r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            bd = num(r["buzz_duration_s"]); pb = num(r["post_buzz_pause_s"]); dp = num(r["depth_mean_m"]); md = num(r["depth_max_dive_m"])
            if None in (bd, pb, dp, md):
                continue
            tg = bd + pb
            if 5.0 < tg <= 8.0:
                bucket = c_lo[r["unit_id"]]; cns += 1
            elif tg > 8.0:
                bucket = c_hi[r["unit_id"]]; cnl += 1
            else:
                continue
            v = num(r["speed_3d_mps"])
            if v is not None: bucket["speed3d"].append(v)
            rr = num(r["roll_speed_radps"])
            if rr is not None: bucket["roll_deg"].append(rr * 180.0 / math.pi)
            bucket["depth"].append(dp)
    assert cns == ref["ceti_primary"]["n_lo"] and cnl == ref["ceti_primary"]["n_hi"]
    cgrps = sorted(set(c_lo) & set(c_hi))
    for k in ("speed3d", "roll_deg", "depth"):
        diffs = [float(np.mean(c_hi[g][k]) - np.mean(c_lo[g][k])) for g in cgrps if c_lo[g][k] and c_hi[g][k]]
        got = float(np.mean(diffs))
        exp = ref["ceti_primary"][f"d_{k}"]["mean"]
        err = abs(got - exp); md_err = max(md_err, err)
        print(f"CHECK CETI d_{k:8s}: {got:+.12f} vs {exp:+.12f} (diff={err:.3e})")

    print(f"MAX ABS DIFF: {md_err:.3e}")
    assert md_err < 1e-9, f"Diff exceeded 1e-9: {md_err}"


if __name__ == "__main__":
    main()
