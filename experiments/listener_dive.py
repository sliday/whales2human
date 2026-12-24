"""T-239. Does depth cross 30 m within 60 s of click five on the F05 windows?

Builds on F05 (listener.py), which tested >=3 m deeper in 20 s and failed. This
script reproduces F05's primary sample as a guard, then scores a stricter rule:
depth crosses 30 m within 60 s of click five and stays there for 60 s. It does
not score the open T01 onset question. With zero outcomes it stops before any
listener-model fit.

The listener is the tag wearer; the caller is a non-focal role. Retrospective local
roles; no proof of hearing or identity. Reused development dates -> exploratory
reanalysis, not replication. Requires the S06 sensor files (external).

Usage (NumPy + SciPy):
    python3 -I experiments/listener_dive.py "$D" [--details]
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener  # published F05 processing (unchanged)

SECOND = listener.SECOND
CROSS = 30.0      # m, dive threshold
WINDOW = 600      # samples (60 s) to onset
SUSTAIN = 600     # samples (60 s) sustained below threshold after crossing


def dive_outcome(depth, b):
    """Return (outcome, coverage_ok). Sustained dive: depth crosses >=30 m within
    60 s of click five and stays >=30 m for 60 s after the first crossing."""
    if b + WINDOW + SUSTAIN >= len(depth):
        return None, False
    seg = depth[b:b + WINDOW + SUSTAIN + 1]
    if not np.isfinite(seg).all():
        return None, False
    cross = np.flatnonzero(seg[:WINDOW + 1] >= CROSS)
    if cross.size == 0:
        return 0, True
    c = cross[0]
    # sustained: from crossing, stay >=30 m for SUSTAIN samples
    after = seg[c:c + SUSTAIN + 1]
    if after.size < SUSTAIN + 1:
        return None, False
    return int((after >= CROSS).all()), True


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("--details", action="store_true")
    args = ap.parse_args()
    source = listener.dialogues(args.root)

    # F05 primary sample (guard): one view per date, strict shallow-clear gate.
    events = []
    for group in listener.VIEWS:
        events.extend(listener.select(args.root, group[0], source[group[0]],
                                      False, False, False))
    f05_y = np.array([e.delta >= 3 for e in events])
    print(f"F05 primary guard: {len(events)} windows, {int(f05_y.sum())} deeper>=3m in 20s")

    # Recompute the deeper endpoint on the same windows (needs longer coverage).
    cache = {}
    rows = []
    excluded = 0
    for e in events:
        if e.tag not in cache:
            cache[e.tag] = listener.sensors(args.root, e.tag)
        day, depth, pitch = cache[e.tag]
        b = e.fifth // (SECOND // 10)
        out, ok = dive_outcome(depth, b)
        if not ok:
            excluded += 1
            continue
        rows.append((e, out))
    print(f"Deeper endpoint (>=30 m sustained, onset<=60 s): {len(rows)} windows with "
          f"coverage, {excluded} excluded for coverage; "
          f"{sum(o for _, o in rows)} dive outcomes")
    by_date = defaultdict(lambda: [0, 0])
    for e, o in rows:
        by_date[e.day][0] += o
        by_date[e.day][1] += 1
    for day in sorted(by_date):
        print(f"  {day}: {by_date[day][0]}/{by_date[day][1]} dives")

    # Diagnostic: how deep do the shallow-listener windows actually go, and when?
    print("\nMax depth reached after click five (all F05 windows with coverage):")
    for sec in (60, 120, 300):
        n = sec * 10
        vals = []
        for e in events:
            day, depth, pitch = cache[e.tag]
            b = e.fifth // (SECOND // 10)
            if b + n < len(depth) and np.isfinite(depth[b:b + n + 1]).all():
                vals.append(depth[b:b + n + 1].max())
        if vals:
            print(f"  within {sec}s: n={len(vals)} median={np.median(vals):.1f} m "
                  f"max={max(vals):.1f} m; reach>=30 m: {sum(v >= 30 for v in vals)}; "
                  f">=100 m: {sum(v >= 100 for v in vals)}")

    if len(rows) < 10 or sum(o for _, o in rows) < 3:
        print("\nVERDICT: underpowered for the deeper endpoint on these dates. "
              "Too few sustained-dive outcomes to fit a listener model. "
              "T01 needs new paired tags with shallow departures on multiple dates.")
        if args.details:
            for e, o in rows:
                print(" ", e.day, e.tag, "row", e.row, "fast", int(e.fast), "dive", o)
        return

    # If enough events, fit baseline (motion) vs +fast, leave-one-date-out Brier.
    ev = [e for e, _ in rows]
    y = np.array([o for _, o in rows], dtype=float)
    x = np.array([e.features for e in ev])
    fast = np.array([e.fast for e in ev])
    dates = np.array([e.day for e in ev])
    groups = [dates == d for d in np.unique(dates)]
    base = np.zeros(len(y)); full = np.zeros(len(y))
    for g in groups:
        base[g], _ = listener.forecast(x, y, ~g)
        full[g], slope = listener.forecast(np.column_stack((x, fast)), y, ~g)
    weights = np.zeros(len(y))
    for g in groups:
        weights[g] = 1 / (len(groups) * g.sum())
    lb = weights @ ((base - y) ** 2)
    lf = weights @ ((full - y) ** 2)
    print(f"\nBrier baseline {lb:.8f} +fast {lf:.8f} gain {lb-lf:+.8f}")
    print("VERDICT: see gain; positive gain >=0.01 with rotation support would be a "
          "candidate, otherwise the fast cue adds nothing beyond motion here.")


if __name__ == "__main__":
    main()
