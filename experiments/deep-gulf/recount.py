"""Predictions A, B and D again, from the text of plan.md with plain loops. python3 recount.py TRAINS RECORDER [RECORDER ...]"""
import bisect
import csv
import gzip
import math
import random
import sys
from collections import defaultdict

leave = {(r["place"], int(r["day"])) for r in csv.DictReader(open("known-days.csv"))}
rows = []
for r in csv.DictReader(gzip.open(sys.argv[1], "rt")):
    if r["recorder"] not in sys.argv[2:] or (r["recorder"].split("_")[1], int(float(r["hour"]) // 24)) in leave:
        continue
    if r["recorder"] == "dep04_s9" and r["file"] >= "20200402":          # these files repeat recordings of S7 from 2018
        continue
    if float(r["jitter"]) < 0.045 and float(r["pace"]) < 1.2 and int(r["clicks"]) >= 25:
        s = float(r["spacing"])
        sized = float(r["peak"]) > 5 and float(r["peak"]) > 1.3 * float(r["second"]) and 2.2 < s < 7
        rows.append(dict(d=r["recorder"], place=r["recorder"].split("_")[1], h=float(r["hour"]), y=math.log(float(r["pace"])), s=s, sized=sized))


def centre(v):
    g = defaultdict(list)
    for x in v:
        g[x["d"]].append(x["y"])
    m = {k: sum(q) / len(q) for k, q in g.items()}
    return [dict(x, z=x["y"] - m[x["d"]]) for x in v]


def pairs(v, lo, hi, rule):
    v.sort(key=lambda x: x["h"])
    h = [x["h"] for x in v]
    return [(a, b) for a in range(len(v)) for b in range(bisect.bisect_left(h, h[a] + lo), bisect.bisect_left(h, h[a] + hi)) if a != b and rule(v[a], v[b])]


def weeks(v, p):
    n = defaultdict(int)
    for a, b in p:
        n[a] += 1
        n[b] += 1
    s = defaultdict(lambda: [0.0, 0.0])
    for a, b in p:
        w, k = 1 / math.sqrt(n[a] * n[b]), (v[a]["d"], int(v[a]["h"] // 168))
        s[k][0] += w * v[a]["z"] * v[b]["z"]
        s[k][1] += w * (v[a]["z"] ** 2 + v[b]["z"] ** 2) / 2
    return s


def bounds(units, f, reps=2000):
    random.seed(5)
    r = sorted(f(random.choices(units, k=len(units))) for _ in range(reps))
    return f"{f(units):+.2f} ({r[int(reps * .025) - 1]:+.2f} to {r[int(reps * .975) - 1]:+.2f})"


ratio = lambda s, u: sum(s[k][0] for k in u if k in s) / max(sum(s[k][1] for k in u if k in s), 1e-9)
all_, sized = centre(rows), centre([x for x in rows if x["sized"]])
other = lambda a, b: a["d"] == b["d"] and abs(a["s"] - b["s"]) >= 0.15
near = pairs(sized, 0.5, 3.1, other)
N, L = weeks(sized, near), weeks(sized, pairs(sized, 24.0, 72.0, other))
print("A", bounds(sorted(N), lambda u: ratio(N, u)), len(near), "pairs", len(N), "weeks")
print("B", bounds(sorted({(x["d"], int(x["h"] // 168)) for x in sized}), lambda u: ratio(N, u) - ratio(L, u)))
if len({x["place"] for x in all_}) > 1:
    far = pairs(all_, 0.0, 0.5, lambda a, b: a["place"] != b["place"])
    F = weeks(all_, far)
    print("D", bounds(sorted(F), lambda u: ratio(F, u)), len(far), "pairs", len(F), "weeks")
