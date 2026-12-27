#!/usr/bin/env python3
"""Independent zero-import verifier for norway-s101b-cross-ocean-buzz-timing.

Does NOT import score.py. Independently reads IsojunnoMiller_2018_btab.csv from
S101B Data_Sheet_1.ZIP and checks 10 headline quantities via numpy lstsq.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import json
import math
import os
import zipfile

import numpy as np

ZIP_SHA = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
MEMBER = "IsojunnoMiller_2018_btab.csv"
BAD = {"", "NA", "NaN", "nan", "Inf", "-Inf", "inf", "-inf"}


def pf(s: str | None) -> float | None:
    if s is None or s in BAD:
        return None
    v = float(s)
    return v if math.isfinite(v) else None


def fe_lstsq(recs: list[dict], cols: list[str], ykey: str, mode: str = "ind") -> dict[str, float]:
    groups = collections.defaultdict(list)
    days = collections.Counter()
    inds = collections.Counter()
    for r in recs:
        groups[r["ind"]].append(r)
        inds[r["ind"]] += 1
        days[r["day"]] += 1
    xs, ys = [], []
    for ind, rs in sorted(groups.items()):
        if len(rs) < 2:
            continue
        if mode == "ind":
            w = np.full(len(rs), 1.0 / inds[ind])
        elif mode == "day":
            w = np.full(len(rs), 1.0 / days[rs[0]["day"]])
        else:
            w = np.ones(len(rs))
        sw = np.sqrt(w)
        Xm = np.array([[r[c] for c in cols] for r in rs], dtype=np.float64)
        ym = np.array([r[ykey] for r in rs], dtype=np.float64)
        Xm = Xm - (w @ Xm) / w.sum()
        ym = ym - (w @ ym) / w.sum()
        xs.append(Xm * sw[:, None])
        ys.append(ym * sw)
    X = np.vstack(xs)
    y = np.concatenate(ys)
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return {c: float(b[i]) for i, c in enumerate(cols)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--zip-path", default=os.environ.get("S101B_ZIP", ""))
    ap.add_argument("--results-json", required=True)
    args = ap.parse_args()
    if not args.zip_path:
        raise SystemExit("Provide --zip-path or S101B_ZIP.")

    digest = hashlib.sha256(open(args.zip_path, "rb").read()).hexdigest()
    assert digest == ZIP_SHA, f"Digest mismatch: {digest}"

    with zipfile.ZipFile(args.zip_path) as zf:
        txt = zf.read(MEMBER).decode("utf-8-sig")
    by_ind = collections.defaultdict(list)
    for row in csv.DictReader(io.StringIO(txt)):
        if pf(row.get("sfromtot")) is not None:
            by_ind[row["ind"]].append(row)

    recs = []
    for ind, rs in sorted(by_ind.items()):
        rs.sort(key=lambda r: float(r["sfromtot"]))
        for k in range(len(rs) - 1):
            a, b = rs[k], rs[k + 1]
            vals = [
                pf(a.get("sfromtot")), pf(b.get("sfromtot")),
                pf(a.get("duration")), pf(a.get("pausedurl")), pf(b.get("IBI")),
                pf(a.get("depth_mean")), pf(b.get("depth_mean")),
                pf(a.get("odba_rms")), pf(a.get("vspeed_mean")),
                pf(a.get("pitch_var")), pf(a.get("head_var")),
                pf(a.get("rMax")), pf(a.get("repChange")),
            ]
            if any(v is None for v in vals):
                continue
            sa, sb, dur, pause, ibi_n, da, db, odba, vs, pv, hv, rmax, repc = vals
            if dur <= 0 or pause < 0 or odba <= 0 or pv < 0 or hv < 0 or rmax < 0 or repc < 0 or ibi_n <= 0:
                continue
            ttnb = pause + ibi_n
            if ttnb <= 0 or ttnb > 600.0:
                continue
            recs.append({
                "ind": ind,
                "day": ind[:8],
                "filt": a.get("filtBool1", "").strip().upper() == "TRUE",
                "log_ttnb": math.log(ttnb),
                "log_next_ibi": math.log(ibi_n),
                "log_pause01": math.log(pause + 0.1),
                "log_dur": math.log1p(dur),
                "log_rmax": math.log1p(rmax),
                "log_repc": math.log1p(repc),
                "depth_m": da,
                "log_odba": math.log(odba),
                "abs_vs": abs(vs),
                "log_pv": math.log(pv + 1e-4),
                "log_hv": math.log(hv + 1e-4),
                "log_djump": math.log1p(abs(db - da)),
                "pausedurl": pause,
                "dur_n": pf(b.get("duration")),
                "rmax_n": pf(b.get("rMax")),
                "repc_n": pf(b.get("repChange")),
            })

    p4 = []
    for r in recs:
        if r["dur_n"] is not None and r["dur_n"] > 0 and r["rmax_n"] is not None and r["rmax_n"] >= 0 and r["repc_n"] is not None and r["repc_n"] >= 0:
            p4.append(dict(r, ldn=math.log1p(r["dur_n"]), lrn=math.log1p(r["rmax_n"]), lcn=math.log1p(r["repc_n"])))
    for src, dst in [("log_dur", "zd_k"), ("log_rmax", "zr_k"), ("log_repc", "zc_k"), ("ldn", "zd_n"), ("lrn", "zr_n"), ("lcn", "zc_n")]:
        arr = np.array([r[src] for r in p4], dtype=np.float64)
        mu, sd = float(arr.mean()), float(arr.std(ddof=0))
        for r, v in zip(p4, arr):
            r[dst] = (v - mu) / sd

    p1_cols = ["depth_m", "log_dur", "log_rmax", "log_repc", "log_odba", "abs_vs", "log_pv", "log_hv"]
    p3_cols = ["log_ttnb", "log_dur", "log_rmax", "log_repc", "depth_m", "log_odba", "abs_vs", "log_pv", "log_hv"]
    p4_cols = ["zd_k", "zr_k", "zc_k", "depth_m", "log_odba", "abs_vs", "log_pv", "log_hv"]

    ref = json.load(open(args.results_json, encoding="utf-8"))

    checks = [
        ("n_eligible_pairs", float(len(recs)), float(ref["counts"]["eligible_pairs"])),
        ("P1_ttnb_depth_m", fe_lstsq(recs, p1_cols, "log_ttnb", "ind")["depth_m"], ref["primary"]["P1_log_ttnb"]["beta"]["depth_m"]),
        ("P1_ttnb_log_dur", fe_lstsq(recs, p1_cols, "log_ttnb", "ind")["log_dur"], ref["primary"]["P1_log_ttnb"]["beta"]["log_dur"]),
        ("P1_ibi_depth_m", fe_lstsq(recs, p1_cols, "log_next_ibi", "ind")["depth_m"], ref["primary"]["P1_log_next_ibi"]["beta"]["depth_m"]),
        ("P2_pause01_log_dur", fe_lstsq(recs, p1_cols, "log_pause01", "ind")["log_dur"], ref["primary"]["P2_log_pause01"]["beta"]["log_dur"]),
        ("P3_djump_log_ttnb", fe_lstsq(recs, p3_cols, "log_djump", "ind")["log_ttnb"], ref["primary"]["P3_log_djump"]["beta"]["log_ttnb"]),
        ("P3_djump_log_dur", fe_lstsq(recs, p3_cols, "log_djump", "ind")["log_dur"], ref["primary"]["P3_log_djump"]["beta"]["log_dur"]),
        ("P4_dur_to_dur", fe_lstsq(p4, p4_cols, "zd_n", "ind")["zd_k"], ref["primary"]["P4_dur"]["beta"]["z_log_dur_k"]),
        ("S2_filt_ttnb_depth_m", fe_lstsq([r for r in recs if r["filt"]], p1_cols, "log_ttnb", "ind")["depth_m"], ref["sensitivities"]["S2_FILT_TRUE"]["log_ttnb"]["beta"]["depth_m"]),
        ("S6_day_pause01_log_dur", fe_lstsq(recs, p1_cols, "log_pause01", "day")["log_dur"], ref["sensitivities"]["S6_DAY_EQ"]["log_pause01"]["beta"]["log_dur"]),
    ]

    max_diff = 0.0
    for name, got, exp in checks:
        diff = abs(got - exp)
        max_diff = max(max_diff, diff)
        print(f"  {name}: check={got:.15g} ref={exp:.15g} diff={diff:.3e}")
    print(f"CHECKED {len(checks)} quantities | MAX ABS DIFF: {max_diff:.3e}")
    assert max_diff < 1e-12, f"Diff exceeded 1e-12: {max_diff}"


if __name__ == "__main__":
    main()
