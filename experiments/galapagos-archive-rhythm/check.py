#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
'''Recount the registered analysis independently using rational probabilities.'''

import csv
import hashlib
import json
import math
import random
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction as F
from pathlib import Path

SEASONS = ((1985, 1987, 1989, 1995, 1999), (2013, 2014))
LENGTHS = (5, 6)


def read_rows(filename, earlier_release):
    digest = ("9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
              if earlier_release else
              "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf")
    assert hashlib.sha256(filename.read_bytes()).hexdigest() == digest, filename
    with filename.open(newline="", encoding="utf-8-sig") as handle:
        rows = csv.reader(handle)
        field = {name: i for i, name in enumerate(next(rows))}
        place = field["recloc" if earlier_release else "loc"]
        dates = field["date"]
        years = field["year"]
        sizes = field["nclicks"]
        ici = [field[f"ICI{i}"] for i in range(1, 6)]
        counts = Counter()
        for row in rows:
            if row[place] != "GAL" or row[sizes] not in ("5", "6"):
                continue
            try:
                year = int(row[years])
                if year not in SEASONS[0] + SEASONS[1]:
                    continue
                if earlier_release:
                    month, day, printed_year = map(int, row[dates].split("/"))
                    day_key = date(printed_year, month, day)
                else:
                    day_key = date.fromisoformat(row[dates])
                size = int(row[sizes])
                gaps = tuple(F(row[column]) for column in ici[:size - 1])
                if day_key.year == year and min(gaps) > 0:
                    counts[day_key, size, gaps] += 1
            except (ValueError, ZeroDivisionError):
                continue
    return {key for key, count in counts.items() if count == 1}


def code(gaps):
    ordered = sorted(gaps)
    midpoint = (ordered[len(gaps) // 2] + ordered[(len(gaps) - 1) // 2]) / 2
    if 2 * ordered[-1] < 3 * midpoint:
        return 0
    winners = {1 if i == 0 else 2 if i == len(gaps) - 1 else 3
               for i, gap in enumerate(gaps) if ordered[-1] - gap <= F(101, 100_000)}
    return min(winners) if len(winners) == 1 else 4


def average(values):
    values = list(values)
    return sum(values) / len(values)


def check_fit(records, omit=None):
    year_days = defaultdict(list)
    for day, n in sorted(records):
        if n == 5 and day.year != omit:
            year_days[day.year].append(day)
    season_years = tuple(tuple(y for y in era if y != omit) for era in SEASONS)
    profiles = {}
    for year in year_days:
        for n in LENGTHS:
            day_profiles = []
            for day in year_days[year]:
                hist = records[day, n]
                denom = sum(hist[:4])
                day_profiles.append([F(count, denom) if denom else F(1, 4) for count in hist[:4]])
            profiles[year, n] = [average(column) for column in zip(*day_profiles)]

    scores = {}
    dates = {}
    for year in year_days:
        actual = 0 if year in season_years[0] else 1
        for n in LENGTHS:
            masses = [[F(19, 20) * average(profiles[y, n][kind] for y in era if y != year)
                       + F(1, 80) for kind in range(4)] for era in season_years]
            scores_this_year = []
            for day in year_days[year]:
                hist = records[day, n]
                gain = math.fsum(hist[kind] * math.log(2 * masses[actual][kind] /
                                                      (masses[0][kind] + masses[1][kind]))
                                 for kind in range(4)) / sum(hist)
                scores_this_year.append(gain)
                dates[day.isoformat(), n] = (sum(hist), hist[4], gain)
            scores[year, n] = average(scores_this_year)
    by_length = {str(n): average(average(scores[y, n] for y in era) for era in season_years)
                 for n in LENGTHS}
    by_year = {year: average(scores[year, n] for n in LENGTHS) for year in year_days}
    return scores, dates, by_length, by_year


def close(a, b):
    assert math.isclose(a, b, abs_tol=1e-12, rel_tol=0), (a, b)


def check(earlier_path, later_path):
    result = json.loads(subprocess.check_output(
        [sys.executable, "-I", "-X", "utf8", str(Path(__file__).with_name("score.py")),
         str(earlier_path), str(later_path), "--details"], text=True, encoding="utf-8"))
    s02 = read_rows(earlier_path, False)
    s19 = read_rows(later_path, True)
    common = s02.intersection(s19)
    keys_per_day = Counter((day, n) for day, n, _ in common)
    selected = {day for day, n in keys_per_day if n == 5 and
                min(keys_per_day[day, 5], keys_per_day[day, 6]) >= 5}
    support = Counter(day.year for day in selected)
    assert result["coverage"]["paired_before_date_screen"] == len(common)
    assert result["coverage"]["date_support"] == {
        str(year): support[year] for year in SEASONS[0] + SEASONS[1]}
    if any(support[y] < 5 for y in SEASONS[0] + SEASONS[1]):
        assert result["verdict"] == "insufficient support"
        print("OK: both implementations found insufficient support.")
        return

    robust = True
    for name, keys in (("paired", common), ("s02", s02), ("s19", s19)):
        records = defaultdict(lambda: [0] * 5)
        for day, n, gaps in keys:
            if day in selected:
                records[day, n][code(gaps)] += 1
        scores, dates, by_length, by_year = check_fit(records)
        arm = result["arms"][name]
        assert len(dates) == len(arm["dates"])
        for item in arm["dates"]:
            total, abstain, gain = dates[item["date"], item["length"]]
            assert (total, abstain) == (item["codas"], item["abstentions"])
            close(gain, item["gain"])
        for (year, n), gain in scores.items():
            item = arm["by_year"][str(year)][str(n)]
            counts = [value for (day, size), value in dates.items()
                      if day[:4] == str(year) and size == n]
            assert item["dates"] == len(counts)
            assert item["codas"] == sum(x[0] for x in counts)
            assert item["abstentions"] == sum(x[1] for x in counts)
            close(gain, item["gain"])
        for n, gain in by_length.items():
            close(gain, arm["by_length"][n])
        close(average(by_length.values()), arm["balanced"])
        early = average(by_year[y] for y in SEASONS[0])
        close(early, arm["early"])
        for y in SEASONS[1]:
            close(by_year[y], arm["late"][str(y)])
        robust &= min(early, *(by_year[y] for y in SEASONS[1])) >= 0.02
        robust &= min(by_length.values()) > 0
        if name != "paired":
            unmatched = sum(day in selected for day, _, _ in keys - common)
            assert unmatched == result["coverage"]["unpaired_on_selected_dates"][name]
            continue
        for year in SEASONS[0]:
            _, _, lengths, _ = check_fit(records, omit=year)
            omitted = average(lengths.values())
            close(omitted, result["omit_early"][str(year)])
            robust &= omitted > 0
        rng = random.Random(20197)
        draws = sorted(average(average(by_year[y] for y in rng.choices(era, k=len(era)))
                               for era in SEASONS) for i in range(10_000))
        for q, reported in zip((0.025, 0.975), result["primary_interval"]):
            position = (len(draws) - 1) * q
            index = int(position)
            interpolated = draws[index] + (position - index) * (draws[index + 1] - draws[index])
            close(interpolated, reported)
    assert (result["verdict"] == "robust separation") == robust
    print("OK: independent rational recount matched date, year and length scores for all three arms,")
    print("the early-year omissions, the descriptive interval and the verdict.")
    print(f"{len(selected)} paired dates across seven years.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: check.py PATH_TO_S02 PATH_TO_S19")
    check(*(Path(arg) for arg in sys.argv[1:]))
