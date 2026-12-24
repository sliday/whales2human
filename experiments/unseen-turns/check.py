"""A second calculation of the main numbers, plain Python, no code shared with score.py.

    python3 -I experiments/unseen-turns/check.py

1  the published test of copied turns on the 2019-2020 table
2  what that test should average if all whales made the same turns at the same time: worked out exactly, not simulated
3  how much of a whale's lasting course a neighbour tells, by season, together, and at least 15 degrees apart"""
import csv
import datetime
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = [("season", 60, [120, 180, 240]), ("heading", 30, [60, 90, 120, 150, 180, 210, 240])]


def read(name):
    recs = {}
    with open(os.path.join(HERE, "..", "adeon", name + "-windows.csv")) as f:
        for row in csv.DictReader(f):
            rec = recs.setdefault(row["recording"], {"day": row["station_day"], "x": {}, "pairs": []})
            rec["x"].setdefault(row["whale"], {})[int(row["window"])] = tuple(float(row[k]) for k in ("speed", "error", "bearing", "range"))
    with open(os.path.join(HERE, "..", "adeon", name + "-pairs.csv")) as f:
        for row in csv.DictReader(f):
            rec = recs.get(row["recording"])
            if rec and row["whale_a"] in rec["x"] and row["whale_b"] in rec["x"]:
                rec["pairs"].append((row["whale_a"], row["whale_b"], float(row["degrees_apart"])))
    return recs


def published(recs):
    """Sum over unordered pairs and lags of +-30 to +-120 s, with the exact average for turning shared by all, per unit of variance."""
    top = bottom = expected = 0.0
    rows = 0
    days = {}
    hold = lambda k: math.exp(-30.0 * abs(k) / 120.0)
    for rec in recs.values():
        mean = {w: sum(v[0] for v in x.values()) / len(x) for w, x in rec["x"].items()}
        for a, b, _ in rec["pairs"]:
            xa, xb = rec["x"][a], rec["x"][b]
            cos = lambda p, q: math.cos(xa[p][2] - xb[q][2])
            over_b = {p: sum(hold(p - q) * cos(p, q) for q in xb) / len(xb) for p in xa}
            over_a = {q: sum(hold(p - q) * cos(p, q) for p in xa) / len(xa) for q in xb}
            all_ = sum(over_b.values()) / len(xa)
            for p, va in xa.items():
                for q, vb in xb.items():
                    if 1 <= abs(p - q) <= 4:
                        w = 1 / ((va[1] ** 2 + 0.49) * (vb[1] ** 2 + 0.49))
                        c = cos(p, q)
                        num = w * c * (va[0] - mean[a]) * (vb[0] - mean[b])
                        top, bottom, rows = top + num, bottom + w * c * c, rows + 1
                        expected += w * c * (hold(p - q) * c - over_b[p] - over_a[q] + all_)
                        d = days.setdefault(rec["day"], [0.0, 0.0])
                        d[0] += num
                        d[1] += w * c * c
    return top / bottom, rows, expected / bottom, days


def spread(units, make, reps=2000, seed=5):
    rnd, keys, out = random.Random(seed), sorted(units), []
    for _ in range(reps):
        s = [0.0] * len(units[keys[0]])
        for _ in keys:
            for n, v in enumerate(units[rnd.choice(keys)]):
                s[n] += v
        out.append(make(s))
    out.sort()
    return out[int(0.025 * reps)], out[int(0.975 * reps) - 1]


def encounter(days):
    """Days at one site no more than three days after the one before share a name."""
    names, before = {}, {}
    for d in sorted(days):
        site, when = d[:3], datetime.datetime.strptime(d[3:], "%Y%m%d")
        old = before.get(site)
        names[d] = old[1] if old and (when - old[0]).days <= 3 else d
        before[site] = (when, names[d])
    return names


def shared(tables, least=0.0):
    units, rows = {}, 0
    names = encounter({r["day"] for recs, _, _ in tables for r in recs.values()})
    for recs, step, lags in tables:
        for rec in recs.values():
            unit = units.setdefault(names[rec["day"]], [0.0] * 4)
            for a, b, deg in rec["pairs"]:
                if deg < least:
                    continue
                for near, me in ((a, b), (b, a)):
                    xn, xm = rec["x"][near], rec["x"][me]
                    for t in xn:
                        if t not in xm:
                            continue
                        for lag in lags:
                            u = t + lag // step
                            if u in xm:
                                w = 1 / (max(xn[t][3], 500.0) * max(xm[u][3], 500.0)) * 1e6
                                c, o = math.cos(xn[t][2] - xm[u][2]), math.cos(xm[t][2] - xm[u][2])
                                unit[0] += w * c * xn[t][0] * xm[u][0]
                                unit[1] += w * c * c
                                unit[2] += w * o * xm[t][0] * xm[u][0]
                                unit[3] += w * o * o
                                rows += 1
    units = {k: v for k, v in units.items() if v[1]}
    make = lambda s: (s[0] / s[1]) / (s[2] / s[3])
    s = [sum(v[n] for v in units.values()) for n in range(4)]
    return s[0] / s[1], s[2] / s[3], make(s), *spread(units, make), rows, len(units)


def main():
    tables = [(read(n), step, lags) for n, step, lags in TABLES]
    value, rows, unit, days = published(tables[1][0])
    low, high = spread(days, lambda s: s[0] / s[1])
    print(f"1 published test: {value:+.4f} ({low:+.4f} to {high:+.4f}), {rows} rows")
    print(f"2 all whales turning as one: {unit:.4f} of the variance of the turning, so {0.0702 * unit:+.4f} as fitted and {0.2297 * unit:+.4f} at the upper limit")
    print("3 neighbour, itself, ratio")
    for name, part, least in (("both seasons", tables, 0), ("2017-2018", tables[:1], 0), ("2019-2020", tables[1:], 0), ("15 degrees apart", tables, 15)):
        n, i, r, lo, hi, rows, units = shared(part, least)
        print(f"  {name:18s} {n:+.3f}  {i:+.3f}  {r:.2f} ({lo:.2f} to {hi:.2f})  {rows} rows, {units} encounters")


if __name__ == "__main__":
    main()
