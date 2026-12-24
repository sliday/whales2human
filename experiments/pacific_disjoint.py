"""W01 on the Pacific table with one use per coda across both roles."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from disjoint_peers import bounds, compare, w01


def effort(loc, date):
    if loc == "GAL" and date[:4] == "2013":
        return "Galapagos"
    if loc == "JPN_Og" and date[:4] in ("2007", "2008"):
        return "Ogasawara"
    return "other"


def load(path):
    # W01 verifies the digest before yielding any rows. For S02 the row
    # numbers are the original CSV positions, counting the header.
    calls = dict(w01["numbered_calls"]("pacific", path))
    if len(calls) != 354 or calls.keys() & {19264, *range(21927, 21963)}:
        raise ValueError("unexpected W01 sample or ambiguous date")
    groups = defaultdict(dict)
    campaigns = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            if i in calls:
                day, gaps, pace = calls[i]
                groups[day][i] = (gaps, pace)
                campaigns[i] = effort(row["loc"], day)
    return groups, campaigns


def audit(groups, campaigns, limit, drop, details):
    totals, results, uses, forecasts = [], {}, Counter(), set()
    primary = limit == 3 and not drop
    print("peers", limit, "omit", *drop)
    for day, calls in sorted(groups.items()):
        group = {i: c for i, c in calls.items() if campaigns[i] not in drop}
        base, edges = compare(group, limit)
        totals.append(base)
        if not edges:
            continue
        uses.update(j for i, j in edges)
        forecasts.update(i for i, j in edges)
        if details:
            print(day, "edge scores", edges)
        results[day] = bounds(edges)
        if primary:
            # For the post hoc bound on smaller sets, each losing forecast
            # can cost at most one hit, even if it has several losing peers.
            losses = {i for (i, _), score in edges.items() if score < 0}
            if -len(losses) < results[day][1] - 1:
                raise ValueError(f"one-pair loss bound needs review on {day}")
        if not drop:
            print(day, "matched", base[2], "edges", len(edges), "pairs/min/max", *results[day])
    base = tuple(map(sum, zip(*totals)))
    if primary and (base[:4] != (285, 268, 129, 123)
                    or round(float(base[4]), 2) != 105.17 or len(results) != 28):
        raise ValueError("W01 comparison mismatch")
    if not results:
        raise ValueError("no pairs, no verdict")
    size, low, high = map(sum, zip(*results.values()))
    omit = [low - a for _, a, _ in results.values()]
    print("forecasts/hits/matched/hits/expected", *base)
    print("edges", uses.total(), "peers", len(uses), "reused", sum(k > 1 for k in uses.values()),
          "both roles", len(uses.keys() & forecasts))
    print("dates", len(results), "forced wins", sum(a > 0 for _, a, b in results.values()),
          "forced ties", sum(a == b == 0 for _, a, b in results.values()))
    print("pairs/min/max", size, low, high, "omit one date minima", min(omit), max(omit))
    if primary:
        print("largest set allowing a tie", size - low)
    return low, min(omit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    groups, campaigns = load(args.csv)
    print("eligible", len(campaigns), "dates", len(groups))
    for limit in (3, None):
        full, no_gal, no_oga, _ = [
            audit(groups, campaigns, limit, drop, args.details)
            for drop in ((), ("Galapagos",), ("Ogasawara",), ("Galapagos", "Ogasawara"))
        ]
        if limit == 3:
            passed = min(*full, no_gal[0], no_oga[0]) > 0
            print("primary", "passed" if passed else "failed")


if __name__ == "__main__":
    main()
