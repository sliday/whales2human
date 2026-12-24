"""Reanalyse one pinned CSV. Add --cases to inspect the comparison units."""
import csv
import re
from datetime import datetime
from itertools import combinations
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45":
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
    try:
        day = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date()
    except ValueError:
        counts["bad date"] += 1
        continue
    if not 2005 <= day.year <= 2012:
        counts["other years"] += 1
        continue
    n = int(row["nClicks"])
    if not 4 <= n <= 10:
        counts["length"] += 1
        continue
    gaps = tuple(D(row[f"ICI{j}"] or "NaN") for j in range(1, n))
    if not all(g.is_finite() and g > 0 for g in gaps):
        counts["intervals"] += 1
        continue
    groups[day, gaps].append((i, row))

cells = defaultdict(lambda: [[], []])
for (day, gaps), group in groups.items():
    if len(group) != 1:
        counts["duplicates"] += len(group)
        continue
    i, row = group[0]
    idn, unit, label = (row[k].strip() for k in ("IDN", "Unit", "CodaType"))
    if not re.fullmatch("[a-zA-Z]", unit) or not label or "NOISE" in label.upper():
        counts["unit or type"] += 1
        continue
    if idn != "0" and not re.fullmatch("[1-9][0-9]{3}", idn):
        counts["id"] += 1
        continue
    fractions = tuple(g / sum(gaps) for g in gaps)
    cells[day, unit, label, len(gaps)+1][int(idn != "0")].append((idn, fractions, i))
    counts["anonymous" if idn == "0" else "named"] += 1


def distances(items, distinct=False):
    return [sum(abs(x-y) for x, y in zip(a, b))/2
            for (i, a, _), (j, b, _) in combinations(items, 2)
            if not distinct or i != j]


print(counts, "cells", len(cells))
for guard in (False, True):
    stats = Counter()
    result = defaultdict(list)
    for key, (anonymous, named) in sorted(cells.items()):
        if min(len(anonymous), len(named)) < 2:
            stats["one side too small"] += 1
            continue
        ref = distances(named, guard)
        if not ref:
            stats["single ID"] += 1
            continue
        target = distances(anonymous)
        x, y = mean(target), mean(ref)
        stats["anonymous pairs"] += len(target)
        stats["named pairs"] += len(ref)
        stats["cells"] += 1
        stats["calls"] += len(anonymous) + len(named)
        stats["clicks"] += (len(anonymous) + len(named)) * key[3]
        stats["nonpositive cells"] += int(x <= y)
        result[key[0]].append((x, y, x-y))
        if details:
            print("case", guard, key, len(target), len(ref), float(x-y))
    print("guard", guard, stats)
    summarize("Dispersion", result, ["anonymous", "named", "difference"])
