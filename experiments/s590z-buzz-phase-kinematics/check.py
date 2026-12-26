#!/usr/bin/env python3
"""Independent verification for experiments/s590z-buzz-phase-kinematics.

Zero imports from score.py. Independently recomputes DSWP and CETI 2-phase FE
(beta_ramp, beta_post_ramp, diff) on speed_3d and DSWP 3-phase FE (beta_ramp,
beta_plat, beta_term) and asserts agreement with results.json to < 1e-9.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


def _sha(p: Path) -> str:
    return hashlib.file_digest(p.open("rb"), "sha256").hexdigest()


def _flt(v: str | None) -> float | None:
    if v is None or v == "":
        return None
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def _fe(rows: list[dict], yk: str, xks: list[str]) -> np.ndarray:
    g = defaultdict(list)
    for r in rows:
        g[r["g"]].append(r)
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
    ap.add_argument("--dswp", required=True, type=Path)
    ap.add_argument("--ceti", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    assert _sha(args.dswp) == res["checksums"]["buzz_events.csv"]
    assert _sha(args.ceti) == res["checksums"]["ceti2024_buzz_features.csv"]

    d_rows = []
    with args.dswp.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            vals = [_flt(r.get(k)) for k in ("ramp_up_duration_s", "plateau_duration_s", "terminal_duration_s", "buzz_duration_s", "avg_speed_3d_m_s", "avg_vertical_speed_m_s", "avg_roll_speed_deg_s", "post_buzz_pause_s", "avg_depth_m")]
            if any(x is None for x in vals):
                continue
            rm, pl, tm, bd, sp, vs, rl, pa, dp = vals
            pr = bd - rm
            if rm <= 0 or pl <= 0 or tm <= 0 or pr <= 0 or pa < 0:
                continue
            d_rows.append({"g": r["individual_id"], "sp": sp, "lr": math.log(rm), "lpr": math.log(pr), "lpl": math.log(pl), "ltm": math.log(tm), "dp": dp, "lpa": math.log1p(pa)})

    c_rows = []
    with args.ceti.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("has_kinematics") != "True":
                continue
            vals = [_flt(r.get(k)) for k in ("ramp_up_duration_s", "buzz_duration_s", "speed_3d_mps", "vertical_speed_mps", "roll_speed_radps", "post_buzz_pause_s", "depth_mean_m")]
            if any(x is None for x in vals):
                continue
            rm, bd, sp, vs, rl, pa, dp = vals
            pr = bd - rm
            if rm <= 0 or pr <= 0 or pa < 0:
                continue
            c_rows.append({"g": r["unit_id"], "sp": sp, "lr": math.log(rm), "lpr": math.log(pr), "dp": dp, "lpa": math.log1p(pa)})

    _z(d_rows, ["lr", "lpr", "lpl", "ltm", "dp", "lpa"])
    _z(c_rows, ["lr", "lpr", "dp", "lpa"])

    bd2 = _fe(d_rows, "sp", ["z_lr", "z_lpr", "z_dp", "z_lpa"])
    bc2 = _fe(c_rows, "sp", ["z_lr", "z_lpr", "z_dp", "z_lpa"])
    bd3 = _fe(d_rows, "sp", ["z_lr", "z_lpl", "z_ltm", "z_dp", "z_lpa"])

    d2 = res["dswp_2phase"]["speed_3d"]
    c2 = res["ceti_2phase"]["speed_3d"]
    g1 = res["g1_dswp_3phase"]["speed_3d"]["coefs"]
    diffs = {
        "d_ramp": abs(float(bd2[0]) - d2["coefs"]["z_log_ramp"]["est"]),
        "d_post": abs(float(bd2[1]) - d2["coefs"]["z_log_post_ramp"]["est"]),
        "d_diff": abs(float(bd2[1] - bd2[0]) - d2["diff"]["est"]),
        "c_ramp": abs(float(bc2[0]) - c2["coefs"]["z_log_ramp"]["est"]),
        "c_post": abs(float(bc2[1]) - c2["coefs"]["z_log_post_ramp"]["est"]),
        "c_diff": abs(float(bc2[1] - bc2[0]) - c2["diff"]["est"]),
        "d3_ramp": abs(float(bd3[0]) - g1["z_log_ramp"]["est"]),
        "d3_plat": abs(float(bd3[1]) - g1["z_log_plat"]["est"]),
        "d3_term": abs(float(bd3[2]) - g1["z_log_term"]["est"]),
    }
    mx = max(diffs.values())
    print("DIFFS:", {k: f"{v:.3e}" for k, v in diffs.items()})
    print(f"MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-9, f"Check failed: {mx}"


if __name__ == "__main__":
    main()
