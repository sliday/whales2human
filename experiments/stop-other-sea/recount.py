"""A second count of the planned score, written from plan.md: plain loops over dives, chance by dealing.   recount.py DIVES.CSV"""
import csv
import random
import sys
from datetime import datetime, timezone
from statistics import mean

zero = datetime(2007, 3, 27, 18, 50, tzinfo=timezone.utc)
hunts = {}
for r in csv.DictReader(open(sys.argv[1])):
    a, b = [(datetime.strptime(r[k], "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc) - zero).total_seconds() / 60 for k in ("start_utc", "end_utc")]
    if a >= 360 and (r["whale"] != "4405843" or a < 840) and b - a - 7.9 >= 5:
        hunts.setdefault(r["whale"], []).append((a, b - a))         # both hunts start and end by the same shifts, so dive times will do


def score(h):
    got = []
    for w, mine in h.items():
        for v, theirs in h.items():
            if v == w:
                continue
            for t, long in theirs:
                for n, (u, mylong) in enumerate(mine):
                    end = t + long - 5
                    age = end - (u + 2.9)
                    if 3 <= abs(u - t) < 15 and age >= 5 and u + mylong - 5 > end:
                        rest = [x - 7.9 for m, (_, x) in enumerate(mine) if m != n and x - 7.9 > age]
                        if rest:
                            got.append(mylong - 7.9 - mean(rest))
    return mean(got), len(got)


random.seed(5)
real, n = score(hunts)
null = []
for _ in range(1999):
    world = {}
    for w, m in hunts.items():
        long = [x for _, x in m]
        random.shuffle(long)
        world[w] = [(u, x) for (u, _), x in zip(m, long)]
    null.append(score(world)[0])
print(f"{n} cases, {real:+.3f} min, chance {mean(null):+.3f}, p {(1 + sum(x <= real for x in null)) / 2000:.4f}")
