#!/usr/bin/env python3
"""Rebuild the funnel and contrast with rational gaps and duration ratios."""
import csv
import hashlib
import json
import math
import random
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from pathlib import Path

EXPECTED = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
Q = Fraction(1, 1000)
FORM_FACTOR = Fraction(7, 5)
ERAS = ("historical", "modern")
TOL = 1e-12


def call_vectors(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Wrong input digest")
    rows = {era: defaultdict(list) for era in ERAS}
    counts = {era: Counter() for era in ERAS}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            year = row["year"]
            if not year or not year.isascii() or not year.isdigit() or row["recloc"] != "CAR":
                continue
            year = int(year)
            if 1981 <= year <= 1995:
                era = ERAS[0]
            elif 2005 <= year <= 2016:
                era = ERAS[1]
            else:
                continue
            counts[era]["input_rows"] += 1
            try:
                day = datetime.strptime(row["date"], "%m/%d/%Y").date()
                group = row["grpvar"].strip()
                key = row["codanum"].strip()
                if day.year != year or not group or not key:
                    raise ValueError
            except ValueError:
                counts[era]["invalid_date_or_key"] += 1
                continue
            rows[era][day.isoformat()].append((group, key, row))

    vectors = {era: {} for era in ERAS}
    for era, dates in rows.items():
        for stamp, source in dates.items():
            repertoire_count = len({group for group, _, _ in source})
            multiplicity = Counter((group, key) for group, key, _ in source)
            forms = [[], []]
            for group, key, row in source:
                if multiplicity[group, key] > 1:
                    cause = "repeated_key"
                elif repertoire_count > 1:
                    cause = "multiple_repertoires"
                elif row["nclicks"] != "5":
                    cause = "not_five_clicks"
                else:
                    try:
                        gaps = tuple(Fraction(row[f"ICI{i}"]) for i in range(1, 5))
                        if min(gaps) <= Q:
                            raise ValueError
                    except ValueError:
                        cause = "invalid_gap"
                    else:
                        a, b, c, d = gaps
                        if min((a-Q)/(c+Q), (b-Q)/(d+Q)) > FORM_FACTOR:
                            forms[0].append(gaps)
                            continue
                        if (max(gaps)+Q)/(min(gaps)-Q) < FORM_FACTOR:
                            forms[1].append(gaps)
                            continue
                        cause = "outside_robust_forms"
                counts[era][cause] += 1
            vectors[era][stamp] = forms
    return vectors, counts


def median_duration(gaps, shift=0):
    spans = sorted(sum(vector) + shift for vector in gaps)
    lower = spans[(len(spans)-1)//2]
    upper = spans[len(spans)//2]
    return math.sqrt(float(lower * upper))


def make_panel(vectors, unique=False):
    panel = {era: {} for era in ERAS}
    for era, dates in vectors.items():
        for day, pair in sorted(dates.items()):
            a, b = [list(dict.fromkeys(form)) for form in pair] if unique else pair
            if min(len(a), len(b)) >= 5:
                da, db = median_duration(a), median_duration(b)
                panel[era][day] = {
                    "counts": [len(a), len(b)],
                    "medians": [math.log(da), math.log(db)],
                    "contrast": [
                        math.log(da/db),
                        math.log(median_duration(a, -4*Q)/median_duration(b, 4*Q)),
                        math.log(median_duration(a, 4*Q)/median_duration(b, -4*Q)),
                    ],
                }
    return panel


def average(seq):
    items = list(seq)
    return math.fsum(items)/len(items)


def ample(panel):
    return all(len(dates) >= 6 and len({date[:4] for date in dates}) >= 3
               for dates in panel.values())


def estimate(panel, a=0, b=0):
    old, modern = panel.values()
    return average(day["contrast"][a] for day in old.values()) - average(
        day["contrast"][b] for day in modern.values()
    )


def draw_intervals(panel):
    rng = random.Random(1421)
    era_years = [sorted({day[:4] for day in dates}) for dates in panel.values()]
    estimates = []
    for _ in range(10_000):
        weighted = []
        for dates, years in zip(panel.values(), era_years):
            count = Counter(years[rng.randrange(len(years))] for _ in years)
            date_count = sum(count[day[:4]] for day in dates)
            weighted.append([
                math.fsum(value["contrast"][i] * count[day[:4]]
                          for day, value in dates.items())/date_count for i in range(3)
            ])
        old, new = weighted
        estimates.append((old[0]-new[0], old[1]-new[2], old[2]-new[1]))
    central, lower, upper = (sorted(values) for values in zip(*estimates))
    return [central[249], central[9749]], [lower[249], upper[9749]]


def equivalent(left, right):
    if isinstance(left, dict):
        assert left.keys() == right.keys(), (left.keys(), right.keys())
        for key in left:
            equivalent(left[key], right[key])
    elif isinstance(left, list):
        assert len(left) == len(right)
        for a, b in zip(left, right):
            equivalent(a, b)
    elif isinstance(left, float):
        assert abs(left-right) <= TOL, (left, right)
    else:
        assert left == right, (left, right)


def check(path):
    vectors, counts = call_vectors(path)
    panel = make_panel(vectors)
    for era in ERAS:
        supported_days = panel[era].keys()
        counts[era]["scored_rows"] = sum(sum(day["counts"]) for day in panel[era].values())
        counts[era]["robust_form_rows_on_unsupported_date"] = sum(
            sum(map(len, pair)) for day, pair in vectors[era].items() if day not in supported_days
        )
    actual = json.loads(subprocess.check_output([
        sys.executable, "-I", "-X", "utf8", str(Path(__file__).with_name("score.py")), str(path)
    ], encoding="utf-8"))
    equivalent(panel, actual["dates"])
    equivalent(counts, actual["funnel"])
    for era, funnel in counts.items():
        assert funnel["input_rows"] == sum(n for key, n in funnel.items() if key != "input_rows"), era
    assert ample(panel)
    equivalent(estimate(panel), actual["contrast"])
    equivalent([estimate(panel, 1, 2), estimate(panel, 2, 1)], actual["rounding_bounds"])
    shifts = [
        average(day["medians"][i] for day in panel[ERAS[0]].values())
        - average(day["medians"][i] for day in panel[ERAS[1]].values()) for i in range(2)
    ]
    equivalent(shifts, actual["raw_form_shifts"])
    omission = {}
    for era, dates in panel.items():
        for omitted in set(dates).union(day[:4] for day in dates):
            kept = {day: value for day, value in dates.items() if not day.startswith(omitted)}
            reduced = {**panel, era: kept}
            omission[era + " " + omitted] = estimate(reduced) if ample(reduced) else None
    equivalent(omission, actual["leave_out"])
    distinct = make_panel(vectors, unique=True)
    unique = estimate(distinct) if ample(distinct) else None
    equivalent(unique, actual["exact_copy_sensitivity"])
    equivalent({era: [len(dates), sum(sum(day["counts"]) for day in dates.values())]
                for era, dates in distinct.items()}, actual["exact_copy_retained"])
    central, rounding = draw_intervals(panel)
    equivalent(central, actual["interval"])
    equivalent(rounding, actual["rounding_interval"])
    lo, hi = rounding
    stress = [unique, *omission.values()]
    verdict = "unresolved"
    if lo > .05 and all(x is not None and x > .05 for x in stress):
        verdict = "positive departure"
    elif hi < -.05 and all(x is not None and x < -.05 for x in stress):
        verdict = "reversed departure"
    elif -.05 < lo <= hi < .05:
        verdict = "within practical band"
    equivalent(verdict, actual["verdict"])
    print(f"Independent check: {len(panel[ERAS[0]])} historical and "
          f"{len(panel[ERAS[1]])} modern dates, {len(omission)} omissions, "
          f"residual {estimate(panel):+.6f}, verdict {verdict}.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
