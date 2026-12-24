"""Rule 1 again, from the text of the plan with plain loops. python3 recount.py"""
import csv
import gzip
import math
import random
from collections import defaultdict
from datetime import datetime, timezone

D = "../gulf-pace/"
whales, pairs = {}, []
for s in ("canyon2018", "rest2018", "canyon2019", "slope2019"):
    w = {int(r["whale"]): dict(site=s, first=float(r["first"]), v={}) for r in csv.DictReader(open(f"{D}whales-{s}.csv"))}
    for r in csv.DictReader(gzip.open(f"{D}minutes-{s}.csv.gz", "rt")):
        if float(r["interval"]) > 0.2:
            w[int(r["whale"])]["v"][round(float(r["time"]) / 30)] = math.log(float(r["interval"]))
    w = {k: q for k, q in w.items() if len(q["v"]) >= 8}
    mid = []
    for q in w.values():
        v = sorted(q["v"].values())
        mid.append((v[(len(v) - 1) // 2] + v[len(v) // 2]) / 2)
    usual = sum(mid) / len(mid)
    for q in w.values():
        q["v"] = {b: max(-0.7, min(0.7, x - usual)) for b, x in q["v"].items()}
        last = max(q["v"])
        q["z"] = {}
        for b in range(min(q["v"]), last + 1):
            v = [q["v"][c] for c in (b, b + 1) if c in q["v"]]
            if v:
                q["z"][b] = sum(v) / len(v)
        q["day"] = datetime.fromtimestamp(q["first"], timezone.utc).strftime("%Y%m%d")
    for r in csv.DictReader(open(f"{D}pairs-{s}.csv")):
        a, b = w.get(int(r["whale"])), w.get(int(r["other"]))
        if a and b and float(r["seconds"]) >= 300 and float(r["apart"]) >= 0.04 and float(r["repeats"]) <= 0.2 and not float(r["twin"]) > 0.25:
            new, old = (a, b) if a["first"] > b["first"] else (b, a)
            if new["first"] - old["first"] >= 120:
                pairs.append((new, old))


def sums(new, old, shift=0):
    n = m = k = 0
    start = min(new["z"])
    for b, x0 in new["z"].items():
        for g in range(2, 7):
            x1, y0, y1 = new["z"].get(b + g), old["z"].get(b - shift), old["z"].get(b + g - shift)
            if b + g < start + 40 and None not in (x1, y0, y1):
                n += x1 * y0 - y1 * x0
                m += (x0 * x0 + x1 * x1 + y0 * y0 + y1 * y1) / 4
                k += 1
    return (n / k, m / k) if k >= 2 and m > 0 else None


def index(rows, days):
    """each newcomer alike, each pair alike, each day alike"""
    of = defaultdict(list)
    for r in rows:
        of[id(r[0])].append(r)
    d = defaultdict(lambda: [0.0] * 4)
    for v in of.values():
        for r in v:
            q = d[r[0]["day"]]
            q[0] += r[1] / len(v)
            q[1] += r[2] / len(v)
            q[2] += r[1]
            q[3] += r[2]
    t = [sum(d[k][c] for k in days) for c in range(4)]
    return t[0] / t[1], t[2] / t[3], sum(d[k][2] / d[k][3] for k in days) / len(days)


random.seed(4)
real = [(a, *v) for a, b in pairs for v in [sums(a, b)] if v]
chance = []
for _ in range(40):
    q = random.sample(pairs, len(pairs))
    rows = [(a, *v) for (a, _), (c, d) in zip(pairs, q) if a["day"] != c["day"] and a["site"] == c["site"] for v in [sums(a, d, min(a["z"]) - min(c["z"]))] if v]
    chance.append(index(rows, sorted({r[0]["day"] for r in rows})))
less = [sum(c[i] for c in chance) / len(chance) for i in range(3)]
days = sorted({r[0]["day"] for r in real})
v = index(real, days)
b = [index(real, random.choices(days, k=len(days))) for _ in range(1000)]
print(f"{len(real)} pairs, {len({id(r[0]) for r in real})} newcomers, {len(days)} days")
for i, name in enumerate(("every newcomer alike", "every pair alike", "every day alike")):
    s = sorted(x[i] for x in b)
    print(f"  {name:22s} {v[i] - less[i]:+.3f} ({s[24] - less[i]:+.3f} to {s[974] - less[i]:+.3f})")
