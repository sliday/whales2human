"""Reconstruct and score the T-806 frozen paired caller-code test."""

import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from statistics import median

from openpyxl import load_workbook


S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
S28V = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
UNITS = ("F", "J", "U")
LIMIT = Decimal("0.00101")
MILLISECOND = Decimal("0.001")


@dataclass(frozen=True)
class Row:
    day: date
    gaps: tuple
    unit: str
    form: str = ""
    code: str = ""
    rec: str = ""


def text(value):
    return "" if value is None else str(value).strip()


def verify_pin(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"Unexpected source version: {path.name}")


def source(s01, s28v):
    with s01.open(encoding="utf-8-sig", newline="") as stream:
        yield "S01", list(csv.DictReader(stream))
    book = load_workbook(s28v, read_only=True, data_only=True)
    try:
        values = book["FULL"].values
        header = next(values)
        yield "S28V", [dict(zip(header, row)) for row in values]
    finally:
        book.close()


def valid_rows(rows, name, attrition):
    old = name == "S01"
    result = []
    for record in rows:
        attrition["rows"] += 1
        try:
            if old:
                raw = text(record["Date"]).replace("-", "/")
                day = datetime.strptime(raw, "%d/%m/%Y").date()
            else:
                day = date(record["Year"], record["Month"], record["Day"])
        except (TypeError, ValueError):
            attrition["invalid_date"] += 1
            continue
        if not 2005 <= day.year <= 2010:
            attrition["outside_years"] += 1
            continue
        if text(record["nClicks" if old else "NumClicks"]) != "5":
            attrition["other_count"] += 1
            continue
        try:
            gaps = tuple(Decimal(text(record[f"ICI{i}"])) for i in range(1, 5))
        except InvalidOperation:
            attrition["invalid_gaps"] += 1
            continue
        if not all(gap.is_finite() and gap > 0 for gap in gaps):
            attrition["invalid_gaps"] += 1
            continue
        result.append(Row(day, gaps, text(record["Unit" if old else "SGUnit"]),
                          text(record.get("CodaType")), text(record.get("IDN")),
                          text(record.get("REC"))))
    duplicates = Counter((row.day, row.gaps) for row in result)
    retained = [row for row in result if duplicates[row.day, row.gaps] == 1]
    attrition["repeated_vectors"] = len(result) - len(retained)
    attrition["eligible_vectors"] = len(retained)
    return retained


def crosswalk(old, new, attrition):
    by_day = defaultdict(list)
    for row in new:
        by_day[row.day].append(row)
    neighbors = {}
    reverse_degree = Counter()
    for row in old:
        edges = [
            other for other in by_day[row.day]
            if all(abs(u - v) <= LIMIT for u, v in zip(row.gaps, other.gaps))
        ]
        neighbors[row] = edges
        reverse_degree.update(edges)

    eligible = []
    for row, edges in neighbors.items():
        if not edges:
            attrition["unmatched"] += 1
            continue
        if len(edges) != 1 or reverse_degree[edges[0]] != 1:
            attrition["ambiguous"] += 1
            continue
        attrition["reciprocal"] += 1
        other = edges[0]
        if not other.rec or row.unit not in UNITS or row.unit != other.unit:
            attrition["rec_or_unit"] += 1
        elif not re.fullmatch("[0-9]{4}", row.code) or row.code == "0000":
            attrition["code"] += 1
        elif not row.form or "NOISE" in row.form.upper():
            attrition["form"] += 1
        else:
            eligible.append((row, other.rec))

    unit_sets = defaultdict(set)
    for row, _ in eligible:
        unit_sets[row.code].add(row.unit)
    stable = [(row, rec) for row, rec in eligible if len(unit_sets[row.code]) == 1]
    attrition["cross_unit_code"] = len(eligible) - len(stable)
    attrition["eligible_labels"] = len(stable)
    return stable


def select_panels(stable):
    per_rec = defaultdict(lambda: defaultdict(list))
    for row, rec in stable:
        per_rec[row.unit, row.form, row.day, rec][row.code].append(row.gaps)
    candidates = defaultdict(dict)
    for (unit, form, day, rec), grouped in per_rec.items():
        enough = [code for code, rows in grouped.items() if len(rows) >= 2]
        for a, b in combinations(sorted(enough), 2):
            first, second = grouped[a], grouped[b]
            priority = (-min(len(first), len(second)), -len(first) - len(second), rec)
            by_day = candidates[unit, form, a, b]
            if day not in by_day or priority < by_day[day][0]:
                by_day[day] = (priority, first, second)
    winners = {}
    for (unit, form, a, b), days in candidates.items():
        rank = (-len(days), form, a, b)
        if unit not in winners or rank < winners[unit][0]:
            winners[unit] = (rank, days)
    return {
        unit: (rank[1], {day: (a, b) for day, (_, a, b) in sorted(days.items())})
        for unit, (rank, days) in sorted(winners.items())
    }


def mean_shape(rows, quantize=False):
    if quantize:
        rows = [
            tuple(max(MILLISECOND, x.quantize(MILLISECOND, rounding=ROUND_HALF_EVEN))
                  for x in row)
            for row in rows
        ]
    normalized = [tuple(float(x / sum(gaps)) for x in gaps) for gaps in rows]
    return tuple(math.fsum(column) / len(rows) for column in zip(*normalized))


def tv(first, second):
    return math.fsum(abs(x - y) for x, y in zip(first, second)) / 2


def link_votes(acoustic, metric):
    distances = (
        metric(acoustic[0], acoustic[2]) + metric(acoustic[1], acoustic[3]),
        metric(acoustic[0], acoustic[3]) + metric(acoustic[1], acoustic[2]),
    )
    error = distances[1] - distances[0]
    return 1 if abs(error) <= 1e-12 else 2 if error > 0 else 0


def edges(panels):
    for unit, (_, days) in panels.items():
        for day, other in combinations(days, 2):
            calls = days[day] + days[other]
            shape = link_votes([mean_shape(rows) for rows in calls], tv)
            rounded = link_votes([mean_shape(rows, True) for rows in calls], tv)
            span = link_votes([median(math.log(sum(gaps)) for gaps in rows)
                               for rows in calls], lambda x, y: abs(x - y))
            yield unit, day, other, shape, rounded, span


def unit_mean(by_unit):
    return sum(Fraction(sum(values), 2 * len(values)) for values in by_unit.values()) / len(by_unit)


def calculate(edges, metric=3, flips=None, drop_day=None, drop_unit=None):
    by_unit = defaultdict(list)
    for edge in edges:
        unit, a, b = edge[:3]
        if drop_day in (a, b) or drop_unit == unit:
            continue
        vote = edge[metric]
        if flips and flips[a] != flips[b]:
            vote = 2 - vote
        by_unit[unit].append(vote)
    return unit_mean(by_unit)


def acoustic_result(panels):
    comparisons = list(edges(panels))
    dates = sorted({x for edge in comparisons for x in edge[1:3]})
    main = calculate(comparisons)
    count = sum(calculate(comparisons, flips=dict(zip(dates, trial))) >= main
                for trial in product((False, True), repeat=len(dates)))
    tail = Fraction(count, 2 ** len(dates))
    omit_days = [calculate(comparisons, drop_day=day) for day in dates]
    omit_units = {unit: calculate(comparisons, drop_unit=unit) for unit in panels}

    def publish(edge):
        return [edge[0], edge[1].isoformat(), edge[2].isoformat(), *edge[3:]]

    return {
        "verdict": ("pass" if main >= Fraction(65, 100) and tail <= Fraction(5, 100)
                    and min(omit_days) > Fraction(1, 2)
                    and min(omit_units.values()) > Fraction(1, 2) else "fail"),
        "date_pairs": len(comparisons),
        "shape": str(main),
        "crossed_shape": str(1 - main),
        "rounded_shape": str(calculate(comparisons, metric=4)),
        "span": str(calculate(comparisons, metric=5)),
        "tail": [count, 2 ** len(dates)],
        "leave_date": [str(min(omit_days)), str(max(omit_days))],
        "largest_date_influence": [
            date.isoformat() for date, value in zip(dates, omit_days)
            if abs(value - main) == max(abs(x - main) for x in omit_days)
        ],
        "leave_unit": {unit: str(value) for unit, value in omit_units.items()},
        "pairs": [publish(edge) for edge in comparisons],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s28v", type=Path)
    parser.add_argument("--coverage-only", action="store_true")
    args = parser.parse_args()
    verify_pin(args.s01, S01)
    verify_pin(args.s28v, S28V)
    counts = {"S01": Counter(), "S28V": Counter(), "crosswalk": Counter()}
    old, new = [valid_rows(rows, name, counts[name]) for name, rows in source(args.s01, args.s28v)]
    panels = select_panels(crosswalk(old, new, counts["crosswalk"]))
    output = {
        "attrition": counts,
        "panels": {
            unit: {"type": form, "dates": len(days),
                   "codas": sum(len(a) + len(b) for a, b in days.values())}
            for unit, (form, days) in panels.items()
        },
        "coverage": all(unit in panels and len(panels[unit][1]) >= 3 for unit in UNITS),
    }
    if output["coverage"] and not args.coverage_only:
        output.update(acoustic_result(panels))
    print(json.dumps(output, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
