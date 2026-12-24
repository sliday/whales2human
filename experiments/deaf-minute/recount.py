"""Separate recount of the deciding numbers. Shares no code with deaf_minute.py. 5,000 even steps of turn, no random draws.

recount.py S06 retag.csv
"""
import collections
import csv
import pathlib
import sys

from scipy.io import loadmat

CARE = {}
with open(sys.argv[2], encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        if row["Focal"] in ("0", "0.0"):
            CARE.setdefault(row["Tag"], []).append(float(row["TsTo"]))


def weight(d):
    return .10 if d < .5 else .50 if d < 1 else .85 if d < 2 else .96


def spread(parts):
    """distribution of a sum of independent yes/no draws"""
    dist = [1.0]
    for q in parts:
        dist = [(dist[i] if i < len(dist) else 0) * (1 - q) + (dist[i - 1] * q if i else 0) for i in range(len(dist) + 1)]
    return dist


rows = []
for path in sorted(pathlib.Path(sys.argv[1]).glob("*.mat")):
    tag = "sw" + path.name[5:9]
    if tag not in CARE or tag == "sw133b":
        continue
    mat = loadmat(path)
    rate, p = float(mat["fs"].squeeze()), mat["p"].squeeze()
    depth = [float(p[int(round(i * rate))]) for i in range(int((len(p) - 1) / rate))]
    if tag == "sw078c":
        depth = depth[:16346]
    dives, begin, best = [], None, 0
    for i, d in enumerate(depth + [0.0]):
        if d >= 10:
            begin, best = (i, d) if begin is None else (begin, max(best, d))
        elif begin is not None:
            if best >= 200:
                dives.append((begin, i))
            begin, best = None, 0
    for (_, up), (down, _) in zip(dives, dives[1:]):
        near = [i for i in range(up, down) if depth[i] < 2]
        if not near or near[-1] + 1 - near[0] <= 60:
            continue
        a, b = near[0], near[-1] + 1
        calls = [t - a for t in CARE[tag] if a <= t < b]
        if not calls:
            continue
        total, clock = 0.0, []                          # listing time at the start of each second
        for i in range(a, b):
            clock.append(total)
            total += weight(depth[i])
        where = [clock[int(t)] + (t - int(t)) * weight(depth[a + int(t)]) for t in calls]
        back = {s: total - (clock[b - a - s] if b - a > s else 0) for s in (60, 300)}
        hit = collections.Counter()
        steps = 5000
        for k in range(steps):
            left = [total - (w + total * k / steps) % total for w in where]
            hit["minute"] += any(x <= back[60] for x in left)
            hit["before"] += any(back[60] < x <= back[300] for x in left)
        gone = [b - a - t for t in calls]
        rows.append((tag, any(g <= 60 for g in gone), any(60 < g <= 300 for g in gone), hit["minute"] / steps, hit["before"] / steps))
print(len(rows), "rests on", len({r[0][:-1] for r in rows}), "dates")
for name, real, part in (("last minute", 1, 3), ("one to five minutes before", 2, 4)):
    k, q = sum(r[real] for r in rows), [r[part] for r in rows]
    print(f"{name}: {k}, by chance {sum(q):.2f}, exact p {sum(spread(q)[:k + 1]):.4f}")
