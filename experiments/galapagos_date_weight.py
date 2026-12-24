"""T-201 sharp date-reweighting sensitivity for the archived short-coda share."""

import argparse
from collections import defaultdict
import csv
from datetime import date, datetime
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import random


HISTORICAL = Path(__file__).with_name("galapagos-ocean") / "data" / "codas.csv"
HISTORICAL_SHA = "503c982ccb7ee25097d26415f39f8c3d7edb9f255d3a73b0a2308d2b3b7d2709"
GALAPAGOS_SHA = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"


def read_rows(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong input version: {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def modern_counts(path):
    counts = defaultdict(lambda: [0, 0])
    for row in read_rows(path, GALAPAGOS_SHA):
        day = datetime.strptime(row["date"], "%Y%m%d").date()
        if day.strftime("%Y%m%d") != row["date"] or day.year != 2023:
            raise ValueError("Expected YYYYMMDD dates in 2023")
        intervals = [float(row[f"ICI{i}"] or 0) for i in range(1, 26)]
        if not all(map(math.isfinite, intervals)):
            raise ValueError("Nonfinite ICI field")
        while intervals and intervals[-1] == 0:
            intervals.pop()
        if intervals:
            counts[day][0] += len(intervals) + 1 <= 5
            counts[day][1] += 1
    if len(counts) != 23 or sum(total for _, total in counts.values()) != 687:
        raise ValueError("Unexpected modern archive support")
    return counts


def historical_counts(path):
    counts = {}
    for row in read_rows(path, HISTORICAL_SHA):
        day = date.fromisoformat(row["date"])
        columns = [f"n{i}" for i in range(2, 10)] + ["n10plus"]
        bins = [int(row[column]) for column in columns]
        total = int(row["n"])
        if (day.isoformat() != row["date"] or day in counts or min(bins) < 0
                or total <= 0 or sum(bins) != total):
            raise ValueError("Invalid historical date histogram")
        counts[day] = (sum(bins[:4]), total)
    years = {day.year for day in counts}
    if (len(counts) != 103 or sum(total for _, total in counts.values()) != 10598
            or len(years) != 9 or (min(years), max(years)) != (1985, 2014)):
        raise ValueError("Unexpected historical archive support")
    return counts


def extreme(dates, factor, maximize):
    """Place the unallocated mass on the most favorable shares first."""
    lower = 1 / (factor * len(dates))
    capacity = factor / len(dates) - lower
    remaining = 1 - lower * len(dates)
    result = lower * sum(share for _, share in dates)
    direction = -1 if maximize else 1
    for _, share in sorted(dates, key=lambda item: (direction * item[1], item[0])):
        added = min(remaining, capacity)
        result += added * share
        remaining -= added
        if remaining == 0:
            return result
    raise RuntimeError("Weights could not sum to one")


def gap_at(modern, historical, factor):
    return extreme(modern, factor, False) - extreme(historical, factor, True)


def tipping(modern, historical):
    low, high = Fraction(1), Fraction(2)
    if gap_at(modern, historical, low) <= 0:
        return {"bracket": ["1", "1"]}
    limit = min(share for _, share in modern) - max(share for _, share in historical)
    if limit >= 0:
        return {"bracket": None, "limit": "zero" if limit == 0 else "positive"}
    while gap_at(modern, historical, high) > 0:
        low, high = high, 2 * high
    while high - low > Fraction(1, 10**6):
        middle = (low + high) / 2
        if gap_at(modern, historical, middle) <= 0:
            high = middle
        else:
            low = middle
    return {"bracket": [str(low), str(high)]}


def published_comparison(modern, benchmark):
    return tipping(modern, [(date.min, benchmark)])


def date_shares(counts):
    return [(day, Fraction(*counts[day])) for day in sorted(counts)]


def totals(counts):
    short = sum(short for short, _ in counts.values())
    n = sum(n for _, n in counts.values())
    return [short, n, len(counts)]


def load_range(modern, counts):
    shares = sorted(share for _, share in modern)
    loads = sorted(total for _, total in counts.values())
    return [sum(share * load for share, load in zip(shares, order)) / sum(loads)
            for order in (reversed(loads), loads)]


def bootstrap(modern, years):
    randomizer = random.Random(201)
    blocks = [years[year] for year in sorted(years)]
    equal, balanced = [], []
    for _ in range(2000):
        later = [randomizer.choice(modern) for _ in modern]
        earlier = [day for _ in blocks for day in randomizer.choice(blocks)]
        equal.append(gap_at(later, earlier, Fraction(1)))
        balanced.append(gap_at(later, earlier, Fraction(2)))
    return [[str(sorted(draws)[index]) for index in (50, 1950)]
            for draws in (equal, balanced)]


def deletion_summary(cases):
    gaps = []
    finite = []
    infinite = {"zero": 0, "positive": 0}
    for modern, historical in cases:
        gaps.append(gap_at(modern, historical, Fraction(2)))
        boundary = tipping(modern, historical)
        if boundary["bracket"] is None:
            infinite[boundary["limit"]] += 1
        else:
            finite.append(tuple(map(Fraction, boundary["bracket"])))
    return {
        "count": len(gaps),
        "twofold_gap_range": list(map(str, (min(gaps), max(gaps)))),
        "crosses_by_twofold": sum(gap <= 0 for gap in gaps),
        "finite_tipping_range_outer": [str(min(a for a, _ in finite)),
                                       str(max(b for _, b in finite))] if finite else None,
        "infinite": infinite,
    }


def analyze(modern, historical):
    later, earlier = date_shares(modern), date_shares(historical)
    years = defaultdict(list)
    for day, share in earlier:
        years[day.year].append((day, share))
    later_total, earlier_total = totals(modern), totals(historical)
    later_pooled = Fraction(*later_total[:2])
    earlier_pooled = Fraction(*earlier_total[:2])
    later_equal = extreme(later, Fraction(1), False)
    earlier_equal = extreme(earlier, Fraction(1), False)
    later_low = extreme(later, Fraction(2), False)
    earlier_high = extreme(earlier, Fraction(2), True)
    return {
        "modern_short_total_dates": later_total,
        "historical_short_total_dates": earlier_total,
        "pooled_shares_and_gap": list(map(str, (later_pooled, earlier_pooled,
                                                later_pooled - earlier_pooled))),
        "equal_date_shares_and_gap": list(map(str, (later_equal, earlier_equal,
                                                    later_equal - earlier_equal))),
        "twofold_extremes_and_gap": list(map(str, (later_low, earlier_high,
                                                   later_low - earlier_high))),
        "twofold_can_erase": later_low <= earlier_high,
        "tipping": tipping(later, earlier),
        "fixed_full_pool_tipping": published_comparison(later, Fraction(5008, 10959)),
        "fixed_highest_clan_tipping": published_comparison(later, Fraction(677, 1000)),
        "modern_load_permutation_range": list(map(str, load_range(later, modern))),
        "equal_and_twofold_bootstrap_intervals": bootstrap(later, years),
        "drop_modern_date": deletion_summary((later[:i] + later[i + 1:], earlier)
                                              for i in range(len(later))),
        "drop_historical_year": deletion_summary((later, [item for item in earlier
                                                          if item[0].year != year])
                                                  for year in sorted(years)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--galapagos", type=Path, required=True)
    parser.add_argument("--historical", type=Path, default=HISTORICAL)
    args = parser.parse_args()
    print(json.dumps(analyze(modern_counts(args.galapagos), historical_counts(args.historical)),
                     indent=2))


if __name__ == "__main__":
    main()
