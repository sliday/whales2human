#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
'''Replay the post hoc clan summary and year-label sensitivity on Pacific v2.'''

import argparse
import csv
import json
import runpy
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from itertools import combinations
from pathlib import Path


def clan_summary(path, keys, rhythm):
    days = {day.isoformat(): day for day, _, _ in keys}
    totals = defaultdict(Counter)
    last = defaultdict(Counter)
    by_year = defaultdict(Counter)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            day = days.get(row["date"])
            if day is None or row["loc"] != "GAL" or row["nclicks"] not in ("5", "6"):
                continue
            length = int(row["nclicks"])
            try:
                year = int(row["year"])
                gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, length))
            except (ValueError, InvalidOperation):
                continue
            if (day.year != year or not all(gap.is_finite() for gap in gaps)
                    or (day, length, gaps) not in keys):
                continue
            clan = row["clan_name"]
            totals[clan][length] += 1
            last[clan][length] += rhythm(gaps) == "last"
            by_year[day.year][clan] += 1
    if sum(sum(counts.values()) for counts in by_year.values()) != len(keys):
        raise SystemExit("Clan summary does not cover the Pacific panel")
    return {
        "by_clan": {clan: {length: {"last": last[clan][length], "codas": total}
                           for length, total in sorted(totals[clan].items())}
                    for clan in sorted(totals)},
        "by_year": {year: dict(sorted(counts.items())) for year, counts in sorted(by_year.items())},
    }


def year_sensitivity(cells, years, score):
    results = []
    for late in combinations(years, 2):
        early = tuple(year for year in years if year not in late)
        eras = (early, late)
        fit = score(cells, eras=eras)
        omission_min = min(score(cells, tuple(y for y in years if y != year),
                                 eras=eras)["balanced"] for year in early)
        passes = (fit["early"] >= 0.02 and min(fit["late"].values()) >= 0.02
                  and min(fit["by_length"].values()) > 0 and omission_min > 0)
        results.append(dict(late=fit["late"], early=fit["early"], by_length=fit["by_length"],
                            balanced=fit["balanced"], omission_min=omission_min, passes=passes))
    return sorted(results, key=lambda result: result["balanced"], reverse=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s02", type=Path)
    args = parser.parse_args()
    registered = runpy.run_path(str(Path(__file__).with_name("score.py")))
    lengths = registered["LENGTHS"]
    keys, _ = registered["load"](args.s02, registered["S02"], "loc", date.fromisoformat)
    support = Counter((day, n) for day, n, _ in keys)
    dates = {day for day, _ in support if all(support[day, n] >= 5 for n in lengths)}
    panel = {key for key in keys if key[0] in dates}
    cells = registered["group"](panel)
    clan = clan_summary(args.s02, panel, registered["rhythm"])
    splits = year_sensitivity(cells, registered["YEARS"], registered["score"])
    print(json.dumps(dict(dates=len(dates), codas=len(panel), **clan, splits=splits), indent=2))


if __name__ == "__main__":
    main()
