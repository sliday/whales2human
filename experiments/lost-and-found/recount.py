"""Second count of losses, watched days and meetings, written from plan.md. Shares no code with lost.py.

  python3 -I recount.py swss.csv GPS.csv ARGOS.csv
"""
import csv, sys
from collections import defaultdict
from datetime import datetime
from itertools import combinations
from math import asin, cos, radians, sin, sqrt

fixes = defaultdict(set)
for r in csv.DictReader(open(sys.argv[1])):
    fixes[r["whale"]].add((datetime.fromisoformat(r["time"]), float(r["lat"]), float(r["lon"])))
for path in sys.argv[2:4]:
    for r in csv.DictReader(open(path)):
        good = r["visible"] == "true" and r["manually-marked-outlier"] != "true" and r["location-lat"]
        if good and r.get("argos:lc", "3") in {"3", "2", "1", "0"}:
            when = datetime.fromisoformat(r["timestamp"])
            fixes[r["individual-local-identifier"], when.year].add((when, float(r["location-lat"]), float(r["location-long"])))


def great_circle(p, q):
    a, b, c, d = map(radians, (p[1], p[2], q[1], q[2]))
    return 2 * 6371 * asin(sqrt(sin((c - a) / 2) ** 2 + cos(a) * cos(c) * sin((d - b) / 2) ** 2))


def hours(x, y):
    return abs((x - y).total_seconds()) / 3600


def count(series, need, span):
    lost = watched = met = 0
    i, together, run = 0, False, []
    since = None                                   # time of the loss, while lost
    for n, (t, km) in enumerate(series):
        if n and (t - series[n - 1][0]).total_seconds() > 30 * 86400:
            together, run, since = False, [], None
        if since and (t - since).total_seconds() > 60 * 86400:
            since = None
        if since:
            watched += 1
            met += km <= 16
        if km <= 16:
            together, run, since = True, [], None
        elif together:
            run = run + [t] if km > 40 else []
            if len(run) >= need and (t - run[0]).total_seconds() >= span * 86400:
                lost, together, run, since = lost + 1, False, [], t
    return lost, met, watched


season = defaultdict(list)
for w, f in fixes.items():
    season[min(f)[0].year].append(w)
sums = {(2, 0): [0, 0, 0], (4, 14): [0, 0, 0]}
for ws in season.values():
    for a, b in combinations(sorted(ws, key=str), 2):
        daily = defaultdict(list)
        for p in fixes[a]:
            for q in fixes[b]:
                if abs((p[0] - q[0]).days) < 2 and hours(p[0], q[0]) <= 2.5:
                    daily[p[0].date()].append((hours(p[0], q[0]), p[0], great_circle(p, q)))
        series = [min(daily[d])[1:] for d in sorted(daily)]
        for rule in sums:
            for i, v in enumerate(count(series, *rule)):
                sums[rule][i] += v
for rule, v in sums.items():
    print("far days %d over %2d days: losses %d, meetings %d, watched %d" % (*rule, *v))
