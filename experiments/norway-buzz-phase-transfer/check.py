#!/usr/bin/env python3
"""Independent verification for experiments/norway-buzz-phase-transfer.

Zero imports from score.py. Independently recomputes Test 1 (abs_vspeed diff),
Test 2 (odba_rms diff), and Test 3 (log_pause 3-phase term - plat diff) and
asserts agreement with results.json to < 1e-9.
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
import scipy.io


def _sha(p: Path) -> str:
    return hashlib.file_digest(p.open("rb"), "sha256").hexdigest()


def _pf(v: str | None) -> float | None:
    if v is None or v in ("", "NA", "NaN"):
        return None
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def _fe(rows: list[dict], yk: str, xks: list[str]) -> np.ndarray:
    g = defaultdict(list)
    for r in rows:
        g[r["t"]].append(r)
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
    ap.add_argument("--s243c-dir", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    assert _sha(args.s243c_dir / "Data_Sheet_1.ZIP") == res["checksums"]["Data_Sheet_1.ZIP"]
    assert _sha(args.s243c_dir / "data_sheet_2.zip") == res["checksums"]["data_sheet_2.zip"]
    assert _sha(args.s243c_dir / "data_sheet_3.zip") == res["checksums"]["data_sheet_3.zip"]

    unpacked = args.s243c_dir / "unpacked"
    by_t = defaultdict(list)
    with (unpacked / "IsojunnoMiller_2018_btab.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("ind") and r["ind"] != "NA":
                by_t[r["ind"]].append(r)

    r2 = []
    for tg in sorted(by_t):
        mp = unpacked / f"C_table_{tg}.mat"
        if not mp.exists():
            continue
        st = np.asarray(scipy.io.loadmat(str(mp), simplify_cells=True)["sfromtot"], dtype=float).ravel()
        st = np.sort(st[np.isfinite(st)])
        for r in by_t[tg]:
            vals = [_pf(r.get(k)) for k in ("sfromtot", "duration", "odba_rms", "vspeed_mean", "pitch_var", "head_var", "depth_mean", "pausedurl")]
            if any(x is None for x in vals):
                continue
            t0, dur, odba, vspd, pv, hv, dep, pa = vals
            if dur <= 0.0 or pa < 0.0:
                continue
            i0, i1 = np.searchsorted(st, [t0, t0 + dur + 0.01])
            cl = st[i0:i1]
            if len(cl) < 6:
                continue
            ici = np.diff(cl)
            cl = np.r_[cl[0], cl[1:][ici > 0]]
            ici = np.diff(cl)
            n_i = len(ici)
            if n_i < 5:
                continue
            med = np.empty(n_i, dtype=float)
            med[0] = float(np.median(ici[:3]))
            med[1] = float(np.median(ici[:4]))
            med[2 : n_i - 2] = np.median(np.lib.stride_tricks.sliding_window_view(ici, 5), axis=1)
            med[n_i - 2] = float(np.median(ici[n_i - 4 :]))
            med[n_i - 1] = float(np.median(ici[n_i - 3 :]))
            rate = 1.0 / med
            tm = 0.5 * (cl[:-1] + cl[1:])
            hi = np.flatnonzero(rate >= 0.75 * np.percentile(rate, 90))
            if len(hi) == 0:
                continue
            rm, pl, te, pr = float(tm[hi[0]] - cl[0]), float(tm[hi[-1]] - tm[hi[0]]), float(cl[-1] - tm[hi[-1]]), float(cl[-1] - tm[hi[0]])
            if rm > 0.0 and pr > 0.0:
                r2.append(
                    {
                        "t": tg,
                        "lr": math.log(rm),
                        "lpr": math.log(pr),
                        "lpl": math.log(pl) if pl > 0.0 else None,
                        "lte": math.log(te) if te > 0.0 else None,
                        "dep": dep,
                        "lpa": math.log1p(pa),
                        "avs": abs(vspd),
                        "odba": odba,
                    }
                )
    r3 = [dict(r) for r in r2 if r["lpl"] is not None and r["lte"] is not None]
    _z(r2, ["lr", "lpr", "dep", "lpa"])
    _z(r3, ["lr", "lpl", "lte", "dep", "lpa"])

    b1 = _fe(r2, "avs", ["z_lr", "z_lpr", "z_dep", "z_lpa"])
    b2 = _fe(r2, "odba", ["z_lr", "z_lpr", "z_dep", "z_lpa"])
    b3 = _fe(r3, "lpa", ["z_lr", "z_lpl", "z_lte", "z_dep"])

    p = res["primary_075"]
    diffs = {
        "t1_diff": abs(float(b1[1] - b1[0]) - p["test1_abs_vspeed"]["diff"]["est"]),
        "t2_odba_diff": abs(float(b2[1] - b2[0]) - p["test2_maneuver"]["odba_rms"]["diff"]["est"]),
        "t3_diff": abs(float(b3[2] - b3[1]) - p["test3_log_pause_3phase"]["diff"]["est"]),
    }
    mx = max(diffs.values())
    print("DIFFS:", {k: f"{v:.3e}" for k, v in diffs.items()})
    print(f"MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-9, f"Check failed: {mx}"


if __name__ == "__main__":
    main()
