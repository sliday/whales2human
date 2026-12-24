"""The same score by a second program that shares no code.  python -I recount.py FOLDER [seed]
Written from plan.md. Standard library only, about a minute."""
import bisect
import csv
import datetime as dt
import io
import math
import random
import statistics as st
import sys
import zipfile
from collections import defaultdict

folder, rnd = sys.argv[1], random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
SPRING = {"4400837": 27, "4405841": 27, "4405843": 27, "4405963": 27, "4400829": 2, "4405883": 2, "4405910": 2, "4405922": 2}
ZERO = dt.datetime(2007, 1, 1)
sec = lambda s: (dt.datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S") - ZERO).total_seconds() + float("0" + s[19:] if len(s) > 19 else 0)
MARCH0, APRIL0 = sec("2007-03-27 21:50:00"), sec("2007-04-03 00:00:00")


def dives():
    """whale -> [(start, end, depth)], reading each record once"""
    out, open_, count, memo = defaultdict(list), {}, defaultdict(int), {}
    with zipfile.ZipFile(folder + "/accessory.csv.zip") as z:
        name = [n for n in z.namelist() if n.endswith("accessory.csv") and not n.startswith("__")][0]
        for row in csv.DictReader(io.TextIOWrapper(z.open(name), "utf8")):
            w = row["individual-local-identifier"]
            if w not in SPRING or not row["bar:barometric-depth"]:
                continue
            s, depth = row["timestamp"], -float(row["bar:barometric-depth"])
            if s[:16] not in memo:
                memo[s[:16]] = sec(s[:16] + ":00")
            t = memo[s[:16]] + float(s[17:])
            if depth >= 10:
                if w not in open_:
                    open_[w] = (count[w], [])
                open_[w][1].append((t, depth))
            elif w in open_:
                first, d = open_.pop(w)
                below = [q for q, v in d if v >= 200]
                if first > 60 and below and below[-1] - below[0] >= 600:
                    top = max(v for _, v in d)
                    out[w].append((below[0], below[-1], st.median(v for _, v in d if v >= .8 * top)))
            count[w] += 1
    return out


gps = defaultdict(list)
with open(folder + "/gps.csv", newline="") as f:
    for r in csv.DictReader(f):
        if r["individual-local-identifier"] in SPRING and r["location-lat"] and r["location-long"]:
            gps[r["individual-local-identifier"]].append((sec(r["timestamp"]), float(r["location-lat"]), float(r["location-long"])))
for v in gps.values():
    v.sort()


def where(w, t):
    k = bisect.bisect_left(gps[w], (t,))
    if 0 < k < len(gps[w]):
        (a, la, lo), (b, lb, mo) = gps[w][k - 1:k + 1]
        if b - a <= 4 * 3600:
            f = (t - a) / (b - a) if b > a else 0
            return la + f * (lb - la), lo + f * (mo - lo)


by = defaultdict(list)
for w, v in dives().items():
    for h in v:
        if h[0] >= (MARCH0 if SPRING[w] == 27 else APRIL0):
            by[w, int(((h[0] + h[1]) / 2 - 7 * 3600) // 86400)].append(h)
dev = {k: [h[2] - st.fmean(x[2] for x in v) for h in v] for k, v in by.items()}
arms = {"near": defaultdict(list), "apart": defaultdict(list), "far": defaultdict(list)}
for (a, d), u in by.items():
    for b in SPRING:
        if a < b and (b, d) in by:
            for i, p in enumerate(u):
                for j, q in enumerate(by[b, d]):
                    lo, hi = max(p[0], q[0]), min(p[1], q[1])
                    if hi - lo >= 300 and (x := where(a, (lo + hi) / 2)) and (y := where(b, (lo + hi) / 2)):
                        far = 111.2 * math.hypot(x[0] - y[0], (x[1] - y[1]) * math.cos(math.radians(x[0])))
                        arms["near" if far < 3 else "apart" if far < 20 else "far"][(a, d), (b, d)].append((i, j))
one = lambda a, b: "March" if SPRING[a[0]] == SPRING[b[0]] == 27 else "April" if SPRING[a[0]] == SPRING[b[0]] else "mixed"


def value(use, v):
    top = sum(v[a][i] * v[b][j] for (a, b), w in use.items() for i, j in w)
    return top / sum(math.sqrt(sum(v[a][i] ** 2 for i, _ in w) * sum(v[b][j] ** 2 for _, j in w)) for (a, b), w in use.items())


for name, pairs in arms.items():
    for group in ("all", "March", "April"):
        use = {k: w for k, w in pairs.items() if group in ("all", one(*k)) and min(len({i for i, _ in w}), len({j for _, j in w})) >= 3}
        if use:
            got, more, whales = value(use, dev), 0, sorted({t for k in use for t in k})
            for _ in range(1999):
                v = {t: dev[t][(r := rnd.randrange(len(dev[t]))):] + dev[t][:r] for t in whales}
                more += value(use, v) >= got - 1e-12
            print("%-5s %-5s %2d pair-days %3d matches  %+.4f  p %.4f" % (name, group, len(use), sum(map(len, use.values())), got, (1 + more) / 2000))
