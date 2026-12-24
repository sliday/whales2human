"""Recompute the frozen weight-transfer result from the primary CSVs."""
import csv
import hashlib
import json
import math
import random
import re
import sys
from collections import defaultdict
from datetime import date
from fractions import Fraction
from itertools import groupby
from pathlib import Path
from statistics import mean

HASHES = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
)


def fold(day):
    return int.from_bytes(hashlib.sha256(day.encode()).digest(), "big") % 5


def read_records(path, index):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == HASHES[index]
    columns = ("nClicks", "Date", "CodaType") if index == 0 else ("nclicks", "date", "coda_type")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, fields in enumerate(csv.DictReader(stream), 2):
            try:
                if int(fields[columns[0]]) != 5:
                    continue
                text = fields[columns[1]]
                if index == 0 and re.fullmatch(r"[0-9]{1,2}([-\/])[0-9]{1,2}\1[0-9]{4}", text):
                    day, month, year = map(int, text.replace("/", "-").split("-"))
                    iso = date(year, month, day).isoformat()
                elif index == 1 and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
                    parsed = date.fromisoformat(text)
                    if parsed.year != int(fields["year"]):
                        continue
                    iso = parsed.isoformat()
                else:
                    continue
                label = fields[columns[2]].strip()
                if label.casefold() in ("", "na", "n/a", "#n/a") or "noise" in label.casefold():
                    continue
                gaps = tuple(Fraction(fields[f"ICI{i}"]) for i in range(1, 5))
                if min(gaps) < Fraction(15, 1000):
                    continue
            except (ValueError, ZeroDivisionError):
                continue
            yield number, iso, label, gaps


def select(records):
    conflicts = 0
    selected = []
    for _, day_group in groupby(sorted(records, key=lambda row: (row[1], row[3])), key=lambda row: row[1]):
        rows = list(day_group)
        places = range(len(rows))
        neighbors = [set() for _ in rows]
        for left in places:
            for right in range(left + 1, len(rows)):
                if rows[right][3][0] - rows[left][3][0] > Fraction(1, 500):
                    break
                if max(abs(a - b) for a, b in zip(rows[left][3], rows[right][3])) <= Fraction(1, 500):
                    neighbors[left].add(right)
                    neighbors[right].add(left)
        unvisited = set(places)
        while unvisited:
            pending = {min(unvisited)}
            component = set()
            while pending:
                node = pending.pop()
                component.add(node)
                pending.update(neighbors[node] - component)
            selected.append(min((rows[p] for p in component), key=lambda row: row[0]))
            conflicts += len({rows[p][2] for p in component}) > 1
            unvisited.difference_update(component)
    return selected, conflicts


def measurements(gaps):
    logs = [math.log(float(value)) for value in gaps]
    center = math.fsum(logs) * 0.25
    return (center,) + tuple(value - center for value in logs)


def predictions(training, tests):
    known = defaultdict(list)
    for _, day, label, coordinates in training:
        known[label].append((day, coordinates))
    types = sorted(
        label for label, items in known.items()
        if len(items) >= 20 and len(set(day for day, _ in items)) >= 3
    )
    assert len(types) >= 2, "not enough candidate labels"
    center = {}
    for label in types:
        matrix = [coordinates for _, coordinates in known[label]]
        center[label] = [math.fsum(column) / len(matrix) for column in zip(*matrix)]
    errors = [
        tuple(coord - value for coord, value in zip(coordinates, center[label]))
        for label in types for _, coordinates in known[label]
    ]
    scales = [max(0.01, math.sqrt(math.fsum(x * x for x in col) / len(errors))) for col in zip(*errors)]
    result = {}
    for number, day, label, coordinates in tests:
        pair = {}
        for name in types:
            tempo, *rhythm = [(x - y) / scale for x, y, scale in zip(coordinates, center[name], scales)]
            pair[name] = tempo * tempo, math.fsum(x * x for x in rhythm) * 0.25
        guesses = [
            min(types, key=lambda name: (weight * pair[name][0] + (8 - weight) * pair[name][1]) / 8)
            for weight in range(9)
        ]
        result[number] = day, label, guesses, label not in center
    return result


def choose(items):
    days = defaultdict(list)
    for day, label, guesses, _ in items:
        days[day].append([guess == label for guess in guesses])
    totals = [Fraction(0) for _ in range(9)]
    for rows in days.values():
        for i, uses in enumerate(zip(*rows)):
            totals[i] += Fraction(sum(uses), len(rows))
    return max(range(9), key=lambda i: (totals[i], -abs(4 - i), -i))


def study(records, screened):
    if screened:
        records, conflicts = select(records)
    else:
        conflicts = 0
    blocks = [[] for _ in range(5)]
    for number, day, label, gaps in records:
        blocks[fold(day)].append((number, day, label, measurements(gaps)))
    assert len({day for _, day, _, _ in records}) >= 20 and all(blocks)
    pooled = {}
    weights = []
    for i in range(5):
        other = [j for j in range(5) if i != j]
        pooled.update(predictions([row for j in other for row in blocks[j]], blocks[i]))
        calibration = []
        for j in other:
            train = [row for k in other if j != k for row in blocks[k]]
            calibration.extend(predictions(train, blocks[j]).values())
        weights.append(choose(calibration))
    return pooled, weights, choose(pooled.values()), conflicts


def recount(own, other, seed):
    cases, tune, export, conflicts = own
    adopted = other[2]
    daily = defaultdict(list)
    sha = hashlib.sha256()
    for number, (day, label, guesses, absent) in sorted(cases.items()):
        names = [guesses[tune[fold(day)]], guesses[adopted], guesses[4]]
        daily[day].append([*(int(name == label) for name in names), int(absent), int(len(set(guesses)) > 1)])
        sha.update((json.dumps([number, *names], separators=(",", ":")) + "\n").encode())
    days = sorted(daily)
    averages = [tuple(math.fsum(col) / len(daily[day]) for col in zip(*daily[day])) for day in days]
    individual_totals = [sum(col) for col in zip(*(row for day in days for row in daily[day]))]
    omitted = min(days, key=lambda day: (-len(daily[day]), day))
    omission = list(map(mean, zip(*(x for day, x in zip(days, averages) if day != omitted))))[:3]
    penalties = [
        sum(row[0] - row[1] for row in daily[day]) / len(daily[day])
        for day in days
    ]
    rng = random.Random(seed)
    samples = sorted(
        math.fsum(penalties[int(rng.random() * len(days))] for _ in days) / len(days)
        for _ in range(19_999)
    )
    bounds = []
    for q in (0.0125, 0.9875):
        i, weight = divmod(q * (len(samples) - 1), 1)
        k = int(i)
        bounds.append(samples[k] * (1 - weight) + samples[k + 1] * weight)
    return {
        "rows": len(cases),
        "dates": len(days),
        "correct_local_import_fixed_absent_varying": individual_totals,
        "weights_local_import_export": [*[i / 8 for i in tune], adopted / 8, export / 8],
        "accuracy_local_import_fixed": list(map(mean, zip(*averages)))[:3],
        "interval": bounds,
        "omission_date": omitted,
        "omission_penalty": omission[0] - omission[1],
        "conflicting_clusters": conflicts,
        "predictions_sha256": sha.hexdigest(),
    }


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: check.py DOMINICA.csv PACIFIC.csv")
    records = [list(read_records(Path(path), i)) for i, path in enumerate(sys.argv[1:])]
    results = {}
    for screened in (True, False):
        own, other = [study(rows, screened) for rows in records]
        results["screened" if screened else "duplicates_retained"] = {
            "S01": recount(own, other, seed=2601),
            "S02": recount(other, own, seed=2602),
        }
    expected = {
        ("screened", "S01"): (5672, 92, "78e2eeb8b2e5a58e5065bd3ac5e12073e9d346bf0af2bf5bfb67ec671bfa506b"),
        ("screened", "S02"): (6459, 218, "f0d1d80b5eaa1d8d3ae4fb78318a80dd87c3b0def17b6abc8936e89d521b54de"),
        ("duplicates_retained", "S01"): (6105, 92, "0db83da7f7b6c342383638bcb6a79d868417eaf992646cedf6409fcd1b46a57a"),
        ("duplicates_retained", "S02"): (7004, 218, "b2bcae7b11709b5984c3127de615926325932a4879158f1b7be4f0d802ad28c3"),
    }
    for (mode, source), counts in expected.items():
        actual = results[mode][source]
        assert tuple(actual[key] for key in ("rows", "dates", "predictions_sha256")) == counts, (mode, source)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
