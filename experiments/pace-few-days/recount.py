#!/usr/bin/env python3
"""A second program, plain Python, no code of days.py: at the two ends of the range allowed for tests 2 and 3, how often do made-up whales
score at least, or at most, what the real ones do? 2.5% is right. Run: python3 -I recount.py"""
import csv, math, pathlib, random, statistics
from concurrent.futures import ProcessPoolExecutor
A = pathlib.Path(__file__).resolve().parents[1] / "adeon"
ENDS = [("pace-test-other", "bell", .40, .88), ("pace-test-other", "very uneven", .13, .94), ("pace-test-third", "bell", .43, .81), ("pace-test-third", "very uneven", .25, .89)]
WORLDS = 6000


def load(name):
    rec = {}
    for r in csv.DictReader(open(A / (name + ".csv"), newline="")):
        rec.setdefault(r["recording"], []).append(r)
    pairs, whales = [], {}
    for g in rec.values():
        for i in range(len(g)):
            for j in range(i + 1, len(g)):
                a, b = g[i], g[j]
                both = min(float(a["end"]), float(b["end"])) - max(float(a["start"]), float(b["start"]))
                d = math.radians(float(a["bearing"]) - float(b["bearing"]))
                if both >= 120 and abs(math.degrees(math.atan2(math.sin(d), math.cos(d)))) >= 12:
                    for r in (a, b):
                        whales[id(r)] = r
                    pairs.append((id(a), id(b)))
    place = {k: (r["recording"].split(".")[0] + r["station_day"][:3], r["station_day"]) for k, r in whales.items()}
    return pairs, place, {k: math.log(float(r["pace"])) for k, r in whales.items()}


def score(pairs, place, y):
    days = {}
    for k, v in y.items():
        days.setdefault(place[k], []).append(v)
    seasons = {}
    for (s, _), v in days.items():
        seasons.setdefault(s, []).append(sum(v) / len(v))
    usual = {s: sum(v) / len(v) for s, v in seasons.items()}
    z = {k: max(-.5, min(.5, v - usual[place[k][0]])) for k, v in y.items()}
    by = {}
    for a, b in pairs:
        by.setdefault(place[a][1], []).append((z[a] * z[b], (z[a] ** 2 + z[b] ** 2) / 2))
    return sum(sum(p for p, _ in v) / len(v) for v in by.values()) / sum(sum(q for _, q in v) / len(v) for v in by.values())


def job(a):
    name, kind, s, seed = a
    pairs, place, y = load(name)
    seen, spread, days, rng = score(pairs, place, y), statistics.pstdev(y.values()), sorted(set(place.values())), random.Random(seed)
    up = down = 0
    for _ in range(WORLDS // 4):
        e = {d: math.exp(.8 * rng.gauss(0, 1)) if kind == "very uneven" else 1. for d in days}
        k = math.sqrt(sum(v * v for v in e.values()) / len(e))
        part = {d: rng.gauss(0, 1) for d in days}
        v = score(pairs, place, {w: spread * e[d] / k * (math.sqrt(s) * part[d] + math.sqrt(1 - s) * rng.gauss(0, 1)) for w, d in place.items()})
        up += v >= seen
        down += v <= seen
    return seen, up, down


if __name__ == "__main__":
    jobs = [(n, k, s, f"{n}{k}{s}{i}") for n, k, lo, hi in ENDS for s in (lo, hi) for i in range(4)]
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(job, jobs))
    for i, (n, k, lo, hi) in enumerate(ENDS):
        a, b = res[8 * i:8 * i + 4], res[8 * i + 4:8 * i + 8]
        print(f"{n:16s}{k:12s} score {a[0][0]:+.3f}. At s = {lo:.2f} as high or higher in {100 * sum(x[1] for x in a) / WORLDS:.1f}%, at s = {hi:.2f} as low or lower in {100 * sum(x[2] for x in b) / WORLDS:.1f}%")
