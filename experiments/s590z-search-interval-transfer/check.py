#!/usr/bin/env python3
"""Independent zero-import verifier for s590z-search-interval-transfer.

Does NOT import score.py. Reads buzz_events.csv directly and checks 10 headline
quantities via numpy.linalg.lstsq.
"""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import os

import numpy as np

CSV_SHA = "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a"
BAD = {"", "NA", "NaN", "nan", "None", "Inf", "-Inf", "inf", "-inf"}


def pf(s: str | None) -> float | None:
    if s is None or s in BAD:
        return None
    v = float(s)
    return v if math.isfinite(v) else None


def fe_lstsq(recs: list[dict], cols: list[str], yk: str, fe: str) -> dict[str, float]:
    ic = collections.Counter(r["ind"] for r in recs)
    grps = collections.defaultdict(list)
    for r in recs:
        grps[r[fe]].append(r)
    xs, ys = [], []
    for _, rs in sorted(grps.items()):
        if len(rs) < 2:
            continue
        w = np.array([1.0 / ic[r["ind"]] for r in rs], dtype=np.float64)
        sw = np.sqrt(w)
        Xm = np.array([[r[c] for c in cols] for r in rs], dtype=np.float64)
        ym = np.array([r[yk] for r in rs], dtype=np.float64)
        Xm = Xm - (w @ Xm) / w.sum()
        ym = ym - (w @ ym) / w.sum()
        xs.append(Xm * sw[:, None])
        ys.append(ym * sw)
    b, *_ = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)
    return {c: float(b[i]) for i, c in enumerate(cols)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv-path", default=os.environ.get("S590Z_BUZZ_CSV", ""))
    ap.add_argument("--results-json", required=True)
    args = ap.parse_args()
    assert hashlib.sha256(open(args.csv_path, "rb").read()).hexdigest() == CSV_SHA

    by_dive = collections.defaultdict(list)
    for r in csv.DictReader(open(args.csv_path, encoding="utf-8-sig")):
        by_dive[r["dive_id"]].append(r)

    recs = []
    for did, rs in sorted(by_dive.items()):
        rs.sort(key=lambda r: float(r["buzz_start_s"]))
        for k in range(len(rs) - 1):
            a, b = rs[k], rs[k + 1]
            vals = [pf(a.get("ramp_up_duration_s")), pf(a.get("plateau_duration_s")),
                    pf(a.get("terminal_duration_s")), pf(a.get("buzz_duration_s")),
                    pf(a.get("post_buzz_pause_s")), pf(a.get("buzz_end_s")),
                    pf(b.get("buzz_start_s")), pf(a.get("avg_depth_m")),
                    pf(a.get("median_click_rate_hz")), pf(a.get("max_click_rate_hz"))]
            if any(v is None for v in vals):
                continue
            ramp, plat, term, dur, pause, tend, tnext, dep, mr, xr = vals
            if min(ramp, plat, term, dur, pause, mr, xr) <= 0:
                continue
            ttnb = tnext - tend
            srch = ttnb - pause
            if ttnb <= 0 or srch <= 0:
                continue
            dn = pf(b.get("buzz_duration_s"))
            rn, pn, tn = pf(b.get("ramp_up_duration_s")), pf(b.get("plateau_duration_s")), pf(b.get("terminal_duration_s"))
            recs.append({
                "ind": a["individual_id"], "dive_id": did,
                "log_next_search": math.log(srch), "log_pause": math.log(pause), "log_ttnb": math.log(ttnb),
                "log1p_ramp": math.log1p(ramp), "log1p_plat": math.log1p(plat), "log1p_term": math.log1p(term),
                "log_dur": math.log1p(dur), "depth_m": dep, "log_mrate": math.log(mr), "log_xrate": math.log(xr),
                "ldn": math.log1p(dn) if (dn and rn and pn and tn and min(dn, rn, pn, tn) > 0) else None,
            })

    cand = [r for r in recs if r["ldn"] is not None]
    dc = collections.Counter(r["dive_id"] for r in cand)
    r4 = [dict(r) for r in cand if dc[r["dive_id"]] >= 2]
    for src, dst in [("log_dur", "zd_k"), ("ldn", "zd_n")]:
        arr = np.array([r[src] for r in r4], dtype=np.float64)
        mu, sd = float(arr.mean()), float(arr.std(ddof=0))
        for r, v in zip(r4, arr):
            r[dst] = (v - mu) / sd

    pcols = ["log1p_ramp", "log1p_plat", "log1p_term", "depth_m", "log_mrate", "log_xrate"]
    r4c = ["zd_k", "depth_m", "log_mrate", "log_xrate"]
    ref = json.load(open(args.results_json, encoding="utf-8"))

    si = fe_lstsq(recs, pcols, "log_next_search", "ind")
    sd = fe_lstsq(recs, pcols, "log_next_search", "dive_id")
    pi = fe_lstsq(recs, pcols, "log_pause", "ind")
    pd = fe_lstsq(recs, pcols, "log_pause", "dive_id")
    r4i = fe_lstsq(r4, r4c, "zd_n", "ind")
    r4d = fe_lstsq(r4, r4c, "zd_n", "dive_id")

    checks = [
        ("n_eligible_pairs", float(len(recs)), float(ref["counts"]["eligible_pairs"])),
        ("srch_ind_term", si["log1p_term"], ref["primary"]["search_ind"]["beta"]["log1p_term"]),
        ("srch_dive_term", sd["log1p_term"], ref["primary"]["search_dive"]["beta"]["log1p_term"]),
        ("srch_dive_plat", sd["log1p_plat"], ref["primary"]["search_dive"]["beta"]["log1p_plat"]),
        ("srch_dive_depth", sd["depth_m"], ref["primary"]["search_dive"]["beta"]["depth_m"]),
        ("pause_ind_ramp", pi["log1p_ramp"], ref["primary"]["pause_ind"]["beta"]["log1p_ramp"]),
        ("pause_dive_ramp", pd["log1p_ramp"], ref["primary"]["pause_dive"]["beta"]["log1p_ramp"]),
        ("pause_dive_term", pd["log1p_term"], ref["primary"]["pause_dive"]["beta"]["log1p_term"]),
        ("r4_dur_ind", r4i["zd_k"], ref["primary"]["r4_dur_ind"]["beta"]["z_log_dur_k"]),
        ("r4_dur_dive", r4d["zd_k"], ref["primary"]["r4_dur_dive"]["beta"]["z_log_dur_k"]),
    ]
    md = 0.0
    for name, got, exp in checks:
        df = abs(got - exp)
        md = max(md, df)
        print(f"  {name}: check={got:.15g} ref={exp:.15g} diff={df:.3e}")
    print(f"CHECKED {len(checks)} quantities | MAX ABS DIFF: {md:.3e}")
    assert md < 1e-12, f"Diff exceeded 1e-12: {md}"


if __name__ == "__main__":
    main()
