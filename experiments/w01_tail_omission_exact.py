"""Recover the exact #223 alarm categories and repeat the #1700 scoring."""
import argparse
import csv
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

# Support the same isolated invocation as the published scorers.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from advance_warning import load_calls
from w01_tail_omission import panel, probability, read_archives, threshold


def replay(source, path, days, expected_two):
    groups = load_calls(source, path)
    if groups.keys() != {day.date for day in days}:
        raise ValueError(f"{source}: dates differ from #223")
    counts = {}
    for day in days:
        categories = Counter(
            min(mark.n - mark.first, 3) if mark.first is not None else None
            for mark in groups[day.date]
        )
        actual = len(groups[day.date]), categories[1] + categories[2], categories[0], categories[3], categories[None]
        expected = day.eligible, day.advance, day.terminal, day.early, day.abstain
        if actual != expected:
            raise ValueError(f"{source} {day.date}: categories differ from #223")
        counts[day.date] = categories[2]
    if sum(counts.values()) != expected_two:
        raise ValueError(f"{source}: two-left total differs from F03")
    return counts


def exact_panel(days, counts, omitted):
    selected = [day for day in days if day.date != omitted]
    result = panel(selected, sum(counts[day.date] for day in selected), set())
    result["two"] = [
        Fraction(1, len(selected) * day.eligible)
        for day in selected for _ in range(counts[day.date])
    ]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s02", type=Path)
    args = parser.parse_args()
    archives, totals = read_archives()
    dom = replay("dominica", args.s01, archives["S01"], totals["S01"])
    pac = replay("pacific", args.s02, archives["S02"], totals["S02"])

    writer = csv.writer(sys.stdout)
    writer.writerow(("source", "date", "one_left", "two_left"))
    for source, counts in (("S01", dom), ("S02", pac)):
        for day in archives[source]:
            two = counts[day.date]
            writer.writerow((source, day.date, day.advance - two, two))

    for omitted in (None, "2015-03-02"):
        d = exact_panel(archives["S01"], dom, omitted)
        p = exact_panel(archives["S02"], pac, omitted)
        gap = d["advance"] - p["advance"]
        dom_gain = sum(d["two"]) - sum(d["terminal"])
        pac_gain = sum(p["terminal"]) - sum(p["two"])
        print(f"Omitted: {omitted}; gap: {float(gap):.3%}; Pacific terminal weight: {float(sum(p['terminal'])):.3%}")
        print(f"Targeted repairs (Dominica, Pacific, pooled): "
              f"{threshold(gap, d['two'])}, {threshold(gap, p['terminal'])}, "
              f"{threshold(gap, d['two'] + p['terminal'])}")
        print(f"Expected-gap thresholds: Dominica {probability(gap, dom_gain)}, "
              f"Pacific {float(probability(gap, pac_gain)):.1%}, "
              f"common {float(probability(gap, dom_gain + pac_gain)):.1%}")


if __name__ == "__main__":
    main()
