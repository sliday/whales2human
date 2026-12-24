"""Second calculation of the second and third scores. Plain Python, no numpy, nothing imported from again.py or score.py.

    python3 -I experiments/unseen-turns/check2.py        a second or two"""
import csv
import math
import random
from collections import defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIT = {"2017": (0.367, 0.458, 1.043, 15.7, 0.05), "2018": (0.275, 0.267, 0.752, 26.8, 1.04), "2019": (0.219, 0.129, 0.671, 20.7, 1.45)}


def table(name):
    with open(HERE / name) as f:
        return list(csv.DictReader(f))


def units(days):
    out, last = {}, {}
    for d in sorted(set(days)):
        t = date(int(d[3:7]), int(d[7:9]), int(d[9:11])).toordinal()
        out[d] = out[last[d[:3]][0]] if d[:3] in last and t - last[d[:3]][1] <= 3 else d
        last[d[:3]] = (d, t)
    return out


def quantiles(values):
    v = sorted(values)
    at = lambda q: v[int(q * (len(v) - 1))] * (1 - q * (len(v) - 1) % 1) + v[min(int(q * (len(v) - 1)) + 1, len(v) - 1)] * (q * (len(v) - 1) % 1)
    return at(0.025), at(0.975)


def covariances(fit, n=40, T=30.0, d=1.0):
    """What a straight line through 30 s of bearings makes of a turn and of a bearing error, by lag in windows."""
    _, turning, slow, over, click = fit
    u = [d * (k + 0.5) for k in range(int(T / d))]
    g = [6 * x * (T - x) / T ** 3 * d for x in u]                            # weight of the speed at each moment
    w = [12 * (x - T / 2) / T ** 3 * d for x in u]                           # weight of the bearing at each moment
    move, err = [], []
    for q in range(n):
        lag = q * T
        move.append(turning * sum(a * b * math.exp(-abs(x - y - lag) / 120) for a, x in zip(g, u) for b, y in zip(g, u)))
        e = math.radians(slow) ** 2 * sum(a * b * math.exp(-abs(x - y - lag) / over) for a, x in zip(w, u) for b, y in zip(w, u))
        err.append(e + (math.radians(click) ** 2 * sum(a * a for a in w) / (1.5 * d) if q == 0 else 0))
    return move, err


def inverse(m):
    n = len(m)
    a = [r[:] + [float(i == j) for j in range(n)] for i, r in enumerate(m)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(a[k][i]))
        a[i], a[p] = a[p], a[i]
        s = a[i][i]
        a[i] = [x / s for x in a[i]]
        for k in range(n):
            if k != i and a[k][i]:
                f = a[k][i]
                a[k] = [x - f * y for x, y in zip(a[k], a[i])]
    return [r[n:] for r in a]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def times(a, b):
    c = list(zip(*b))
    return [[dot(r, k) for k in c] for r in a]


def turns():
    whales, day, pairs = defaultdict(lambda: defaultdict(list)), {}, defaultdict(list)
    for r in table("fine-windows.csv"):
        whales[r["recording"]][r["whale"]].append((int(r["window"]), float(r["speed"]), float(r["bearing"]), float(r["range"])))
        day[r["recording"]] = r["station_day"], r["season"][:4]
    for r in table("fine-pairs.csv"):
        pairs[r["recording"]].append((r["whale_a"], r["whale_b"]))
    cov = {s: covariances(f) for s, f in FIT.items()}
    unit = units(d for d, _ in day.values())
    sums = defaultdict(lambda: [0.0] * 5)
    count = 0
    for rec, ps in pairs.items():
        season = day[rec][1]
        lasting, turning = FIT[season][:2]
        move, err = cov[season]
        ready, place = {}, {}
        for q, rows in whales[rec].items():
            rows.sort()
            ratio, steps = 3.0, 0
            for (k, v, a, r), (k2, v2, a2, r2) in zip(rows, rows[1:]):
                if k2 == k + 1:
                    ratio += (v2 - v) ** 2 / ((r * r + r2 * r2) * err[0] - 2 * r * r2 * err[1] + 2 * move[0] - 2 * math.cos(a2 - a) * move[1])
                    steps += 1
            own = ratio / (3 + steps)
            y = []
            for k, v, a, r in rows:
                top = 3 * math.sqrt((lasting + move[0] + r * r * err[0]) * max(own, 1))
                y.append(max(-top, min(top, v)))
            c = [[math.cos(a - b) * (move[abs(k - m)] + 100 * lasting) + own * r * s * err[abs(k - m)] + (1e-9 if k == m else 0)
                  for m, _, b, s in rows] for k, _, a, r in rows]
            inv = inverse(c)
            z = [dot(r, y) for r in inv]
            h = (3 + dot(z, y)) / (3 + len(y) - 1.5)
            ready[q] = [[x / h for x in r] for r in inv], [x / h for x in z]
            place[q] = sum(r * math.cos(a) for _, _, a, r in rows) / len(rows), sum(r * math.sin(a) for _, _, a, r in rows) / len(rows)
        near = defaultdict(list)
        for a, b in ps:
            d = math.dist(place[a], place[b])
            near[a].append((d, b))
            near[b].append((d, a))
        for i, v in near.items():
            j = min(v)[1]
            wi, wj, (mi, zi), (mj, zj) = whales[rec][i], whales[rec][j], ready[i], ready[j]
            k = [[turning * math.cos(a - b) * math.exp(-abs((p - m) * 30 - 60) / 120) for m, _, b, _ in wj] for p, _, a, _ in wi]
            e = [[r * s * err[abs(p - m)] for m, _, _, s in wj] for p, _, _, r in wi]
            mk, me = times(times(mi, k), mj), times(times(mi, e), mj)
            full = lambda a, b: sum(dot(x, y) for x, y in zip(a, b))
            s = sums[unit[day[rec][0]]]
            for n, x in enumerate((dot(zi, [dot(r, zj) for r in k]), dot(zi, [dot(r, zj) for r in e]), full(mk, k), full(mk, e), full(me, e))):
                s[n] += x
            count += 1
    solve = lambda t: (t[0] * t[4] - t[1] * t[3]) / (t[2] * t[4] - t[3] ** 2)
    report("common turn", sums, solve, f"{count} whales with a nearest neighbour, {len(pairs)} recordings")


def report(name, sums, solve, note):
    rng, keys = random.Random(5), sorted(sums)
    total = lambda ks: [sum(c) for c in zip(*(sums[k] for k in ks))]
    draws = [solve(total(rng.choices(keys, k=len(keys)))) for _ in range(2000)]
    print(f"{name}: %+.3f (%+.3f to %+.3f), {len(keys)} encounters, {note}" % (solve(total(keys)), *quantiles(draws)))


def course():
    speed, seen, ok = {}, defaultdict(set), defaultdict(set)
    for r in table("course-windows.csv"):
        speed[r["recording"], r["whale"], int(r["window"])] = float(r["speed"]), float(r["bearing"]), max(float(r["range"]), 500.0), r["station_day"]
        seen[r["recording"], r["whale"]].add(int(r["window"]))
    for r in table("course-pairs.csv"):
        ok[r["recording"], r["whale_a"]].add(r["whale_b"])
        ok[r["recording"], r["whale_b"]].add(r["whale_a"])
    unit = units(x[3] for x in speed.values())
    sums, n = defaultdict(lambda: [0.0] * 4), 0
    for (rec, i), others in ok.items():
        for t in seen[rec, i]:
            for q in range(2, 9):
                if t + q not in seen[rec, i]:
                    continue
                (me, a, _, day), (later, b, r, _) = speed[rec, i, t], speed[rec, i, t + q]
                for j in others:
                    if t in seen[rec, j]:
                        v, c, s, _ = speed[rec, j, t]
                        w, x, y = 1e6 / (s * r), math.cos(c - b), math.cos(a - b)
                        for k, z in enumerate((w * x * v * later, w * x * x, w * y * me * later, w * y * y)):
                            sums[unit[day]][k] += z
                        n += 1
    report("lasting course 2018-2019, neighbour / itself", sums, lambda t: t[0] / t[1] / (t[2] / t[3]), f"{n} triples")


if __name__ == "__main__":
    turns()
    course()
