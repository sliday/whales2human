"""POST HOC, added after the independent review: when did the first reply come?

The frozen cue calls a wearer coda "unanswered" when no non-wearer coda starts on the
wearer's own tag between the start of its coda and 3 s after its end. For the same 74
moments this script reports the time from the end of the wearer's coda to the first
non-wearer coda that starts after the wearer's coda began (zero or less = it started while
the wearer's coda was still sounding). It reuses the moment builder and the regression of
unanswered_turn_check.py, so the moments, covariates and episodes are the recount's.

A reply later than 3 s is not known at the prediction time (3 s after the coda ends). Every
effect below that uses it is descriptive, not a test and not a new rule.

Usage: python3 -I experiments/unanswered_turn_latency.py RETAG_CSV S06_DIR
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import unanswered_turn_check as uc  # noqa: E402

EDGES = [-np.inf, 0, 1, 2, 3, 4, 5, 10, 30, 60, np.inf]
NAMES = ["overlap (<= 0 s)", "0-1 s", "1-2 s", "2-3 s", "3-4 s", "4-5 s", "5-10 s", "10-30 s", "30-60 s",
         "> 60 s or none"]
GROUPS = [(-np.inf, 0, "overlap"), (0, 3, "reply 0-3 s"), (3, 10, "first reply 3-10 s"),
          (10, 30, "first reply 10-30 s"), (30, np.inf, "none within 30 s")]


def latencies(df, r):
    """Seconds from the end of each moment's wearer coda to the first later-starting non-wearer coda."""
    off = {y: o for x, y, yy, o, d in uc.PAIRS}  # pair clock = clock of the first tag; t_B = clock + off for the second
    out = []
    for _, m in r.iterrows():
        t = m.clock + off.get(m.B, 0.0)
        cb = df[df.Tag == "sw" + m.B]
        own = cb[cb.wear]
        hit = own[(own.end + 3.0 - t).abs() < 1e-6]
        assert len(hit) == 1, (m.B, t)
        s, e = hit.TsTo.iloc[0], hit.end.iloc[0]
        later = cb[(~cb.wear) & (cb.TsTo > s)].TsTo
        out.append(later.min() - e if len(later) else np.inf)
    return np.array(out)


def group_of(lat):
    for lo, hi, name in GROUPS:
        if lo < lat <= hi:
            return name
    raise ValueError(lat)


def main():
    df = uc.codas(sys.argv[1])
    r = uc.moments(df, sys.argv[2], tally={})
    r["lat"] = latencies(df, r)
    assert ((r.lat > 3.0).astype(int) == r.cue).all(), "latency disagrees with the frozen cue"
    print(f"POST HOC 13 (after independent review): first reply after the wearer's coda, n {len(r)}, "
          f"unanswered {int(r.cue.sum())}, episodes {r.ep.nunique()}")
    print("Latency = start of the first non-wearer coda on the wearer's tag that begins after the wearer's coda")
    print("began, minus the end of the wearer's coda. The frozen cue is latency > 3 s.\n")

    r["bin"] = pd.cut(r.lat, EDGES, labels=NAMES, right=True)
    tab = pd.crosstab(r.bin, r.cue.map({0: "answered", 1: "unanswered"}), dropna=False)
    print("Moments by first-reply latency (intervals include their upper end)")
    print("\n".join(line.rstrip() for line in tab.to_string().splitlines()))

    u, a = r[r.cue == 1], r[r.cue == 0]
    print(f"\nUnanswered (n {len(u)}): first reply within 10 s of the coda end {int((u.lat <= 10).sum())}, "
          f"of them at 3-4 s {int((u.lat <= 4).sum())}; none within 30 s {int((u.lat > 30).sum())}")
    print(f"Answered (n {len(a)}): reply began during the wearer's coda {int((a.lat <= 0).sum())}, "
          f"first reply at 2-3 s {int(((a.lat > 2) & (a.lat <= 3)).sum())}")
    print("Unanswered among these 74 at other cut-offs (no reply within W s of the coda end):")
    print("  " + "; ".join(f"W {w:g} s: {int((r.lat > w).sum())}" for w in (1, 2, 3, 4, 5, 10, 30)))

    r["grp"] = [group_of(v) for v in r.lat]
    order = [g for _, _, g in GROUPS]
    print("\nRaw 30-s heading change by first-reply latency (deg; descriptive, no rival)")
    tab = r.groupby("grp").out.agg(["count", "mean", "median"]).reindex(order).round(1)
    print("\n".join(line.rstrip() for line in tab.to_string().splitlines()))
    print("\nSame, by date (count, mean deg)")
    tab = r.groupby(["date", "grp"]).out.agg(["count", "mean"]).round(1)
    tab = tab.reindex([(d, g) for d in sorted(r.date.unique()) for g in order]).dropna()
    tab["count"] = tab["count"].astype(int)
    print("\n".join(line.rstrip() for line in tab.to_string().splitlines()))

    print("\nDescriptive only (the cue below uses information after the prediction time): the frozen and")
    print("leak-free rivals with the cue redefined as no non-wearer coda within W s of the coda end;")
    print("episode bootstrap stratified by date, 2,000 resamples, seed 7")
    for w in (3, 10, 30):
        rr = r.copy()
        rr["cue"] = (rr.lat > w).astype(int)
        for label, cols in (("frozen", uc.RIVAL), ("leak-free", uc.RIVAL_LEAKFIX)):
            f = uc.fit(rr, cols=cols)
            fci, _ = uc.boot(rr, 2000, 7, cols=cols)
            lodo = ", ".join(f"without {d} {uc.fit(rr[rr.date != d], cols=cols):+.2f}" for d in sorted(rr.date.unique()))
            print(f"  W {w:>2} s, {label:9s}: unanswered {int(rr.cue.sum())}; F {f:+.2f} CI [{fci[0]:+.2f}, {fci[1]:+.2f}]; {lodo}")
        for d, sub in rr.groupby("date"):
            uu, aa = sub[sub.cue == 1].out, sub[sub.cue == 0].out
            print(f"      {d}: unanswered {len(uu)} mean {uu.mean() if len(uu) else float('nan'):.1f} "
                  f"vs answered {len(aa)} mean {aa.mean() if len(aa) else float('nan'):.1f}")


if __name__ == "__main__":
    main()
