#!/usr/bin/env python3
"""A second program in plain Python, no code of taken.py: its own fit, usual pace, pairs and made-up whales.
The scores with the four taken out, how often a fall as large comes by chance, and how often unrelated whales reach the score left. Run: python3 -I recount.py"""
import csv, math, pathlib, random
from concurrent.futures import ProcessPoolExecutor
A = pathlib.Path(__file__).resolve().parents[1] / "adeon"


def solve(m, r):
    m = [row[:] + [v] for row, v in zip(m, r)]
    for i in range(len(m)):
        k = max(range(i, len(m)), key=lambda j: abs(m[j][i]))
        m[i], m[k] = m[k], m[i]
        m[i] = [v / m[i][i] for v in m[i]]
        for j in range(len(m)):
            if j != i and m[j][i]:
                f = m[j][i]
                m[j] = [v - f * w for v, w in zip(m[j], m[i])]
    return [row[-1] for row in m]


class Table:
    def __init__(self, name):
        rows = list(csv.DictReader(open(A / name, newline="")))
        f = lambda r, k: float(r[k])
        self.y = [math.log(f(r, "pace")) for r in rows]
        self.place = [(r["recording"].split(".")[0], r["station_day"][:3], r["station_day"]) for r in rows]
        w = [2 * math.pi * f(r, "hour") / 24 for r in rows]
        cols = [[f(r, "noise") for r in rows], [f(r, "snr") for r in rows], [f(r, "steady") * f(r, "pace") / (f(r, "end") - f(r, "start") + 60) for r in rows], [math.sin(v) for v in w], [math.cos(v) for v in w]]
        self.X = [[1.] * len(rows)] + [[v - sum(c) / len(c) for v in c] for c in cols]
        self.G = [[sum(a * b for a, b in zip(u, v)) for v in self.X] for u in self.X]
        rec = {}
        for i, r in enumerate(rows):
            rec.setdefault(r["recording"], []).append(i)
        self.pairs = []
        for g in rec.values():
            for n, i in enumerate(g):
                for j in g[n + 1:]:
                    a, b = rows[i], rows[j]
                    turn = abs(f(a, "bearing") - f(b, "bearing")) % 360
                    if min(f(a, "end"), f(b, "end")) - max(f(a, "start"), f(b, "start")) >= 120 and min(turn, 360 - turn) >= 12:
                        self.pairs.append((i, j))
        self.near = sorted({i for p in self.pairs for i in p})

    def left(self, y):
        b = solve(self.G, [sum(a * v for a, v in zip(u, y)) for u in self.X])
        return [v - sum(c * u[i] for c, u in zip(b, self.X)) for i, v in enumerate(y)]

    def usual(self, y):
        day, season = {}, {}
        for i in self.near:
            day.setdefault(self.place[i], []).append(y[i])
        for k, v in day.items():
            season.setdefault(k[:2], []).append(sum(v) / len(v))
        return {k: sum(v) / len(v) for k, v in season.items()}

    def score(self, y):
        m, by = self.usual(y), {}
        z = {i: max(-.5, min(.5, y[i] - m[self.place[i][:2]])) for i in self.near}
        for i, j in self.pairs:
            by.setdefault(self.place[i][2], []).append((z[i] * z[j], (z[i] ** 2 + z[j] ** 2) / 2))
        return sum(sum(a for a, _ in v) / len(v) for v in by.values()) / sum(sum(b for _, b in v) / len(v) for v in by.values())


def world(t, s, e, rng, mean, spread):
    k = {d: math.exp(e * rng.gauss(0, 1)) for d in sorted(set(t.place))}
    q = math.sqrt(sum(v * v for v in k.values()) / len(k))
    part = {d: rng.gauss(0, 1) for d in k}
    return [mean.get(d[:2], 0.) + spread * k[d] / q * (math.sqrt(s) * part[d] + math.sqrt(1 - s) * rng.gauss(0, 1)) for d in t.place]


def job(a):
    name, s, e, seed, n = a
    t, rng = Table(name), random.Random(f"{name}{s}{e}{seed}")
    raw, out, mean = t.score(t.y), t.score(t.left(t.y)), t.usual(t.y)
    v = [t.y[i] for i in t.near]
    c = sum(v) / len(v)
    spread, fall, near, reach = math.sqrt(sum((x - c) ** 2 for x in v) / len(v)), 0, 0, 0
    for _ in range(n):
        y = world(t, s, e, rng, mean, spread)
        b = t.score(t.left(y))
        reach += b >= out
        if s:
            r = t.score(y)
            near += abs(r - raw) < .1
            fall += abs(r - raw) < .1 and r - b >= raw - out
    return raw, out, fall, near, reach, n


if __name__ == "__main__":
    P = ("pace-test-other.csv", "pace-test-third.csv")
    todo = [(P[0], .7, 0.), (P[0], .7, .8), (P[1], .65, 0.), (P[1], .65, .8), (P[1], 0., 0.), (P[1], 0., .5), (P[1], 0., .8)]
    with ProcessPoolExecutor(14) as ex:
        res = list(ex.map(job, [(*t, k, 250 if t[1] else 700) for t in todo for k in range(14)]))
    for i, (n, s, e) in enumerate(todo):
        r = res[14 * i:14 * i + 14]
        head = f"{n:20s}score {r[0][0]:+.3f}, four taken out {r[0][1]:+.3f}. s {s:.2f}, unevenness {e:.1f}: "
        near = sum(x[3] for x in r)
        print(head + (f"a fall as large in {sum(x[2] for x in r)} of {near} worlds" if s else f"unrelated whales reach the score left in {100 * sum(x[4] for x in r) / sum(x[5] for x in r):.1f}%"))
