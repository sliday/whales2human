"""A second count from the tables with other code: no numpy, a chance by shuffling, and an interval by leaving out one week at a time.

    python3 -I recount.py pieces.csv"""
import csv
import datetime as dt
import math
import random
import sys

groups = {}
for r in csv.DictReader(open(sys.argv[1])):
    if r["pace"] and float(r["pace"]) < .8:
        groups.setdefault((r["deployment"], r["day"], "day" if float(r["solar_hour"]) < 15 else "evening"), []).append(math.log(float(r["pace"])))
unit = [(dep, dep.split("_")[1] + str(dt.date.fromisoformat(day).toordinal() // 7), half, sum(v) / len(v)) for (dep, day, half), v in sorted(groups.items())]


def difference(rows):
    top = low = 0
    for dep in sorted({r[0] for r in rows}):
        a = [r[3] for r in rows if r[0] == dep and r[2] == "day"]
        b = [r[3] for r in rows if r[0] == dep and r[2] == "evening"]
        if a and b:
            w = len(a) * len(b) / (len(a) + len(b))
            top += w * (sum(a) / len(a) - sum(b) / len(b))
            low += w
    return top / low


d = difference(unit)
weeks = sorted({r[1] for r in unit})
j = [difference([r for r in unit if r[1] != w]) for w in weeks]
m = sum(j) / len(j)
se = math.sqrt((len(j) - 1) / len(j) * sum((x - m) ** 2 for x in j))
pc = lambda x: f"{100 * (math.exp(x) - 1):+.1f}%"
print(f"{len(unit)} units, {sum(r[2] == 'day' for r in unit)} by day, {len(weeks)} weeks")
print(f"day against evening {pc(d)}, 95% {pc(d - 1.96 * se)} to {pc(d + 1.96 * se)} (one week left out at a time)")
rng, hits = random.Random(1), 0
for _ in range(1000):                                   # which half is which, shuffled inside each deployment
    out = []
    for dep in sorted({r[0] for r in unit}):          # sorted, so that the seed gives the same shuffles on every run
        k = [r for r in unit if r[0] == dep]
        h = [r[2] for r in k]
        rng.shuffle(h)
        out += [(r[0], r[1], x, r[3]) for r, x in zip(k, h)]
    hits += abs(difference(out)) >= abs(d)
print(f"as large by chance in {hits} of 1,000 shuffles")
