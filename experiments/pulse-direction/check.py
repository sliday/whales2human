"""Independent check of the primary comparison on the pinned input."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
from statistics import mean

file = Path(sys.argv[1])
if hashlib.sha256(file.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
    raise SystemExit("Wrong release")
with file.open(encoding="utf-8-sig", newline="") as stream:
    data = list(csv.DictReader(stream))


selected = "106a 114b 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a".split()
scores = []
hits = Counter()
directions = Counter()
for short in selected:
    timeline = []
    for row in data:
        if row["Tag"] != "sw" + short or not row["Focal"]:
            continue
        n = int(row["nClicks"])
        if n < 2 or n > 40:
            continue
        g = [Q(row["ICI" + str(j)] or 0) * 1000 for j in range(1, n)]
        if min(g) <= 0:
            continue
        t = Q(row["TsTo"]) * 1000
        for ordinal, gap in enumerate([0] + g, 1):
            t += gap
            timeline.append((t, int(float(row["Focal"])), Q(row["IPI" + str(ordinal)] or 0)))
    timeline.sort()
    # An isolated pair must be consecutive and its outer neighbors beyond 10 ms.
    daily = []
    for i, (a, b) in enumerate(pairwise(timeline)):
        gap = b[0] - a[0]
        if a[1] == b[1] or not 2 < gap <= 10 or min(a[2], b[2]) <= 0:
            continue
        if i and a[0] - timeline[i-1][0] <= 10:
            continue
        if i+2 < len(timeline) and timeline[i+2][0] - b[0] <= 10:
            continue
        x, y = [int(10 * abs(t[2] - gap) <= 1) for t in [a, b]]
        hits[x, y] += 1
        directions[a[1]] += x-y
        daily.append(x-y)
    if daily:
        scores.append(Q(sum(daily), len(daily)))
print(hits, directions, len(scores), float(mean(scores)))
assert hits == {(0, 0): 73, (1, 1): 14, (1, 0): 9}
assert directions == {0: 8, 1: 1} and len(scores) == 12
assert mean(scores) == Q(221, 1800)
