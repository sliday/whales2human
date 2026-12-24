"""Replay the registered S782M between-file shape comparison."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
import hashlib
from itertools import combinations
import json
from math import log
from pathlib import Path
import random
from statistics import mean, median

DIGEST = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
PANELS = ("all_marks", "omit_click_2", "omit_click_3")


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("S782M release hash mismatch")
    seen = defaultdict(list)
    counts = Counter(rows=0, other_length=0, invalid=0, duplicates=0, flagged=0, retained=0)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            counts["rows"] += 1
            if row["nclicks"] != "4":
                counts["other_length"] += 1
                continue
            try:
                day = date(*(int(row[field]) for field in ("year", "month", "day")))
                gaps = tuple(Decimal(row[f"ICI{i}"]) for i in (1, 2, 3))
            except (ValueError, InvalidOperation):
                counts["invalid"] += 1
                continue
            area, repertoire, file, label = (
                row[field] for field in ("loc", "grpvar", "file", "codatype")
            )
            if not all((area, repertoire, file, label)) or not all(
                gap.is_finite() and gap > 0 for gap in gaps
            ):
                counts["invalid"] += 1
                continue
            seen[area, day.isoformat(), gaps].append(
                (repertoire, file, label, row["codacontam"])
            )

    visits = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for (area, day, gaps), copies in seen.items():
        if len(copies) > 1:
            counts["duplicates"] += len(copies)
            continue
        repertoire, file, label, quality = copies[0]
        if quality != "clean":
            counts["flagged"] += 1
            continue
        counts["retained"] += 1
        visits[day, area, repertoire][file][label].append(gaps)
    return visits, counts


def center(gaps):
    logarithms = [log(float(gap)) for gap in gaps]
    average = mean(logarithms)
    return tuple(value - average for value in logarithms)


def vectors(gaps):
    first, middle, last = gaps
    return center(gaps), center((first + middle, last)), center((first, middle + last))


def profiles(calls):
    per_panel = zip(*(vectors(gaps) for gaps in calls))
    return tuple(tuple(map(median, zip(*panel))) for panel in per_panel)


def losses(target, other_profiles):
    predictor = tuple(mean(coordinate) / 2 for coordinate in zip(*other_profiles))
    return (
        mean(abs(value - pred) for value, pred in zip(target, predictor)),
        mean(map(abs, target)),
        mean(abs(value + pred) for value, pred in zip(target, predictor)),
    )


def compare(visits):
    cases = {}
    pairs = []
    counts = Counter(
        visits=len(visits), files=sum(map(len, visits.values())), file_pairs=0,
        excluded_file_pairs=0, scored_file_pairs=0, scored_calls=0,
    )
    selected_cells = set()
    for visit, files in sorted(visits.items()):
        fitted = {
            file: {label: profiles(calls) for label, calls in types.items() if len(calls) >= 2}
            for file, types in files.items()
        }
        for earlier, later in combinations(sorted(files), 2):
            counts["file_pairs"] += 1
            shared = sorted(fitted[earlier].keys() & fitted[later].keys())
            if len(shared) < 2:
                counts["excluded_file_pairs"] += 1
                continue
            counts["scored_file_pairs"] += 1
            contrasts = {
                label: [
                    tuple(right - left for left, right in zip(before, after))
                    for before, after in zip(fitted[earlier][label], fitted[later][label])
                ]
                for label in shared
            }
            by_type = []
            for label in shared:
                selected_cells.update((visit, file, label) for file in (earlier, later))
                case = [
                    losses(contrasts[label][panel], [
                        contrasts[other][panel] for other in shared if other != label
                    ])
                    for panel in range(len(PANELS))
                ]
                cases[(*visit, earlier, later, label)] = case
                by_type.append(case)
            pairs.append((visit, panel_average(by_type)))
    counts["scored_calls"] = sum(len(visits[v][f][t]) for v, f, t in selected_cells)
    counts["targets"] = len(cases)
    return cases, pairs, counts


def panel_average(results):
    return tuple(tuple(map(mean, zip(*panel))) for panel in zip(*results))


def average(daily):
    return panel_average(daily.values())


def gain(day):
    return day[0][1] - day[0][0]


def summarize(pairs):
    tables = defaultdict(lambda: defaultdict(list))
    for (day, area, _), values in pairs:
        tables["all"][day].append(values)
        tables[area][day].append(values)
    counts = {scope: {day: len(xs) for day, xs in days.items()} for scope, days in tables.items()}
    daily = {
        scope: {day: panel_average(tables[scope][day]) for day in sorted(tables[scope])}
        for scope in sorted(tables)
    }
    overall = {scope: average(days) for scope, days in daily.items()}
    days = daily["all"]
    deltas = list(map(gain, days.values()))
    rng = random.Random(1882)
    n = len(deltas)
    boot = sorted(mean(deltas[rng.randrange(n)] for _ in range(n)) for _ in range(10_000))
    omission = {
        removed: mean(gain(value) for day, value in days.items() if day != removed)
        for removed in days
    }
    biggest = min(days, key=lambda day: (-counts["all"][day], day))
    low, high = boot[249], boot[9749]
    donor, zero, reversed_loss = overall["all"][0]
    support = n >= 16 and all(len(daily.get(area, ())) >= 6 for area in ("BAL", "HEL"))
    verdict = "inconclusive"
    if not support:
        verdict = "insufficient"
    elif (
        zero - donor >= 0.005 and reversed_loss > donor and low > 0
        and all(gain(overall[area]) > 0 for area in ("BAL", "HEL"))
        and min(omission.values()) > 0
    ):
        verdict = "passes"
    elif high < 0.005:
        verdict = "gain_below_target"
    return {
        "overall": overall, "daily": daily, "daily_pair_counts": counts,
        "ci": (low, high), "omission": omission, "largest_date": biggest, "verdict": verdict,
    }


def print_report(result):
    print("Eligibility", result["counts"])
    print("Scope   Dates  Panel           Donor      Zero       Reversed   Zero minus donor")
    for scope, panel in result["overall"].items():
        for name, (donor, zero, flipped) in zip(PANELS, panel):
            print(f"{scope:<7} {len(result['daily'][scope]):>5}  {name:<14}"
                  f" {donor:.8f} {zero:.8f} {flipped:.8f} {zero - donor:+.8f}")
    print("Decision", result["verdict"])
    print("95% interval", *(f"{x:+.8f}" for x in result["ci"]))
    omission = result["omission"]
    day = result["largest_date"]
    print("Date omissions", f"{min(omission.values()):+.8f}", f"{max(omission.values()):+.8f}")
    print("Largest date omitted", day, f"{omission[day]:+.8f}")
    for day, values in result["daily"]["all"].items():
        print("Date", day, result["daily_pair_counts"]["all"][day], f"{gain(values):+.8f}")
    for key, (panel, *_) in result["cases"]:
        donor, zero, flipped = panel
        if donor >= min(zero, flipped):
            print("Miss", *key, *(f"{x:.8f}" for x in panel))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    visits, input_counts = load(args.csv)
    cases, pairs, pair_counts = compare(visits)
    result = summarize(pairs)
    result["counts"] = dict(input_counts) | dict(pair_counts)
    result["cases"] = list(cases.items())
    if args.json:
        print(json.dumps(result, allow_nan=False))
    else:
        print_report(result)


if __name__ == "__main__":
    main()
