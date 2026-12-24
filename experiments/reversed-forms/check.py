"""Independent check of the primary comparison on the pinned input."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import permutations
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
    if n == 4:
        g = tuple(ticks(row["ICI" + str(j)]) for j in range(1, n))
        if min(g) > 0:
            observed.append(((day(row), row["loc"], g), row))
frequency = Counter(key for key, row in observed)

calls = [(key[0], key[2], row["codatype"]) for key, row in observed if frequency[key] == 1]
out = defaultdict(list)
counts = Counter()
for hold in {d[0] for d, g, h in calls}:
    training = defaultdict(list)
    for d, g, h in calls:
        if d[0] != hold:
            training[h].append(g)
    medians = {}
    for h, group in training.items():
        m = len(group) // 2
        if len(group) >= 10:
            ordered = [sorted(x) for x in zip(*group)]
            medians[h] = [v[m] + v[-m-1] for v in ordered]
    if len(medians) < 2:
        continue

    def match(g):
        return min((abs(2*g[0]-x) + abs(2*g[1]-y) + abs(2*g[2]-z), h)
                   for h, (x, y, z) in medians.items())

    for d, g, h in calls:
        if d[0] != hold or len(set(g)) != 3:
            continue
        base, label = match(g)
        if label != h:
            continue
        other = 0
        reverse = 0
        for order in permutations(g):
            distance, call = match(order)
            if distance <= base and call != h:
                if order == g[::-1]:
                    reverse += 1
                else:
                    other += 1
        counts.update(calls=1, reverse=reverse, other=other)
        out[d].append(reverse - other/4)
gain = mean(map(mean, out.values()))
print(counts, len(out), gain)
assert counts == dict(calls=2381, reverse=5, other=24)
assert len(out) == 109 and round(gain, 8) == 0.00189063
