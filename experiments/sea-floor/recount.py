"""The same numbers by a second program that shares no code.  python -I recount.py FOLDER CHART [seed]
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

folder, box = sys.argv[1], sys.argv[2]
rnd = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 7)
GROUP = ("4400837", "4405841", "4405843", "4405963")
ZERO = dt.datetime(2007, 1, 1)
sec = lambda s: (dt.datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S") - ZERO).total_seconds() + float("0" + s[19:] if len(s) > 19 else 0)
START = sec("2007-03-27 21:50:00")

# the chart
grid, lats, lons, want = [], None, None, None
for s in open(box):
    if s.startswith("["):
        grid.append([-float(v) for v in s.split(",")[1:]])
    elif want == "lat":
        lats, want = [float(v) for v in s.split(",")], None
    elif want == "lon":
        lons, want = [float(v) for v in s.split(",")], None
    elif s.startswith("z.lat["):
        want = "lat"
    elif s.startswith("z.lon["):
        want = "lon"


def floor(place):
    if place is None:
        return None
    i, j = (place[0] - lats[0]) / (lats[1] - lats[0]), (place[1] - lons[0]) / (lons[1] - lons[0])
    if not (0 <= i <= len(lats) - 1 and 0 <= j <= len(lons) - 1):
        return None
    a, b = min(int(i), len(lats) - 2), min(int(j), len(lons) - 2)
    f, g = i - a, j - b
    return grid[a][b] * (1 - f) * (1 - g) + grid[a + 1][b] * f * (1 - g) + grid[a][b + 1] * (1 - f) * g + grid[a + 1][b + 1] * f * g


def dives():
    """whale -> [(start, end, hunting depth, greatest depth)], reading each record once"""
    out, open_, count, memo = defaultdict(list), {}, defaultdict(int), {}
    with zipfile.ZipFile(folder + "/accessory.csv.zip") as z:
        name = [n for n in z.namelist() if n.endswith("accessory.csv") and not n.startswith("__")][0]
        for row in csv.DictReader(io.TextIOWrapper(z.open(name), "utf8")):
            w = row["individual-local-identifier"]
            if w not in GROUP or not row["bar:barometric-depth"]:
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
                    out[w].append((below[0], below[-1], st.median(v for _, v in d if v >= .8 * top), top))
            count[w] += 1
    return out


gps = defaultdict(list)
with open(folder + "/gps.csv", newline="") as f:
    for r in csv.DictReader(f):
        if r["individual-local-identifier"] in GROUP and r["location-lat"] and r["location-long"]:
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
        if h[0] >= START:
            by[w, int(((h[0] + h[1]) / 2 - 7 * 3600) // 86400)].append(h)
pairs = defaultdict(list)
for (a, d), u in by.items():
    for b in GROUP:
        if a < b and (b, d) in by:
            for i, p in enumerate(u):
                for j, q in enumerate(by[b, d]):
                    lo, hi = max(p[0], q[0]), min(p[1], q[1])
                    if hi - lo >= 300 and (x := where(a, (lo + hi) / 2)) and (y := where(b, (lo + hi) / 2)):
                        if 111.2 * math.hypot(x[0] - y[0], (x[1] - y[1]) * math.cos(math.radians(x[0]))) < 3:
                            pairs[(a, d), (b, d)].append((i, j))
three = lambda w: min(len({i for i, _ in w}), len({j for _, j in w})) >= 3
pairs = {k: w for k, w in pairs.items() if three(w)}
days = sorted({t for k in pairs for t in k})
mid = {t: [(h[0] + h[1]) / 2 for h in by[t]] for t in days}
real = {t: [floor(where(t[0], m)) for m in mid[t]] for t in days}


def value(use, v):
    top = sum(v[a][i] * v[b][j] for (a, b), w in use.items() for i, j in w)
    return top / sum(math.sqrt(sum(v[a][i] ** 2 for i, _ in w) * sum(v[b][j] ** 2 for _, j in w)) for (a, b), w in use.items())


def numbers(fl):
    """follow, slope, agreement, agreement with the floor out; deviations are kept at the hunt's own index"""
    ok = {t: [i for i, b in enumerate(fl[t]) if b is not None] for t in days}
    ok = {t: k for t, k in ok.items() if len(k) >= 3}
    x, y = {}, {}
    for t, k in ok.items():
        md, mb = st.fmean(by[t][i][2] for i in k), st.fmean(fl[t][i] for i in k)
        x[t], y[t] = {i: by[t][i][2] - md for i in k}, {i: fl[t][i] - mb for i in k}
    xy = sum(x[t][i] * y[t][i] for t in x for i in x[t])
    yy = sum(v * v for t in y for v in y[t].values())
    den = sum(math.sqrt(sum(v * v for v in x[t].values()) * sum(v * v for v in y[t].values())) for t in x)
    slope = xy / yy if yy else 0.
    left = {t: {i: x[t][i] - slope * y[t][i] for i in x[t]} for t in x}
    use = {(a, b): [(i, j) for i, j in w if a in x and b in x and i in x[a] and j in x[b]] for (a, b), w in pairs.items()}
    use = {k: w for k, w in use.items() if w and three(w)}
    return (xy / den if den else 0.), slope, value(use, x), value(use, left), len(use), sum(map(len, use.values()))


def quart(v, q):
    v = sorted(v)
    k = (len(v) - 1) * q
    return v[int(k)] + (k - int(k)) * (v[min(int(k) + 1, len(v) - 1)] - v[int(k)])


all_dev = {t: [h[2] - st.fmean(g[2] for g in by[t]) for h in by[t]] for t in days}
print("%d pairs and dates, %d dates, %d matches, %d whales and dates, %d hunts, %d with a floor" % (
    len(pairs), len({a[1] for a, _ in pairs}), sum(map(len, pairs.values())), len(days), sum(len(by[t]) for t in days), sum(b is not None for t in days for b in real[t])))
print("agreement on all hunts %+.4f" % value(pairs, all_dev))
B = [(b, h[2], h[3]) for t in days for b, h in zip(real[t], by[t]) if b is not None]
room = [b - g for b, _, g in B]
print("charted floor median %.0f m, hunting depth median %.0f m, greatest depth median %.0f m, room median %.0f m, a quarter under %.0f m" % (
    st.median(b for b, _, _ in B), st.median(d for _, d, _ in B), st.median(g for _, _, g in B), st.median(room), quart(room, .25)))
print("at the floor %d of %d, below the chart %d" % (sum(r < 100 for r in room), len(room), sum(r < 0 for r in room)))
f, s, a0, a1, n, m = numbers(real)
print("follow %+.4f  slope %+.4f  agreement %+.4f  floor out %+.4f  on %d pairs and dates, %d matches: the floor takes out %.1f%%" % (f, s, a0, a1, n, m, 100 * (1 - a1 / a0)))
span = {}
for t in days:
    lo, hi = span.get(t[1], (1e99, -1e99))
    span[t[1]] = min(lo, min(mid[t])), max(hi, max(mid[t]))
more_f = more_d = 0
for _ in range(999):
    by_date = {d: rnd.uniform(0, hi - lo) for d, (lo, hi) in sorted(span.items())}
    sh = {t: [floor(where(t[0], span[t[1]][0] + (m - span[t[1]][0] + by_date[t[1]]) % (span[t[1]][1] - span[t[1]][0]))) for m in mid[t]] for t in days}
    g = numbers(sh)
    more_f += g[0] >= f - 1e-12
    more_d += g[2] - g[3] >= a0 - a1 - 1e-12
print("999 shifted floors: p of follow %.3f, p of the drop %.3f" % ((1 + more_f) / 1000, (1 + more_d) / 1000))
print("rule:", "THE SEA FLOOR" if (1 + more_f) / 1000 <= .05 and a1 <= a0 / 2 and (1 + more_d) / 1000 <= .05 else "NOT THE SEA FLOOR" if a1 >= .75 * a0 else "UNDECIDED")
