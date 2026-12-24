"""Checks chosen AFTER the score. None of them changes the verdict of plan.md.

  python3 -I after.py PHOTOS.xlsx GALAPAGOS.csv
"""
import collections
import csv
import importlib.util
import math
import os
import random
import sys

spec = importlib.util.spec_from_file_location("afternoon", os.path.join(os.path.dirname(os.path.abspath(__file__)), "afternoon.py"))
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
MAIN = A.MAIN
HOURS = ((5, 9), (9, 12), (12, 15), (15, 19))


def classes(cells):
    for c in cells:
        for a, b in HOURS[1:]:
            c["h%d" % a] = float(a <= c["clock"] < b)
    return ["h9", "h12", "h15"]


def by_class(name, cells, extra=("followed", "first"), by="year"):
    names = classes(cells)
    r = A.fit(cells, names + list(extra), by=by)
    print("%-46s against 5 to 9 h: %s" % (name, ", ".join("%s to %s h x%.2f (%.2f to %.2f)" % (
        a, b, math.exp(r["h%d" % a][0]), *map(math.exp, A.limits(r["h%d" % a]))) for a, b in HOURS[1:])))


def shares(cells):
    return "  ".join("%d-%d h %d/%d %.1f%%" % (a, b, sum(c["y"] for c in g), len(g), 100 * sum(c["y"] for c in g) / len(g))
                     for a, b in HOURS for g in [[c for c in cells if a <= c["clock"] < b]] if g)


def p_value(r):
    return math.erfc(abs(r[0] / r[1]) / math.sqrt(2))


def main(photos, galapagos):
    days = A.load(photos)
    print("1. Which size of cluster carries the afternoon")
    sets = {}
    for label, low, high in (("exactly 3", 3, 3), ("3 or more (the plan)", 3, 99), ("4 or more", 4, 99),
                             ("5 or more", 5, 99), ("6 or more", 6, 99)):
        copy = {k: dict(d, clusters={n: c for n, c in d["clusters"].items() if low <= c[2] <= high}) for k, d in days.items()}
        sets[label] = cells = A.steps(copy, many=low)
        for c, whole in zip(cells, A.steps(days)):
            c["male"] = whole["male"]
        r = A.fit(cells, MAIN)
        A.line(label, r, cells)
        print("    p %.4f   %s" % (p_value(r["clock"]), shares(cells)))

    print("\n2. The clock in classes, time followed held")
    for label in ("3 or more (the plan)", "4 or more", "exactly 3"):
        by_class(label, sets[label])
        by_class(label + ", same day only", sets[label], extra=("first",), by="day")

    print("\n3. How firm is 4 or more")
    four = sets["4 or more"]
    for label, keep in (("no mature male that day", lambda c: not c["male"]), ("2005 to 2010", lambda c: c["year"] <= 2010),
                        ("2011 to 2016", lambda c: c["year"] >= 2011), ("Dalhousie team", lambda c: c["org"] == "DAL"),
                        ("Aarhus team", lambda c: c["org"] == "AU"), ("before 17:00", lambda c: c["clock"] < 17)):
        g = [c for c in four if keep(c)]
        A.line(label, A.fit(g, MAIN), g)
    A.line("clock alone", A.fit(four, ["clock"]), four)
    A.line("days in a row counted as one", A.fit(four, MAIN, unit="trip"), four)
    A.line("with hours left", A.fit(four, MAIN + ["left"]), four)
    first = [c for c in four if c["followed"] < 1]
    A.line("first hour of a follow only", A.fit(first, ["clock"]), first)
    A.line("same day only", A.fit(four, ["clock"], by="day"), four)
    for many in (3, 4):
        met = [c for c in A.steps(days, many=many, from_first=True) if c["followed"] < 1]
        A.line("first hour after the first meeting of the day, %d+" % many, A.fit(met, ["clock"]), met)
        print("    " + shares(met))
    for label, args in (("lost after 1 h", dict(lost=3600)), ("lost after 4 h", dict(lost=14400)),
                        ("since the first photograph of the day", dict(from_first=True))):
        g = A.steps(days, many=4, **args)
        A.line(label, A.fit(g, MAIN), g)
    lows = []
    for day in {c["day"] for c in four if c["y"]}:
        r = A.fit([c for c in four if c["day"] != day], MAIN)["clock"]
        lows.append((math.exp(9 * r[0]), math.exp(9 * A.limits(r)[0])))
    print("without each of %d days in turn: factor %.2f to %.2f, lower limit %.2f to %.2f" % (
        len(lows), min(a for a, _ in lows), max(a for a, _ in lows), min(b for _, b in lows), max(b for _, b in lows)))
    for year in sorted({c["year"] for c in four if c["y"]}):
        g = [c for c in four if c["year"] != year]
        r = A.fit(g, MAIN)["clock"]
        print("  without %d: x%.2f (%.2f to %.2f)" % (year, math.exp(9 * r[0]), *[math.exp(9 * v) for v in A.limits(r)]))

    print("\n4. Trying four sizes: how often does at least one of 2, 3, 4, 5 say CLOCK on whales without a clock?")
    # Every day keeps its boat times. What the whales did is copied from another day that is at least as long:
    # an unbroken piece of the donor's steps, begun at a random place and wrapped at its end.
    # (A first version moved clusters by the second and squeezed long days into short ones. It said a false yes in 24%.)
    rng = random.Random(7)
    largest = {}
    for many in (2, 3, 4, 5):
        for i, c in enumerate(A.steps(days, many=many)):
            largest[i] = many if c["y"] else largest.get(i, 0)
    base = A.steps(days)
    line_of = collections.defaultdict(list)
    for i, c in enumerate(base):
        line_of[c["day"]].append(i)
    said = collections.Counter()
    rounds = 400
    for _ in range(rounds):
        value = {}
        for name, own in line_of.items():
            donor = rng.choice([o for o in line_of.values() if len(o) >= len(own)])
            turn = rng.randrange(len(donor))
            for j, i in enumerate(own):
                value[i] = largest[donor[(turn + j) % len(donor)]]
        hit = [A.verdict(A.fit([dict(c, y=int(value[i] >= many)) for i, c in enumerate(base)], MAIN)) == "CLOCK"
               for many in (2, 3, 4, 5)]
        said.update(m for m, h in zip((2, 3, 4, 5), hit) if h)
        said["any"] += any(hit)
        said["4 or 5"] += hit[2] or hit[3]
    print(", ".join("%s: %.1f%%" % (k, 100 * said[k] / rounds) for k in (2, 3, 4, 5, "4 or 5", "any")), "of %d rounds" % rounds)

    print("\n5. Clusters counted once each instead of time")
    for many in (3, 4):
        cells = []
        for name, d in days.items():
            for c in d["clusters"].values():
                if c[2] >= 1:
                    cells.append(dict(day=name, year=d["year"], clock=c[0] / 3600, y=int(c[2] >= many)))
        A.line("a cluster has %d or more adults" % many, A.fit(cells, ["clock"]), cells)

    print("\n6. Galapagos 2023")
    notes = collections.defaultdict(set)
    with open(galapagos, newline="") as handle:
        for r in csv.DictReader(handle):
            h, m = map(int, r["interval_start"][11:16].split(":"))
            notes[r["Date"], h * 3600 + m * 60].add(r["Behaviour.state"])
    g = A.other_ocean(galapagos)
    named = [dict(c, y=c["social"]) for c in g if notes[c["day"], round(c["clock"] * 3600)] != {"NA"}]
    for label, cells in (("4 or more adults", g), ("socialising or resting", [dict(c, y=c["social"]) for c in g]),
                         ("the same, steps without a note left out", named)):
        A.line(label + ", clock alone", A.fit(cells, ["clock"], by="all"), cells)
        print("    " + shares(cells))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
