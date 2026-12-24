"""Second calculation for the fifth plan, no shared code. Usage: air_check.py clall.txt  (standard library)

Median clicks in a series, deeper against shallower half of the pauses of a tag, for announced and abrupt pauses.
"""
import math
import random
import statistics as st
import sys
from collections import defaultdict

random.seed(5)
times = defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        p = line.split()
        if p[3] != "NA":
            times[p[2].strip('"')].append((float(p[1]), float(p[3])))
out = {True: {}, False: {}}
for tag, rows in times.items():
    rows.sort()
    found, run = {True: [], False: []}, []
    for (t0, z0), (t1, _) in zip(rows, rows[1:]):
        g = t1 - t0
        if .2 <= g <= 2.5:
            run.append(g)
            continue
        if g >= 3 and len(run) >= 21 and z0 > 100:
            r = run[-1] / st.median(run[-6:-1])
            if 1.05 < r < 1.4 or .98 < r < 1.02:
                found[r > 1.05].append((z0, len(run) + 1))
        run = []
    for kind, v in found.items():
        if len(v) >= 10:
            v.sort()
            h = len(v) // 2
            a, b = v[:h], v[-h:]
            press = math.log((1 + st.median(z for z, _ in b) / 10) / (1 + st.median(z for z, _ in a) / 10))
            if press > .1:
                out[kind][tag] = math.log(st.median(n for _, n in b) / st.median(n for _, n in a)) / press
for name, v in (("announced", list(out[True].values())), ("abrupt", list(out[False].values())), ("announced minus abrupt, tags with both", [out[True][t] - out[False][t] for t in out[True] if t in out[False]])):
    d = sorted(st.median(random.choices(v, k=len(v))) for _ in range(3000))
    print(f"{name}: median slope {st.median(v):+.2f} ({d[37]:+.2f} to {d[2962]:+.2f}), tags {len(v)}, below zero {sum(x < 0 for x in v)}")
