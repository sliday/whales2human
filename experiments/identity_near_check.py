"""Second calculation for identity-near-plan.md with other code, plus checks added after the scores.

  python -I identity_near_check.py pacific_coda_data.csv Figure4_Data.RData
"""
import csv
import math
import random
import statistics as st
import sys
import warnings
from itertools import permutations

import rdata

rng = random.Random(11)
MARK = {t: c for c, v in dict(FP="611 614", PALI="102 411 412 48 711 73 82 94 95", PO="515 613 68 712 79 89", REG="108 51 512 62 71 74 81 92 96",
                              RI="45 715", SH="313", SI="39 413 69").items() for t in v.split()}
CLANS = sorted(set(MARK.values()))
rows = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", newline="")) if r["clan_name"] in CLANS]


def km(p, q):
    a, b, c, d = map(math.radians, (*p, *q))
    return 6371 * math.acos(max(-1, min(1, math.sin(a) * math.sin(c) + math.cos(a) * math.cos(c) * math.cos(b - d))))


def build(rows, least=1):
    """{repertoire: (clan, place, year, position, {clan: share of its identity types})}"""
    groups = {}
    for r in rows:
        groups.setdefault(r["grpvar"], []).append(r)
    out = {}
    for g, v in groups.items():
        typed = [MARK.get(r["coda_type"], "") for r in v if r["coda_type"] != "#N/A"]
        if len(typed) >= least:
            where = st.fmean(float(r["latitude"]) for r in v), st.fmean(float(r["longitude"]) for r in v)
            out[g] = v[0]["clan_name"], v[0]["loc"], v[0]["year"], where, {c: typed.count(c) / len(typed) for c in CLANS}
    return out


def table(reps, radius=1000, same_place=False, unit=1):
    """{clan: [(shares, clans nearby, name)]}, one row per place, or per place and year with unit=2."""
    units = {}
    for g, v in reps.items():
        units.setdefault((v[0], v[1]) if unit == 1 else (v[0], v[1], v[2]), []).append(v)
    out = {c: [] for c in CLANS}
    for key, v in sorted(units.items()):
        close = set()
        for b in CLANS:
            hits = [any(o[0] == b and (o[1] == r[1] if same_place else km(o[3], r[3]) <= radius) for o in reps.values()) for r in v]
            if b != key[0] and st.fmean(hits) >= .5:
                close.add(b)
        out[key[0]].append(({c: st.fmean(r[4][c] for r in v) for c in CLANS}, close, key[1:], len(v)))
    return out


def compare(t, deal=None, skip=(), weigh=False, marked=False):
    """Mean over ordered clan pairs of the neighbour's share near and far. With weigh, every repertoire counts once, not every place.
    With marked, neighbours without any identity type are left out."""
    def mean(v):
        return sum(s * n for s, n in v) / sum(n for _, n in v)
    x, y = [], []
    for a, places in t.items():
        near = [p[1] for p in places]
        if deal:
            deal.shuffle(near)
        for b in CLANS:
            if b == a or a in skip or b in skip or marked and b not in MARK.values():
                continue
            one = [(p[0][b], p[3] if weigh else 1) for p, n in zip(places, near) if b in n]
            two = [(p[0][b], p[3] if weigh else 1) for p, n in zip(places, near) if b not in n]
            if len(one) >= 1 and len(two) >= 2:
                x.append(mean(one))
                y.append(mean(two))
    return st.fmean(x), st.fmean(y), len(x), sum(i < j for i, j in zip(x, y))


def line(title, t, draws=20000, **k):
    x, y, n, fewer = compare(t, **k)
    lower = sum((lambda q: q[0] - q[1])(compare(t, rng, **k)) <= x - y + 1e-12 for _ in range(draws)) / draws
    print("%-44s near %.2f%% far %.2f%%, fewer nearby in %d of %d pairs, one-sided p %.3f" % (title, 100 * x, 100 * y, fewer, n, lower), flush=True)


reps = build(rows)
base = table(reps)
if "--power" in sys.argv:
    for drop in (.25, .28, .5, .55, .6, .75):
        found = 0
        for _ in range(1000):
            fake = {}
            for a, places in base.items():
                use = [p[0] for p in places]
                rng.shuffle(use)
                fake[a] = [({c: s * (1 - drop) if c in p[1] else s for c, s in u.items()}, *p[1:]) for u, p in zip(use, places)]
            x, y = compare(fake)[:2]
            found += sum((lambda q: q[0] - q[1])(compare(fake, rng)) <= x - y + 1e-12 for _ in range(199)) < 10
        print("neighbour's marks used %.0f%% less nearby: found in %.0f%% of 1,000 worlds" % (100 * drop, found / 10), flush=True)
    sys.exit()
line("as planned", base)
print("-- checks after the scores")
for r in (500, 1500, 2000):
    line("near means %d km" % r, table(reps, r))
line("near means the same recording place", table(reps, same_place=True))
line("a unit is a place in one year", table(reps, unit=2))
line("repertoires with 50+ typed codas", table(build(rows, 50)))
line("without southern New Zealand (males)", table({g: v for g, v in reps.items() if v[1] != "NZL_S"}))
for c in CLANS:
    line("without " + c, base, skip=(c,))
line("every repertoire counts once", base, weigh=True)


def rule(least):
    """Identity types by the rule of the authors' Figure 2 script on the public labels: critfact 5, minrep `least`."""
    use, types = {}, {r["coda_type"] for r in rows if r["coda_type"] != "#N/A"}
    for r in rows:
        if r["coda_type"] != "#N/A":
            use.setdefault((r["clan_name"], r["grpvar"]), []).append(r["coda_type"])
    passed = set()
    for t in types:
        share = {c: sorted((v.count(t) / len(v) for k, v in use.items() if k[0] == c), reverse=True) for c in CLANS}
        top, second = sorted(CLANS, key=lambda c: -st.fmean(share[c]))[:2]
        most, rest = st.fmean(share[top]), [s for c in CLANS if c != top for s in share[c]]
        even = st.fmean(share[top][:least]) / (st.median(share[top]) + 1e-5)
        if most > 5 * st.fmean(share[second]) and most > 5 * st.fmean(rest) and even <= 5:
            passed.add(t)
    return passed


ALL = dict(MARK)
for least in (15, 5):
    good = rule(least)
    MARK = {t: c for t, c in ALL.items() if t in good}
    print("minrep %d: %d types meet the rule on public labels, %d of our 32. Not met by %s"
          % (least, len(good), len(MARK), " ".join(sorted(set(ALL) - good))))
    part = table(build(rows))
    line("   only those types", part)
    line("   only those types, every repertoire once", part, weigh=True)
for least in (15, 5):
    good = rule(least)
    MARK = {t: c for t, c in ALL.items() if t in good}
    line("minrep %d, only neighbours with such types" % least, table(build(rows)), marked=True)
MARK = ALL
print("places with the largest share of another clan's identity codas:")
top = sorted(((p[0][b], a, p[2][0], b, b in p[1]) for a, v in base.items() for p in v for b in CLANS if b != a), reverse=True)[:8]
for s, a, where, b, close in top:
    n = sum(v[0] == a and v[1] == where for v in reps.values())
    print("   %-4s at %-4s: %.1f%% are %s codas, %s, %d repertoires" % (a, where, 100 * s, b, "near it" if close else "far from it", n))

warnings.simplefilter("ignore")
tables = rdata.read_rda(sys.argv[2])
link = {}
for name in ("IDmean", "nonIDmean"):
    link[name] = {frozenset(str(v).replace("PAL", "PALI") for v in (r.Var1, r.Var2)): (float(r.geov), float(r.acsim)) for _, r in tables[name].iterrows()}


def r_of(d, to):
    keys = list(d)
    return st.correlation([d[k][0] for k in keys], [d[frozenset(to[c] for c in k)][1] for k in keys])


draws = []
for p in permutations(CLANS):
    to = dict(zip(CLANS, p))
    draws.append((r_of(link["IDmean"], to), r_of(link["nonIDmean"], to)))
one = lambda v: st.fmean(x <= v[0] + 1e-12 for x in v)
two = lambda v: st.fmean(abs(x) >= abs(v[0]) - 1e-12 for x in v)
for title, v in (("identity", [a for a, b in draws]), ("other", [b for a, b in draws]), ("difference", [a - b for a, b in draws])):
    print("%-10s %.3f one-sided %.4f two-sided %.4f" % (title, v[0], one(v), two(v)))
