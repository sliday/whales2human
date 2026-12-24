"""Archive attribution on S19. Keep the row-level JSON local."""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction as F
from itertools import permutations
from math import comb
from pathlib import Path
from statistics import mean

SHA = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
AREAS = ("BAL", "CAR")
COLUMNS = "ordered sorted span first middle last constant shuffled reversed".split()


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected IDcall v2")
    components = {a: [] for a in AREAS}
    calls = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            area = row["recloc"]
            if area not in AREAS:
                continue
            date = datetime.strptime(row["date"], "%m/%d/%Y").date().isoformat()
            if not row["grpvar"]:
                raise ValueError("Missing repertoire")
            links = {date, "g" + row["grpvar"]}
            for block in components[area].copy():
                if block & links:
                    links.update(block)
                    components[area].remove(block)
            components[area].append(links)
            if row["nclicks"] != "4":
                continue
            key = area + "/" + row["codanum"]
            gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, 4))
            if key in calls or min(gaps) <= 0:
                raise ValueError(key)
            calls[key] = area, date, gaps

    scale = 10 ** max(-x.as_tuple().exponent for _, _, g in calls.values() for x in g)
    groups = defaultdict(list)
    for key, (area, date, gaps) in calls.items():
        start = next(min(b) for b in components[area] if date in b)
        groups[area, start].append((key, date, tuple(int(x * scale) for x in gaps)))
    return groups, scale


def split(area, start, size):
    year = int(start[:4])
    if year <= (2004 if area == "BAL" else 2009):
        return "train"
    if area == "CAR" and 2014 <= year <= 2016:
        return "spent"
    return "small" if size < 5 else "test"


def views(g):
    return [g, tuple(sorted(g)), (sum(g),), *((x,) for x in g)]


def score(g, area, library):
    # A win contributes two half-points. Six orders give twelve units.
    def half_points(v, index):
        def radius(a):
            ref = library[a][index]
            distances = sorted(sum(abs(x-y) for x, y in zip(v, h)) for h in ref)
            return distances[(len(ref)-1)//20]

        own, other = radius(area), radius("CAR" if area == "BAL" else "BAL")
        return int(own < other) + int(own <= other)

    orders = [half_points(p, 0) for p in permutations(g)]
    simple = [6 * half_points(v, i) for i, v in enumerate(views(g)) if i]
    return [6 * orders[0], *simple, 6, sum(orders), 6 * orders[-1]]


def totals(rows):
    return [len(rows)] + list(map(sum, zip(*rows)))


def summarize(groups):
    regional = {}
    for a in AREAS:
        rows = [r for k, r in groups.items() if k.startswith(a)]
        regional[a] = [mean(F(r[i], 12*r[0]) for r in rows) for i in range(1, 10)]
    values = list(map(mean, zip(*regional.values())))
    return regional, values, values[0] - max(values[1:7])


def main(path):
    train = {a: [] for a in AREAS}
    test, ids = {}, {}
    groups, scale = read(path)
    # Post-score diagnostic only. Does numeric precision differ across archives?
    grid = defaultdict(int)
    for (a, start), calls in groups.items():
        part = split(a, start, len(calls))
        block = a + "/" + start
        for key, date, g in calls:
            grid[a + "/" + part] += int(all(x * 1000 % scale == 0 for x in g))
            ids[key] = [part, block, date]
            if part == "train":
                train[a].append(views(g))
            elif part == "test":
                test[key] = (a, g)
    library = {a: list(zip(*v)) for a, v in train.items()}
    blocks, dates = defaultdict(list), defaultdict(list)
    points = {}
    for key, (a, g) in test.items():
        points[key] = score(g, a, library)
        _, block, date = ids[key]
        blocks[block].append(points[key])
        dates[a + "/" + date].append(points[key])
    groups = {k: totals(v) for k, v in blocks.items()}
    regional, values, gain = summarize(groups)
    delete = {k: summarize({j: r for j, r in groups.items() if j != k})[2]
              for k in groups}
    w = sum(r[1] > r[2] for r in groups.values())
    n = sum(r[1] != r[2] for r in groups.values())
    tail = F(sum(comb(n, i) for i in range(w, n+1)), 2**n)
    margin = F(1, 20)
    verdict = "INCONCLUSIVE"
    if (gain >= margin and values[0]-values[7] >= margin and tail <= margin
            and all(r[0] > r[1] for r in regional.values()) and min(delete.values()) > 0):
        verdict = "CONFIRMED"
    elif max(gain, max(delete.values())) < margin:
        verdict = "REFUTED"
    print(json.dumps(dict(grid=grid, columns=COLUMNS, ids=ids, points=points, groups=groups,
                          dates={k: totals(v) for k, v in dates.items()},
                          regional=regional, values=values, gain=gain, delete=delete,
                          sign=[w, n, tail], verdict=verdict), sort_keys=True, default=str))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
