#!/usr/bin/env python3
"""Frozen T-1762 within-date five-click rhythm contrast."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, getcontext
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import mean


getcontext().prec = 40
PINS = {
    "S01 EC1": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19 Watkins": "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4",
}
BOUNDS = tuple(
    (Decimal(low).exp(), Decimal(high).exp())
    for low, high in (("-.12", ".12"), (".20", ".44"), (".52", ".76"))
)
GRID = Decimal(".001")
PHASES = tuple(map(Decimal, ("0", ".00025", ".00050", ".00075")))


def load(path, archive):
    if sha256(path.read_bytes()).hexdigest() != PINS[archive]:
        raise ValueError(f"Checksum mismatch for {archive}")
    dominica = archive == "S01 EC1"
    groups = defaultdict(list)
    errors = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            errors["input"] += 1
            if dominica:
                group = row["Unit"].strip()
                if row["Clan"].strip() != "EC1" or group.upper() in {
                    "", "NA", "N/A", "#N/A", "UNK", "UNKNOWN", "ZZZ",
                }:
                    errors["outside_archive"] += 1
                    continue
                date = row["Date"].strip().replace("-", "/")
                date_format, key = "%d/%m/%Y", "nClicks"
            else:
                group = row["grpvar"].strip()
                if row["recloc"].strip() != "CAR" or not group.isdecimal() or not int(group):
                    errors["outside_archive"] += 1
                    continue
                date = row["date"].strip()
                date_format, key = "%m/%d/%Y", "nclicks"
            try:
                day = datetime.strptime(date, date_format).date()
                if dominica and not 2005 <= day.year <= 2016:
                    raise ValueError
                if not dominica and (day.year > 1995 or day.year != int(row["year"])):
                    raise ValueError
            except ValueError:
                errors["invalid_or_excluded_date"] += 1
                continue
            if row[key].strip() != "5":
                errors["not_five_clicks"] += 1
                continue
            try:
                gaps = tuple(Decimal(row[f"ICI{i}"].strip()) for i in range(1, 5))
            except InvalidOperation:
                errors["invalid_gaps"] += 1
                continue
            if any(not g.is_finite() or g <= Decimal(".015") for g in gaps):
                errors["invalid_gaps"] += 1
                continue
            groups[day].append((group, gaps))
    return groups, dict(errors)


def stratify(days, deduplicate):
    cells = defaultdict(list)
    duplicates = 0
    for day, rows in days.items():
        retained = []
        for group, gaps in rows:
            if deduplicate and any(
                all(abs(a - b) < Decimal(".002") for a, b in zip(gaps, previous))
                for previous in retained
            ):
                duplicates += 1
                continue
            retained.append(gaps)
            cells[day, group].append(gaps)
    return dict(sorted(cells.items())), duplicates


def supported(cells):
    return {key: rows for key, rows in cells.items() if len(rows) >= 20}


def block(day):
    return tuple(day.isocalendar()[:2])


def round_gaps(gaps):
    return tuple(value.quantize(GRID, rounding=ROUND_HALF_UP) for value in gaps)


def round_arrivals(gaps, phase):
    elapsed = phase
    previous = elapsed.quantize(GRID, rounding=ROUND_HALF_UP)
    rounded = []
    for gap in gaps:
        elapsed += gap
        current = elapsed.quantize(GRID, rounding=ROUND_HALF_UP)
        rounded.append(current - previous)
        previous = current
    return rounded


def band(gaps):
    a, b, c, d = gaps
    ratio = (a + b) / (c + d)
    return next((i for i, (low, high) in enumerate(BOUNDS) if low <= ratio < high), 3)


def count(cells, transform):
    return {
        key: tuple(hist[i] for i in range(4))
        for key, rows in cells.items()
        for hist in [Counter(band(transform(row)) for row in rows)]
    }


def contrast(tally):
    left, middle, right, outside = tally
    n = left + middle + right + outside
    return (left - middle) / n, (right - middle) / n


def day_scores(tallies, metric, keep=lambda key: True):
    scores = defaultdict(list)
    for key, values in tallies.items():
        if keep(key):
            scores[key[0]].append(metric(values))
    return {day: mean(values) for day, values in scores.items()}


def estimate(tallies, metric=lambda values: min(contrast(values))):
    daily = day_scores(tallies, metric)
    return mean(daily.values()) if daily else None


def percentile(values, p):
    rank = p * (len(values) - 1)
    bottom = int(rank)
    return values[bottom] + (rank - bottom) * (values[bottom + 1] - values[bottom])


def bootstrap(daily, rng, draws):
    blocks = defaultdict(list)
    for day, value in sorted(daily.items()):
        blocks[block(day)].append(value)
    totals = [(sum(values), len(values)) for values in blocks.values()]
    resamples = []
    for _ in range(draws):
        numerator = denominator = 0
        for value, n in rng.choices(totals, k=len(totals)):
            numerator += value
            denominator += n
        resamples.append(numerator / denominator)
    resamples.sort()
    return [percentile(resamples, p) for p in (.025, .975)]


def omissions(tallies, daily):
    week = defaultdict(list)
    group = defaultdict(set)
    for day, name in tallies:
        group[name].add(day)
    for day, score in daily.items():
        week[block(day)].append(score)
    date_values = [
        mean(score for other, score in daily.items() if day != other)
        for day in daily
    ]
    week_values = [
        mean(score for day, score in daily.items() if block(day) != key)
        for key in week
    ]
    group_values = []
    for name, affected_days in group.items():
        remaining = day_scores(
            tallies, lambda values: min(contrast(values)),
            lambda key: key[0] in affected_days and key[1] != name,
        )
        remaining.update((day, score) for day, score in daily.items() if day not in affected_days)
        if not remaining:
            return {"date": [min(date_values), max(date_values)],
                    "block": [min(week_values), max(week_values)], "group": [None, None]}
        group_values.append(mean(remaining.values()))
    return {
        name: [min(values), max(values)]
        for name, values in zip(("date", "block", "group"), (date_values, week_values, group_values))
    }


def positive_omissions(bounds):
    return all(low is not None and low > 0 for low, _ in bounds.values())


def calibrate(cells):
    rng = Random(176266)
    result = {}
    for setting in ("planted", "flat", "single_shoulder"):
        hits = 0
        for _ in range(200):
            tallies = {}
            for key, rows in cells.items():
                if setting == "planted":
                    weights = (.25, .10, .25, .40)
                elif setting == "flat":
                    weights = (.17, .17, .17, .49)
                elif key[0].isoweekday() % 2:
                    weights = (.27, .16, .16, .41)
                else:
                    weights = (.16, .16, .27, .41)
                histogram = Counter(rng.choices(range(4), weights=weights, k=len(rows)))
                tallies[key] = tuple(histogram[i] for i in range(4))
            daily = day_scores(tallies, lambda values: min(contrast(values)))
            interval = bootstrap(daily, rng, 999)
            if mean(daily.values()) >= .05 and interval[0] > 0 and positive_omissions(omissions(tallies, daily)):
                hits += 1
        result[setting] = hits
    return result


def evaluate(path, archive):
    days, accounting = load(path, archive)
    candidates, duplicates = stratify(days, deduplicate=True)
    cells = supported(candidates)
    dates = {day for day, _ in cells}
    weeks = {block(day) for day in dates}
    result = {
        "accounting": accounting, "code_eligible": sum(map(len, days.values())),
        "near_copies": duplicates, "below_stratum_floor": sum(map(len, candidates.values())) - sum(map(len, cells.values())),
        "calls": sum(map(len, cells.values())), "strata": len(cells), "dates": len(dates), "weeks": len(weeks),
    }
    if len(dates) < 8 or len(weeks) < 5:
        return dict(result, verdict="insufficient support")
    power = calibrate(cells)
    result["calibration_hits_of_200"] = power
    if power["planted"] < 160 or max(power["flat"], power["single_shoulder"]) > 20:
        return dict(result, verdict="inadequate calibration")
    tallies = count(cells, lambda gaps: gaps)
    daily = day_scores(tallies, lambda values: min(contrast(values)))
    point = mean(daily.values())
    interval = bootstrap(daily, Random(176265), 9999)
    omit = omissions(tallies, daily)
    raw, _ = stratify(days, deduplicate=False)
    cases = {"near_copies_restored": estimate(count(supported(raw), lambda gaps: gaps)),
             "gap_rounding": estimate(count(cells, round_gaps))}
    for phase in PHASES:
        cases[f"arrival_rounding_{phase * 1000:.2f}ms"] = estimate(
            count(cells, lambda gaps: round_arrivals(gaps, phase))
        )
    spans = {}
    for low, high in (("0", ".80"), (".80", "1.20"), ("1.20", "Infinity")):
        by_span = supported({
            key: [gaps for gaps in rows if Decimal(low) <= sum(gaps) < Decimal(high)]
            for key, rows in candidates.items()
        })
        spans[f"{low}–{high}"] = {
            "estimate": estimate(count(by_span, lambda gaps: gaps)),
            "strata": len(by_span), "dates": len({day for day, _ in by_span}),
            "calls": sum(map(len, by_span.values())),
        }
    pooled = tuple(map(sum, zip(*tallies.values())))
    verdict = "inconclusive"
    if point >= .05 and interval[0] > 0 and positive_omissions(omit) and all(v > 0 for v in cases.values()):
        verdict = "supported"
    elif interval[1] < .05:
        verdict = "contradicted at five points"
    return dict(
        result, verdict=verdict, estimate=point, interval=interval, omissions=omit,
        point_by_day={day.isoformat(): value for day, value in sorted(daily.items())},
        margins=[estimate(tallies, lambda row: contrast(row)[i]) for i in range(2)],
        pooled_bands=pooled, pooled_contrast=min(contrast(pooled)), sensitivity=cases, spans=spans,
        cells=[{"date": day.isoformat(), "group": group, "bands": counts,
                "weaker_shoulder": ("left" if counts[0] < counts[2] else "right" if counts[2] < counts[0] else "tie")}
               for (day, group), counts in tallies.items()],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dominica", type=Path, required=True)
    parser.add_argument("--idcall", type=Path, required=True)
    args = parser.parse_args()
    results = {archive: evaluate(path, archive) for archive, path in zip(PINS, (args.dominica, args.idcall))}
    print(json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
