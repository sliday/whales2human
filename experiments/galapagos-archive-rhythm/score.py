#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
'''Score the registered fixed-length comparison on pinned archive CSVs.'''

import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import mean, median, quantiles

EARLY = (1985, 1987, 1989, 1995, 1999)
LATE = (2013, 2014)
YEARS = EARLY + LATE
LENGTHS = (5, 6)
S02 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
S19 = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
CLASSES = ("even", "first", "last", "interior")
UNIFORM = dict.fromkeys(CLASSES, 0.25)


def load(path, digest, location, read_date):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"SHA-256 mismatch: {path}")
    keys = Counter()
    funnel = Counter()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row[location] != "GAL":
                continue
            funnel["gal_rows"] += 1
            try:
                day = read_date(row["date"])
                if day.year != int(row["year"]):
                    raise ValueError
            except ValueError:
                funnel["invalid_date_or_year"] += 1
                continue
            if day.year not in YEARS:
                funnel["excluded_year"] += 1
                continue
            if row["nclicks"] not in ("5", "6"):
                funnel["excluded_length"] += 1
                continue
            length = int(row["nclicks"])
            try:
                gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, length))
                if not all(gap.is_finite() and gap > 0 for gap in gaps):
                    raise InvalidOperation
            except InvalidOperation:
                funnel["invalid_gaps"] += 1
                continue
            keys[day, length, gaps] += 1
    funnel["eligible_rows"] = sum(keys.values())
    funnel["duplicate_rows"] = sum(count for count in keys.values() if count > 1)
    return {key for key, count in keys.items() if count == 1}, dict(funnel)


def rhythm(gaps):
    longest = max(gaps)
    if longest < Decimal("1.5") * median(gaps):
        return "even"
    positions = ["first"] + ["interior"] * (len(gaps) - 2) + ["last"]
    contenders = {position for gap, position in zip(gaps, positions)
                  if longest - gap <= Decimal("0.00101")}
    if len(contenders) == 1:
        return contenders.pop()
    return "abstain"


def group(keys):
    cells = defaultdict(Counter)
    for day, length, gaps in keys:
        cells[day, length][rhythm(gaps)] += 1
    return dict(sorted(cells.items()))


def profiles(cells):
    trained = defaultdict(list)
    for (day, length), counts in cells.items():
        total = sum(counts[kind] for kind in CLASSES)
        profile = {kind: counts[kind] / total for kind in CLASSES} if total else UNIFORM
        trained[day.year, length].append(profile)
    return {(year, length): {kind: mean(day[kind] for day in days) for kind in CLASSES}
            for (year, length), days in trained.items()}


def predict(year, length, trained, training_years, eras):
    early_years, late_years = eras
    early = [trained[y, length] for y in training_years if y != year and y in early_years]
    late = [trained[y, length] for y in training_years if y != year and y in late_years]
    gains = {"abstain": 0.0}
    for kind in CLASSES:
        e = 0.95 * mean(fold[kind] for fold in early) + 0.05 / 4
        l = 0.95 * mean(fold[kind] for fold in late) + 0.05 / 4
        true_mass = l if year in late_years else e
        gains[kind] = math.log(2 * true_mass / (e + l))
    return gains


def balanced(year_scores, training_years, eras):
    return mean(mean(year_scores[y] for y in training_years if y in era)
                for era in eras)


def score(cells, training_years=YEARS, *, eras=(EARLY, LATE)):
    early, late = eras
    trained = profiles(cells)
    gains = {(year, n): predict(year, n, trained, training_years, eras)
             for year in training_years for n in LENGTHS}
    detail = []
    for (day, n), hist in cells.items():
        if day.year not in training_years:
            continue
        log_gains = gains[day.year, n]
        total = sum(hist.values())
        gain = sum(hist[kind] * log_gains[kind] for kind in (*CLASSES, "abstain")) / total
        detail.append(dict(date=day.isoformat(), length=n, codas=total,
                           abstentions=hist["abstain"], gain=gain))

    by_year = {}
    for year in training_years:
        info = {}
        for n in LENGTHS:
            records = [item for item in detail if item["date"].startswith(str(year))
                       and item["length"] == n]
            info[str(n)] = dict(dates=len(records), codas=sum(r["codas"] for r in records),
                                abstentions=sum(r["abstentions"] for r in records),
                                gain=mean(r["gain"] for r in records))
        by_year[str(year)] = info

    year_scores = {year: mean(by_year[str(year)][str(n)]["gain"] for n in LENGTHS)
                   for year in training_years}
    by_length = {str(n): balanced({year: by_year[str(year)][str(n)]["gain"]
                                   for year in training_years}, training_years, eras)
                 for n in LENGTHS}
    return dict(by_year=by_year, by_length=by_length,
                balanced=balanced(year_scores, training_years, eras),
                early=mean(year_scores[y] for y in training_years if y in early),
                late={str(year): year_scores[year] for year in late}, dates=detail)


def bootstrap(result):
    rng = random.Random(20197)
    lookup = {int(year): mean(value["gain"] for value in lengths.values())
              for year, lengths in result["by_year"].items()}
    draws = [mean(mean(lookup[y] for y in rng.choices(era, k=len(era))) for era in (EARLY, LATE))
             for _ in range(10_000)]
    ranks = quantiles(draws, n=40, method="inclusive")
    return [ranks[0], ranks[-1]]


def run(s02_path, s19_path, details):
    s02, funnel02 = load(s02_path, S02, "loc", date.fromisoformat)
    s19, funnel19 = load(s19_path, S19, "recloc",
                         lambda text: datetime.strptime(text, "%m/%d/%Y").date())
    pair = s02 & s19
    counts = Counter((day, n) for day, n, gaps in pair)
    common_days = {day for day, _ in counts
                   if all(counts[day, n] >= 5 for n in LENGTHS)}
    support = Counter(day.year for day in common_days)
    coverage = dict(funnels={"s02": funnel02, "s19": funnel19},
                    date_support={str(year): support[year] for year in YEARS},
                    paired_before_date_screen=len(pair))
    if any(support[year] < 5 for year in YEARS):
        return dict(coverage=coverage, verdict="insufficient support")
    keys_by_arm = {name: {key for key in keys if key[0] in common_days}
                   for name, keys in (("paired", pair), ("s02", s02), ("s19", s19))}
    coverage["unpaired_on_selected_dates"] = {
        name: len(keys - keys_by_arm["paired"]) for name, keys in keys_by_arm.items()
        if name != "paired"
    }
    cells = {name: group(keys) for name, keys in keys_by_arm.items()}
    arms = {name: score(rows) for name, rows in cells.items()}
    primary = arms["paired"]
    omitted = {str(year): score(cells["paired"], tuple(y for y in YEARS if y != year))["balanced"]
               for year in EARLY}
    robust = all(arm["early"] >= 0.02 and min(arm["late"].values()) >= 0.02
                 and min(arm["by_length"].values()) > 0 for arm in arms.values())
    robust = robust and min(omitted.values()) > 0
    interval = bootstrap(primary)
    if not details:
        for arm in arms.values():
            del arm["dates"]
    return dict(coverage=coverage, arms=arms, primary_interval=interval, omit_early=omitted,
                verdict="robust separation" if robust else "robust separation failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s02", type=Path)
    parser.add_argument("s19", type=Path)
    parser.add_argument("--details", action="store_true", help="include per-date aggregate gains")
    args = parser.parse_args()
    print(json.dumps(run(args.s02, args.s19, args.details), indent=2))


if __name__ == "__main__":
    main()
