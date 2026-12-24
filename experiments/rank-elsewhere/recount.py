"""Second program for the score, written from the text of plan.md. Standard library only.   python3 -I recount.py CALIFORNIA-gps.csv MEXICO-gps.csv"""
import bisect
import collections
import csv
import datetime as dt
import math
import statistics
import sys

days = collections.defaultdict(lambda: collections.defaultdict(list))
total = 0
for path in sys.argv[1:3]:
    raw = collections.defaultdict(dict)
    for r in csv.DictReader(open(path)):
        if r["visible"] == "true" and r["manually-marked-outlier"] != "true" and r["location-lat"]:
            when = dt.datetime.strptime(r["timestamp"][:19], "%Y-%m-%d %H:%M:%S")
            raw[r["individual-local-identifier"]][(when - dt.datetime(1970, 1, 1)).total_seconds()] = float(r["location-long"]), float(r["location-lat"])
    squeeze = math.cos(math.radians(statistics.median(p[1] for w in raw.values() for p in w.values())))
    track = {}
    for w, f in raw.items():
        a = [(t, x * 111.32 * squeeze, y * 111.13) for t, (x, y) in sorted(f.items())]
        while True:
            v = [1000 * math.dist(p[1:], q[1:]) / (q[0] - p[0]) for p, q in zip(a, a[1:])]
            low = [min(p, q) for p, q in zip(v, v[1:])]
            if not low or max(low) <= 4:
                break
            del a[low.index(max(low)) + 1]
        track[w] = a, [p[0] for p in a]

    def where(w, t):
        a, times = track[w]
        i = bisect.bisect_left(times, t)
        if i < len(a) and times[i] == t:
            return a[i][1:]
        if i == 0 or i == len(a) or times[i] - times[i - 1] > 7200:
            return None
        f = (t - times[i - 1]) / (times[i] - times[i - 1])
        return tuple(p + f * (q - p) for p, q in zip(a[i - 1][1:], a[i][1:]))

    def close(w, t):
        times = track[w][1]
        i = bisect.bisect_left(times, t)
        return min(abs(times[j] - t) for j in (i - 1, i) if 0 <= j < len(times)) <= 1200

    found = []
    for a in track:
        for b in track:
            if a >= b:
                continue
            last = None
            for t in sorted(set(track[a][1]) | set(track[b][1])):
                if last is not None and t - last < 1800 or not (close(a, t) and close(b, t)):
                    continue
                p = [where(w, t + s) for w in (a, b) for s in (0, -3600, 3600)]
                if None in p:
                    continue
                line = p[0][0] - p[3][0], p[0][1] - p[3][1]
                u = [(p[2][i] - p[1][i] + p[5][i] - p[4][i]) / 2 for i in (0, 1)]
                if .5 <= math.hypot(*line) <= 5 and math.hypot(*u) / 7.2 >= .4:
                    found.append((a, b, t, math.cos(2 * (math.atan2(line[1], line[0]) - math.atan2(u[1], u[0])))))
                    last = t
    total += len(found)
    year = lambda t: (dt.datetime(1970, 1, 1) + dt.timedelta(seconds=t)).year
    herd = {}
    for a, b, t, z in found:                                                # merge sets of whales until nothing changes
        one = herd.get((year(t), a), {a}) | herd.get((year(t), b), {b})
        for w in one:
            herd[year(t), w] = one
    for a, b, t, z in found:
        days[path, year(t), min(herd[year(t), a])][int(t // 86400)].append(z)
s = n = 0
print(total, "moments")
for g, d in days.items():
    m = [statistics.fmean(v) for v in d.values() if len(v) >= 3]
    if m:
        s, n = s + math.sqrt(len(m)) * statistics.fmean(m), n + math.sqrt(len(m))
        print(g[1:], len(m), "days", sum(len(v) for v in d.values() if len(v) >= 3), "moments", f"{statistics.fmean(m):+.4f}")
print(f"score {s / n:+.4f}")
