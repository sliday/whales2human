"""Post hoc, after review of #1672: does the ratio rest on calls whose direction is weakly supported?

  weak_calls.py INPUTS

The source check of #1437 found five joins (4, 5, 6, 7 and 18) with one call that gets its direction for none of its
clicks when the two ends of the array are matched directly. Here those calls are left out. score.py is unchanged.
"""
import csv, sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np

from score import HERE, hawaii, show, summary


def places(series):
    """Every call of the 20 joins as (encounter, position), with the clicks that keep their direction. Joins match by direction and spacing."""
    joins = {}
    for r in csv.DictReader(open(HERE.parent / "near-join-sources.csv")):
        joins.setdefault(int(r["join"]), []).append(r)
    out = {}
    for j, (a, b) in joins.items():
        s, _, d, _ = series[a["encounter"]]
        first, second = (np.flatnonzero(np.abs(d - float(r["delay_ms"])) < 0.002) for r in (a, b))
        gap = float(b["offset_s"]) - float(a["offset_s"])
        (x, y), = [(x, y) for x in first for y in second if abs(s[y] - s[x] - gap) < 0.002]
        out[j] = [((a["encounter"], x), int(a["direct_agree"])), ((a["encounter"], y), int(b["direct_agree"]))]
    return out


def less(series, gone):
    return {k: tuple(a[[(k, i) not in gone for i in range(len(a))]] for a in v) for k, v in series.items()}


def main():
    series, _ = hawaii(sys.argv[1])
    joins = places(series)
    weak = {call for calls in joins.values() for call, agree in calls if not agree}
    both = {call for calls in joins.values() if any(not agree for _, agree in calls) for call, _ in calls}
    print("joins with a weak call:", *[j for j, calls in joins.items() if any(not agree for _, agree in calls)])
    with ProcessPoolExecutor(8) as pool:
        show(f"without the {len(weak)} weak calls", summary(less(series, weak), pool))
        show(f"without all {len(both)} calls of these joins", summary(less(series, both), pool))


if __name__ == "__main__":
    main()
