"""Reanalyse one pinned CSV. Add --cases to inspect the comparison units."""
import csv
from datetime import date
from statistics import median
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
    raise SystemExit("Wrong release")
with path.open(encoding="utf-8-sig", newline="") as stream:
    rows = list(csv.DictReader(stream))
counts = Counter(rows=len(rows))
details = "--cases" in sys.argv


def summarize(name, grouped, labels):
    print(name, "date N", *labels)
    daily = []
    for day, sample in sorted(grouped.items()):
        values = [float(mean(column)) for column in zip(*sample)]
        print(day, len(sample), *[f"{v:.8f}" for v in values])
        daily.append(values)
    if len(daily) < 2:
        print("No deletion estimate")
        return
    for label, values in zip(labels, zip(*daily)):
        omissions = [(sum(values) - v) / (len(values) - 1) for v in values]
        print(label, f"{mean(values):.8f}", "omit", f"{min(omissions):.8f}",
              f"{max(omissions):.8f}", "positive", sum(v > 0 for v in values),
              "/", len(values))


groups = defaultdict(list)
for i, row in enumerate(rows, 2):
    n = int(row["nclicks"])
    if not (n == 4):
        counts["length"] += 1
        continue
    try:
        day = date(*(int(row[name]) for name in ("year", "month", "day")))
    except ValueError:
        counts["date"] += 1
        continue
    if not all(row[name] for name in ("loc", "codatype")):
        counts["metadata"] += 1
        continue
    gaps = tuple(D(row[f"ICI{j}"] or "NaN") for j in range(1, n))
    if not all(g.is_finite() and g > 0 for g in gaps):
        counts["intervals"] += 1
        continue
    groups[day, row["loc"], gaps].append((i, row))

calls = []
for (day, area, gaps), group in groups.items():
    if len(group) != 1:
        counts["duplicates"] += len(group)
        continue
    i, row = group[0]
    calls.append((day, gaps, i, row["codatype"]))
counts["calls"] = len(calls)


def nearest(query, library):
    return min((sum(abs(a-b) for a, b in zip(query, model)), label)
               for label, model in library.items())


by_date = defaultdict(list)
order = [(2, 1, 0), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1)]
for year in sorted({x[0].year for x in calls}):
    training = defaultdict(list)
    for day, gaps, _, label in calls:
        if day.year != year:
            training[label].append(gaps)
    templates = {key: tuple(map(median, zip(*bank))) for key, bank in training.items()
                 if len(bank) >= 10}
    tests = 0
    for day, gaps, i, label in calls:
        if day.year != year:
            continue
        if len(templates) < 2:
            counts["too few templates"] += 1
            continue
        dist, original = nearest(gaps, templates)
        if original != label:
            counts["wrong original"] += 1
            continue
        if len(set(gaps)) < 3:
            counts["tied gaps"] += 1
            continue
        hits = []
        for perm in order:
            error, winner = nearest([gaps[j] for j in perm], templates)
            hits.append(int(winner != original and error <= dist))
        control = mean(hits[1:])
        by_date[day].append((hits[0], control, hits[0]-control))
        tests += 1
        counts["scored"] += 1
        counts["reversed"] += hits[0]
        counts["other hits"] += sum(hits[1:])
        counts["losses"] += int(hits[0] < control)
        counts["wins"] += int(hits[0] > control)
        if details:
            print("case", day, i, *hits)
    print("year", year, "templates", len(templates), "scored", tests)
print(counts)
summarize("Transformations", by_date, ["reverse", "scramble", "gain"])
