"""Second program for the planned score, written from the rules in plan.md. No code shared with passing.py.

  python3 -I recount.py swss.csv GPS.csv ARGOS.csv
"""
import csv, sys
from collections import defaultdict
from datetime import datetime, timedelta
from itertools import combinations
from math import cos, floor, radians, sqrt

tracks = defaultdict(list)
for n, path in enumerate(sys.argv[1:4]):
    for r in csv.DictReader(open(path)):
        if n == 0:
            who, when, lat, lon = r["whale"], r["time"], r["lat"], r["lon"]
        else:
            if r["visible"] != "true" or r["manually-marked-outlier"] == "true" or r["location-lat"] == "":
                continue
            if n == 2 and r["argos:lc"] not in {"3", "2", "1", "0"}:
                continue
            who, when, lat, lon = r["individual-local-identifier"] + r["timestamp"][:4], r["timestamp"], r["location-lat"], r["location-long"]
        t = (datetime.fromisoformat(when[:19]) - datetime(1970, 1, 1)).total_seconds() / 86400
        tracks[who].append((t, float(lat), float(lon)))
season = defaultdict(list)
for who in tracks:
    tracks[who] = sorted(set(tracks[who]))
    season[(datetime(1970, 1, 1) + timedelta(days=tracks[who][0][0])).year].append(who)


def vec(p, q):
    return radians(q[2] - p[2]) * 6371 * cos(radians((p[1] + q[1]) / 2)), radians(q[1] - p[1]) * 6371


def size(v):
    return sqrt(v[0] ** 2 + v[1] ** 2)


def partner(track, t):
    c = [(abs(q[0] - t), i) for i, q in enumerate(track) if abs(q[0] - t) <= 2.5 / 24]
    return min(c)[1] if c else None


found = []
for y, whales in season.items():
    for a, b in combinations(sorted(whales), 2):
        A, B = tracks[a], tracks[b]
        match = [partner(B, p[0]) for p in A]
        daily = {}
        for p, m in zip(A, match):
            if m is not None:
                gap = abs(B[m][0] - p[0])
                if floor(p[0]) not in daily or gap < daily[floor(p[0])][0]:
                    daily[floor(p[0])] = (gap, p[0], size(vec(p, B[m])))
        free = float("-inf")
        for i, p in enumerate(A):
            if match[i] is None or p[0] < free:
                continue
            r = B[match[i]]
            for j in range(i + 1, len(A)):
                if match[j] is None:
                    continue
                q, s = A[j], B[match[j]]
                if .4 <= q[0] - p[0] <= 1.6 and .4 <= s[0] - r[0] <= 1.6:
                    free = q[0]
                    d = size(vec(p, r))
                    u, v = [tuple(c / (f[0] - e[0]) for c in vec(e, f)) for e, f in ((p, q), (r, s))]
                    if d <= 20 and size(u) <= 150 and size(v) <= 150:
                        old = [x[2] for x in daily.values() if p[0] - 30 <= x[1] < p[0] - 1]
                        kind = "none"
                        if old:
                            close = sum(x <= 20 for x in old) / len(old)
                            kind = "C" if close >= .5 else "S" if close <= .25 and max(old) > 40 else "none"
                        u, v = [w if size(w) <= 80 else tuple(80 * c / size(w) for c in w) for w in (u, v)]
                        found.append([y, a, b, p[0], d, kind, u, v])
                    break
comp = [x for x in found if x[5] == "C"]


def circle(who, y, t):
    """All whales joined to one by companion steps begun in the last five days."""
    ring = {who}
    while True:
        more = {w for x in comp if x[0] == y and 0 <= t - x[3] <= 5 and ring & {x[1], x[2]} for w in x[1:3]} | ring
        if more == ring:
            return ring
        ring = more


S = [x for x in found if x[5] == "S" and x[2] not in circle(x[1], x[0], x[3])]
friends = {(x[0], x[1], x[2]) for x in comp} | {(x[0], x[2], x[1]) for x in comp}


def label(rows, wide):
    name = [None] * len(rows)
    for k in range(len(rows)):
        if name[k] is None:
            name[k], todo = k, [k]
            while todo:
                x = rows[todo.pop()]
                for n, z in enumerate(rows):
                    if name[n] is None and z[0] == x[0] and abs(z[3] - x[3]) <= 3 and (
                            {x[1], x[2]} & {z[1], z[2]} or wide and any((x[0], g, h) in friends for g in x[1:3] for h in z[1:3])):
                        name[n] = k
                        todo.append(n)
    return [(m, floor(x[3])) for m, x in zip(name, rows)]


def band(x):
    return 0 if x[4] < 5 else 1 if x[4] < 10 else 2


def r(rows, w):
    a = sum(k * (x[6][0] * x[7][0] + x[6][1] * x[7][1]) for k, x in zip(w, rows))
    return a / sqrt(sum(k * size(x[6]) ** 2 for k, x in zip(w, rows)) * sum(k * size(x[7]) ** 2 for k, x in zip(w, rows)))


us, uc = label(S, True), label(comp, False)
ws = [1 / us.count(u) for u in us]
key = [(u, band(x)) for u, x in zip(uc, comp)]
wc = [1 / key.count(k) for k in key]
target = [sum(w for w, x in zip(ws, S) if band(x) == b) for b in range(3)]
total = [sum(w for w, x in zip(wc, comp) if band(x) == b) for b in range(3)]
wc = [w * target[band(x)] / total[band(x)] for w, x in zip(wc, comp)]
print("strangers %d steps, %d days of %d meetings, agreement %+.4f" % (len(S), len(set(us)), len({u[0] for u in us}), r(S, ws)))
print("companions %d steps, %d days of %d meetings, agreement %+.4f" % (len(comp), len(set(uc)), len({u[0] for u in uc}), r(comp, wc)))
