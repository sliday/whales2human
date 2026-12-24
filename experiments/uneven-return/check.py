"""Independent check of the primary comparison on the pinned input."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from statistics import mean

file = Path(sys.argv[1])
if hashlib.sha256(file.read_bytes()).hexdigest() != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2":
    raise SystemExit("Wrong release")
with file.open(encoding="utf-8-sig", newline="") as stream:
    data = list(csv.DictReader(stream))


selected = "106a 114b 119a 061b 078a 085a 090a".split()
groups = defaultdict(list)
for row in data:
    if row["REC"][2:6] not in selected:
        continue
    gaps = Q(row["ICI1"]), Q(row["ICI2"])
    value = None
    if min(gaps) > 0 and int(row["nClicks"]) >= 3:
        value = abs(gaps[0] - gaps[1]) / sum(gaps)
    t = Q(row["TsTo"])
    groups[row["REC"]].append((t, int(row["Whale"]), t + sum(gaps), value))

items = defaultdict(list)
issued = 0
for name in sorted(groups):
    calls = sorted(groups[name])
    freq = Counter(c[0] for c in calls)
    for j, a in enumerate(calls):
        if j < 2:
            continue
        b, c = calls[j-2:j]
        if not b[1] == c[1] != a[1]:
            continue
        if not all(freq[t] == 1 and u is not None for t, role, end, u in (b, c, a)):
            continue
        if c[0]-b[0] > 10 or a[0]-c[0] > 10 or b[2] >= c[0] or c[2] >= a[0]:
            continue
        if any(a[0] < r[0] <= a[2] for r in calls):
            continue
        issued += 1
        returns = [r for r in calls if a[2] < r[0] <= a[2]+5 and r[1] == c[1]]
        if not returns or freq[returns[0][0]] != 1 or returns[0][3] is None:
            continue
        items[name[:6]].append(tuple(map(float, (b[3], c[3], a[3], returns[0][3]))))

stats = []
rotations = []
for tag, cases in sorted(items.items()):
    errors = []
    for b, c, a, y in cases:
        predictions = ((b+c)/2, (3*b+3*c+2*a)/8, (3*b+5*c)/8)
        errors.append([abs(v-y) for v in predictions])
    stats.append(tuple(map(mean, zip(*errors))))
    # Post hoc placebo. Break alignment by rotating the other role's values
    # over scored rows in REC and then timestamp order within this date.
    losses = []
    for step in range(len(cases)):
        shifted = cases[step:] + cases[:step]
        losses.append(mean(abs((3*b+3*c+2*d[2])/8-y)
                           for (b, c, a, y), d in zip(cases, shifted)))
    rotations.append(losses)
estimate = tuple(map(mean, zip(*stats)))
print("issued", issued, "scored", sum(map(len, items.values())), "errors", estimate)
assert issued == 140 and sum(map(len, items.values())) == 90 and len(items) == 7
assert tuple(round(e, 8) for e in estimate) == (0.02722638, 0.02557674, 0.02810117)
at_least_as_good = n = 0
for x in product(*rotations):
    n += 1
    at_least_as_good += int(sum(x) <= sum(stats[k][1] for k in range(len(stats))) + 1e-12)
print("post hoc mean rotated error", mean(map(mean, rotations)), "at least as good", at_least_as_good, "/", n)
