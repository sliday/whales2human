"""Reanalyse one pinned CSV. Add --cases to inspect the comparison units."""
import csv
from datetime import date
from itertools import combinations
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
    if not (3 <= n <= 10):
        counts["length"] += 1
        continue
    try:
        day = date(*(int(row[name]) for name in ("year", "month", "day")))
    except ValueError:
        counts["date"] += 1
        continue
    if not all(row[name] for name in ("loc", "grpvar", "file", "codatype")):
        counts["metadata"] += 1
        continue
    gaps = tuple(D(row[f"ICI{j}"] or "NaN") for j in range(1, n))
    if not all(g.is_finite() and g > 0 for g in gaps):
        counts["intervals"] += 1
        continue
    groups[day, row["loc"], gaps].append((i, row))

visits = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
for (day, area, gaps), group in groups.items():
    if len(group) != 1:
        counts["duplicates"] += len(group)
        continue
    i, row = group[0]
    visits[day, area, row["grpvar"]][row["file"]][row["codatype"], len(gaps)+1].append(sum(gaps))
    counts["calls"] += 1
    counts["clicks"] += len(gaps)+1


def direction(x, y):
    return (x > y) - (x < y)


for guard in (False, True):
    result = defaultdict(list)
    stat = Counter(visits=len(visits))
    used = set()
    selected = set()
    for visit, files in sorted(visits.items()):
        stat["files"] += len(files)
        for first, second in combinations(sorted(files), 2):
            a, b = files[first], files[second]
            labels = sorted(a.keys() & b.keys())
            diffs = {label: direction(median(a[label]), median(b[label])) for label in labels}
            scores = []
            for u, v in combinations(labels, 2):
                if guard and u[1] == v[1]:
                    continue
                score = (1 + diffs[u] * diffs[v]) / 2
                scores.append(score)
                selected.update((visit, f, form) for f in (first, second) for form in (u, v))
                stat[{0:"opposite", 0.5:"tied", 1:"same"}[score]] += 1
                if details:
                    print("case", guard, visit, first, second, u, v, score)
            if scores:
                used.add(visit)
                stat["file pairs"] += 1
                result[visit[0]].append((mean(scores), mean(scores) - 0.5))
            else:
                stat["excluded pairs"] += 1
    stat["calls in comparisons"] = sum(len(visits[v][f][u]) for v, f, u in selected)
    stat["clicks in comparisons"] = sum(u[1]*len(visits[v][f][u]) for v, f, u in selected)
    print(counts, "guard", guard, "used visits", len(used), stat)
    summarize("Guard" if guard else "Main", result, ["agreement", "excess"])
