"""Post hoc threshold check on every unordered cross-date eligible tag pair."""
import argparse
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import distance, tracks


def cutoff(calibration):
    positive = [gap for gap, same in calibration if same]
    negative = [gap for gap, same in calibration if not same]
    if not positive or not negative:
        return None

    def accuracy(limit):
        return (Fraction(sum(gap <= limit for gap in positive), len(positive))
                + Fraction(sum(gap > limit for gap in negative), len(negative)))

    candidates = sorted({Decimal(-1), *positive, *negative})
    return max(candidates, key=accuracy)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    pool = tracks(parser.parse_args().csv)
    pairs = [(a, b) for a, b in combinations(pool, 2) if a.day != b.day]
    counts = Counter()
    for a, b in pairs:
        dates, names = {a.day, b.day}, {a.name, b.name}
        fit = [(distance(x, y), x.name == y.name) for x, y in pairs
               if dates.isdisjoint({x.day, y.day}) and names.isdisjoint({x.name, y.name})]
        limit = cutoff(fit)
        same = a.name == b.name
        if limit is None:
            outcome = "abstain"
        elif distance(a, b) <= limit:
            outcome = "accept"
        else:
            outcome = "reject"
        counts[same, outcome] += 1
        if (same and outcome != "accept") or (not same and outcome != "reject"):
            print(outcome, a.tag, a.name, a.ipi, b.tag, b.name, b.ipi,
                  "distance", distance(a, b), "cutoff", limit)
    for same in (True, False):
        print("same name" if same else "different names",
              {key: counts[same, key] for key in ("accept", "reject", "abstain")})


if __name__ == "__main__":
    main()
