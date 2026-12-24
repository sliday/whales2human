#!/usr/bin/env python3
"""Replay the frozen T-1421 clock contrast on IDcall v2."""
import csv
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import mean, median

SHA256 = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
Q = Decimal(".001")
RATIO = Decimal("1.4")
FORMS = ("1+1+3", "even")
ERAS = ("historical", "modern")
BAND = .05


def source_rows(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Expected IDcall v2 with the plan's SHA-256")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def read_forms(path):
    accepted = {era: defaultdict(list) for era in ERAS}
    losses = {era: Counter() for era in ERAS}
    source_keys = Counter()
    repertoires = defaultdict(set)
    rows = []
    for row in source_rows(path):
        year = int(row["year"]) if row["year"].isascii() and row["year"].isdigit() else 0
        if row["recloc"] != "CAR":
            continue
        if 1981 <= year <= 1995:
            era = "historical"
        elif 2005 <= year <= 2016:
            era = "modern"
        else:
            continue
        counts = losses[era]
        counts["input_rows"] += 1
        try:
            raw_date = row["date"]
            if not re.fullmatch(r"[0-9]{1,2}/[0-9]{1,2}/[0-9]{4}", raw_date):
                raise ValueError("Date format")
            month, day, observed_year = map(int, raw_date.split("/"))
            observed = date(observed_year, month, day)
        except ValueError:
            counts["invalid_date_or_key"] += 1
            continue
        group, coda = row["grpvar"].strip(), row["codanum"].strip()
        if observed.year != year or not group or not coda:
            counts["invalid_date_or_key"] += 1
            continue
        stamp = observed.isoformat()
        key = (stamp, group, coda)
        source_keys[key] += 1
        repertoires[stamp].add(group)
        rows.append((era, key, row))
    for era, key, row in rows:
        counts = losses[era]
        stamp = key[0]
        if source_keys[key] != 1:
            counts["repeated_key"] += 1
            continue
        if len(repertoires[stamp]) != 1:
            counts["multiple_repertoires"] += 1
            continue
        if row["nclicks"] != "5":
            counts["not_five_clicks"] += 1
            continue
        try:
            gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, 5))
        except InvalidOperation:
            counts["invalid_gap"] += 1
            continue
        if not all(gap.is_finite() and gap > Q for gap in gaps):
            counts["invalid_gap"] += 1
            continue
        first, second, third, fourth = gaps
        if first - Q > RATIO * (third + Q) and second - Q > RATIO * (fourth + Q):
            form = "1+1+3"
        elif max(gaps) + Q < RATIO * (min(gaps) - Q):
            form = "even"
        else:
            counts["outside_robust_forms"] += 1
            continue
        accepted[era][stamp].append((form, gaps))
    return accepted, losses


def date_values(accepted, collapse_copies=False):
    result = {era: {} for era in ERAS}
    for era, dates in accepted.items():
        for stamp, codas in sorted(dates.items()):
            retained = dict.fromkeys(codas) if collapse_copies else codas
            durations = {form: [] for form in FORMS}
            for form, gaps in retained:
                durations[form].append(sum(gaps))
            counts = [len(durations[form]) for form in FORMS]
            if min(counts) < 5:
                continue
            spans = [
                [median(math.log(float(span + offset)) for span in durations[form])
                 for offset in (Decimal(0), -4 * Q, 4 * Q)]
                for form in FORMS
            ]
            patterned, even = spans
            result[era][stamp] = {
                "counts": counts,
                "medians": [patterned[0], even[0]],
                "contrast": [patterned[0] - even[0], patterned[1] - even[2],
                             patterned[2] - even[1]],
            }
    return result


def supported(panel):
    return all(len(dates) >= 6 and len({date[:4] for date in dates}) >= 3
               for dates in panel.values())


def difference(panel):
    if not supported(panel):
        return None
    return mean(x["contrast"][0] for x in panel["historical"].values()) - mean(
        x["contrast"][0] for x in panel["modern"].values()
    )


def bootstrap(panel):
    generator = random.Random(1421)
    groups = []
    for dates in panel.values():
        by_year = defaultdict(list)
        for stamp, day in dates.items():
            by_year[stamp[:4]].append(day["contrast"])
        groups.append([by_year[year] for year in sorted(by_year)])
    draws = [[], [], []]
    for _ in range(10_000):
        old, new = (
            [day for _ in years for day in years[generator.randrange(len(years))]]
            for years in groups
        )
        for i, j in ((0, 0), (1, 2), (2, 1)):
            draws[i].append(mean(day[i] for day in old) - mean(day[j] for day in new))
    return {
        "interval": [sorted(draws[0])[249], sorted(draws[0])[9749]],
        "rounding_interval": [sorted(draws[1])[249], sorted(draws[2])[9749]],
    }


def score(accepted, losses):
    panel = date_values(accepted)
    for era, dates in accepted.items():
        losses[era]["robust_form_rows_on_unsupported_date"] = sum(
            len(codas) for stamp, codas in dates.items() if stamp not in panel[era]
        )
        losses[era]["scored_rows"] = sum(sum(day["counts"]) for day in panel[era].values())
    result = {"dates": panel, "funnel": losses, "verdict": "unresolved"}
    if not supported(panel):
        return result
    leave_out = {}
    for era, dates in panel.items():
        for prefix in sorted(set(dates) | {stamp[:4] for stamp in dates}):
            remainder = {stamp: day for stamp, day in dates.items()
                         if not stamp.startswith(prefix)}
            leave_out[era + " " + prefix] = difference({**panel, era: remainder})
    unique_panel = date_values(accepted, collapse_copies=True)
    unique_value = difference(unique_panel)
    shifts = [
        mean(day["medians"][index] for day in panel["historical"].values())
        - mean(day["medians"][index] for day in panel["modern"].values())
        for index in range(2)
    ]
    old, new = panel.values()
    rounding_bounds = [
        mean(day[i] for day in (row["contrast"] for row in old.values()))
        - mean(day[j] for day in (row["contrast"] for row in new.values()))
        for i, j in ((1, 2), (2, 1))
    ]
    intervals = bootstrap(panel)
    lower, upper = intervals["rounding_interval"]
    stress = [*leave_out.values(), unique_value]
    if lower > BAND and all(value is not None and value > BAND for value in stress):
        result["verdict"] = "positive departure"
    elif upper < -BAND and all(value is not None and value < -BAND for value in stress):
        result["verdict"] = "reversed departure"
    elif -BAND < lower <= upper < BAND:
        result["verdict"] = "within practical band"
    result.update(contrast=difference(panel), raw_form_shifts=shifts,
                  rounding_bounds=rounding_bounds, leave_out=leave_out,
                  exact_copy_sensitivity=unique_value,
                  exact_copy_retained={era: [len(dates), sum(sum(day["counts"])
                                                           for day in dates.values())]
                                       for era, dates in unique_panel.items()},
                  **intervals)
    return result


if __name__ == "__main__":
    print(json.dumps(score(*read_forms(Path(sys.argv[1]))), indent=2, sort_keys=True))
