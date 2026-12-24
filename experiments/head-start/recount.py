"""Second count of the head-start score, written from plan.md in plain Python. Shares no code with head_start.py.

recount.py clall.txt [--shift SECONDS]
"""
import random
import sys
from bisect import bisect_left, bisect_right
from statistics import median

CLOCKS = """
2002-09-11 90  sw02_254a 40164 sw02_254b 37731 sw02_254c 38055
2003-07-16 90  sw03_197a 0 sw03_197b 4644
2003-07-25 90  sw03_206a 0 sw03_206c 4423
2003-09-10 2.5 sw03_253a 0 sw03_253b 582.55 sw03_253c 2363.91
2010-08-10 90  pm10_222a 44400 pm10_222b 45360
2010-08-16 90  pm10_228a 36960 pm10_228b 43560
2014-04-16 90  sw14_106a 0 sw14_106b 12898
2014-04-24 90  sw14_114a 0 sw14_114b 4286
2014-04-29 2.5 sw14_119a 0 sw14_119b 1870.17
2015-03-02 2.5 sw15_061b 0 sw15_061c 3833.84
2015-03-19 2.5 sw15_078a 0 sw15_078b 1224.22 sw15_078c 2466.84 sw15_078d 3053.39
2015-03-31 2.5 sw15_090a 0 sw15_090b 1449.72
2015-04-01 2.5 sw15_091a 0 sw15_091b 2011.47
2015-04-10 90  sw15_100a 0 sw15_100b 2751
2018-05-20 2.5 sw18_140a 0 sw18_140b 2093.46
2021-08-03 2.5 sw21_215a 0 sw21_215b 13570.05
"""


def load(path, tags):
    lists = {t: {} for t in tags}
    with open(path) as f:
        f.readline()
        for line in f:
            _, s, tag, z = line.split()
            tag = tag.strip('"')
            if tag in lists:
                lists[tag].setdefault(float(s), None if z == "NA" else float(z))
    return {t: sorted(v.items()) for t, v in lists.items()}


def usual(clicks):
    t = [c[0] for c in clicks]
    return [c for k, c in enumerate(clicks)
            if (k == 0 or t[k] - t[k - 1] > .2) and (k == len(t) - 1 or t[k + 1] - t[k] > .2)]


def runs_of(clicks, add):
    """Dictionaries of start, end, seen, hunt on the common clock."""
    groups, now = [], [clicks[0]]
    for before, c in zip(clicks, clicks[1:]):
        if c[0] - before[0] >= 480:
            groups.append(now)
            now = []
        now.append(c)
    groups.append(now)
    out = []
    for k, g in enumerate(groups):
        depth = [z for _, z in g if z is not None]
        seen = k > 0 or g[0][0] >= 480
        long_deep = g[-1][0] - g[0][0] >= 600 and bool(depth) and median(depth) >= 200
        out.append(dict(start=g[0][0] + add, end=g[-1][0] + add, seen=seen, hunt=seen and k < len(groups) - 1 and long_deep))
    return out


def on_both(x, y, e):
    """Times of x in five clicks whose four gaps y repeats."""
    found = set()
    for i in range(len(x) - 4):
        for j in range(bisect_left(y, x[i] - e), min(bisect_right(y, x[i] + e), len(y) - 4)):
            if all(abs((x[i + q + 1] - x[i + q]) - (y[j + q + 1] - y[j + q])) < .002 for q in range(4)):
                found.update(x[i:i + 5])
    return sorted(found)


def near_mark(when, marks):
    k = bisect_left(marks, when)
    return any(abs(m - when) < 60 for m in marks[max(0, k - 1):k + 1])


def build(clicks, line, shift):
    f = line.split()
    date, e, tags = f[0], float(f[1]), [(f[k], float(f[k + 1])) for k in range(2, len(f), 2)]
    whales = []
    for k, (tag, add) in enumerate(tags):
        add += k * shift
        u = usual(clicks[tag])
        whales.append(dict(tag=tag, t=[c[0] + add for c in u], runs=runs_of(u, add)))
    for w in whales:
        marks = sorted({m for v in whales if v is not w for m in on_both(w["t"], v["t"], e)})
        for r in w["runs"]:
            if date == "2002-09-11" and r["start"] < 55200:
                r["seen"] = r["hunt"] = False
            r["bad_start"] = near_mark(r["start"], marks)
            r["hunt"] = r["hunt"] and not r["bad_start"] and not near_mark(r["end"], marks)
            r["length"] = r["end"] - r["start"]
        for r, after in zip(w["runs"], w["runs"][1:]):
            r["room"] = after["start"] - 300 - r["start"]
        w["hunts"] = [r for r in w["runs"] if r["hunt"]]
        w["starts"] = [r["start"] for r in w["runs"]]
    return date, whales


def head_start(companion, s):
    k = bisect_right(companion["starts"], s) - 1
    if k < 0:
        return None
    run, latest = companion["runs"][k], companion["t"][bisect_right(companion["t"], s) - 1]
    lead = s - run["start"]
    good = run["seen"] and not run["bad_start"] and latest >= run["start"] and s - latest <= 60 and lead <= 3600
    return lead if good else None


def rows_of(whales, moves=None):
    """For each whale: [(index of its hunt, head start)]"""
    moves, out = moves or [0] * len(whales), []
    for i, w in enumerate(whales):
        mine = []
        for h, hunt in enumerate(w["hunts"]):
            leads = [head_start(c, hunt["start"] + moves[i] - moves[j]) for j, c in enumerate(whales) if j != i]
            leads = [x for x in leads if x is not None]
            if leads:
                mine.append((h, min(leads)))
        out.append(mine)
    return out


def slope(dates, rows, lengths, weight):
    top = bottom = 0
    for (date, whales), per in zip(dates, rows):
        for w, mine in zip(whales, per):
            if len(mine) > 1:
                m = sum(x for _, x in mine) / len(mine)
                top += weight[w["tag"]] * sum((x - m) * lengths[w["tag"]][h] for h, x in mine)
                bottom += weight[w["tag"]] * sum((x - m) ** 2 for _, x in mine)
    return top / bottom


def deal(hunts, rng):
    order = [r["length"] for r in hunts]
    free = [k for k, r in enumerate(hunts) if r["length"] <= r["room"]]
    if len(free) > 1:
        for _ in range(30 * len(free)):
            a, b = rng.choice(free), rng.choice(free)
            if order[a] <= hunts[b]["room"] and order[b] <= hunts[a]["room"]:
                order[a], order[b] = order[b], order[a]
    return order


def moves_for(n, rng):
    while True:
        m = [0] + [rng.choice((-1, 1)) * rng.uniform(600, 7200) for _ in range(n - 1)]
        if all(600 <= abs(a - b) <= 7200 for k, a in enumerate(m) for b in m[:k]):
            return m


def main():
    shift = float(sys.argv[sys.argv.index("--shift") + 1]) if "--shift" in sys.argv else 0
    lines = CLOCKS.split("\n")[1:-1]
    clicks = load(sys.argv[1], {x for l in lines for x in l.split()[2::2]})
    dates = [build(clicks, l, shift) for l in lines]
    whales = [w for _, ws in dates for w in ws]
    real = {w["tag"]: [r["length"] for r in w["hunts"]] for w in whales}
    square, free = {}, {}
    for tag, x in real.items():
        square[tag] = sum((v - sum(x) / len(x)) ** 2 for v in x) if x else 0
        free[tag] = max(len(x) - 1, 0)
    V = sum(square.values()) / sum(free.values())
    weight = {t: (free[t] + 4) * V / (square[t] + 4 * V) for t in real}
    rows = [rows_of(ws) for _, ws in dates]
    many = [m for per in rows for m in per if len(m) > 1]
    print(f"hunts {sum(map(len, real.values()))}, rows {sum(len(m) for per in rows for m in per)}, "
          f"with weight {sum(map(len, many))} from {len(many)} whales")
    print("rows by date: " + ", ".join(f"{d} {sum(map(len, per))}" for (d, _), per in zip(dates, rows)))
    b, rng = slope(dates, rows, real, weight), random.Random(7)
    print(f"slope {b:+.6f}")
    low = sum(slope(dates, rows, {w["tag"]: deal(w["hunts"], rng) for w in whales}, weight) <= b for _ in range(1999))
    print(f"dealt hunts p {(1 + low) / 2000:.4f}")
    low = n = 0
    while n < 499:
        r = [rows_of(ws, moves_for(len(ws), rng)) for _, ws in dates]
        if sum(len(m) for per in r for m in per) >= 20:
            n, low = n + 1, low + (slope(dates, r, real, weight) <= b)
    print(f"moved clocks p {(1 + low) / 500:.3f}")


if __name__ == "__main__":
    main()
