"""Independent check of the primary comparison on the pinned input."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from statistics import mean

file = Path(sys.argv[1])
if hashlib.sha256(file.read_bytes()).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
    raise SystemExit("Wrong release")
with file.open(encoding="utf-8-sig", newline="") as stream:
    data = list(csv.DictReader(stream))


def ticks(token):
    scaled = Q(token) * 10**9
    assert scaled.denominator == 1
    return int(scaled)


def day(r):
    return tuple(int(r[field]) for field in ("year", "month", "day"))


observed = []
for row in data:
    n = int(row["nclicks"])
    if 3 <= n <= 10:
        g = tuple(ticks(row["ICI" + str(j)]) for j in range(1, n))
        if min(g) > 0:
            observed.append(((day(row), row["loc"], g), row))
frequency = Counter(key for key, row in observed)

# Use twice the median in integer nanoseconds. Start with label pairs,
# then find common files, reversing the primary traversal.
def total(v):
    x = sorted(v)
    k = len(x) // 2
    return x[k] + x[-k-1]


library = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
for (day_id, loc, intervals), row in observed:
    if frequency[day_id, loc, intervals] == 1:
        key = day_id, loc, row["grpvar"]
        label = row["codatype"], len(intervals)
        library[key][label][row["file"]].append(sum(intervals))
for guard in (False, True):
    record = defaultdict(list)
    for visit, forms in library.items():
        for x, y in combinations(forms, 2):
            if guard and x[1] == y[1]:
                continue
            for a, b in combinations(sorted(forms[x].keys() & forms[y].keys()), 2):
                dx = total(forms[x][a]) - total(forms[x][b])
                dy = total(forms[y][a]) - total(forms[y][b])
                record[visit, a, b].append(1 if dx*dy > 0 else 0 if dx*dy < 0 else 0.5)
    grouped = defaultdict(list)
    for (visit, _, _), values in record.items():
        grouped[visit[0]].append(mean(values))
    result = len(grouped), len(record), sum(map(len, record.values())), round(mean(map(mean, grouped.values())), 8)
    print("guard", guard, result)
    assert result == ((47, 174, 690, 0.59165757) if guard else (57, 308, 1153, 0.64349871))
