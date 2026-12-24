"""T-1799. Plain-loop check adapted from T-1328's separate recount.py."""
import hashlib
import sys
import warnings
from bisect import bisect_left, bisect_right
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from statistics import median

import rdata

PINS = {
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
}
D = sys.argv[1]
for name, digest in PINS.items():
    with (Path(D) / name).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(name)

LOCAL = {"sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055}
SETS = [
    ("sw02_254", LOCAL),
    ("sw14_119", {"sw14_119a": 0, "sw14_119b": 1870.17}),
    ("sw15_061", {"sw15_061b": 0, "sw15_061c": 3833.84}),
    ("sw15_078", {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84}),
    ("sw15_078", {"sw15_078c": 2466.84, "sw15_078d": 3053.39}),
    ("sw15_090", {"sw15_090a": 0, "sw15_090b": 1449.72}),
    ("sw15_091", {"sw15_091a": 0, "sw15_091b": 2011.47}),
    ("sw18_140", {"sw18_140a": 0, "sw18_140b": 2093.46}),
    ("sw21_215", {"sw21_215a": 0, "sw21_215b": 13570.05}),
    ("sw19_241", {"sw19_241a": 1567067565.2, "sw19_241b": 1567071795.2}),
]


def clicks():
    want, raw = {t for _, g in SETS for t in g}, {}
    with open(D + "/clall.txt") as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            tag = tag[1:-1]
            if tag in want:
                raw.setdefault(tag, {}).setdefault(float(t), float(z))
    return {k: sorted(v.items()) for k, v in raw.items()}


def minutes():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        new = rdata.read_rda(D + "/Supplementary_data.Rdata")
    rows = {}
    for tag, t, x in zip(new["mtab"]["ind"], new["mtab"]["datetime"], new["fitBool_baseline"]):
        rows.setdefault(str(tag), []).append((float(t), bool(x)))
    return rows


def dives(c):
    """Usual clicks, and complete hunting dives as (start, end)."""
    t = [x for x, _ in c]
    use = [(x, z) for k, (x, z) in enumerate(c)
           if (k == 0 or x - t[k - 1] > .2) and (k == len(c) - 1 or t[k + 1] - x > .2)]
    runs = [[use[0]]]
    for a, b in pairwise(use):
        if b[0] - a[0] >= 480:
            runs.append([])
        runs[-1].append(b)
    out = []
    for k, r in enumerate(runs):
        whole = k < len(runs) - 1 and (k > 0 or r[0][0] >= 480)
        if whole and r[-1][0] - r[0][0] >= 600 and median(z for _, z in r) >= 200:
            out.append((r[0][0], r[-1][0]))
    return [x for x, _ in use], out


def twice(x, y):
    """Times in x of five clicks in a row that y repeats: gaps within 2 ms, start within 2.5 s."""
    hits = []
    for i in range(len(x) - 4):
        for j in range(bisect_left(y, x[i] - 2.5), min(bisect_right(y, x[i] + 2.5), len(y) - 4)):
            if all(abs((x[i + q + 1] - x[i + q]) - (y[j + q + 1] - y[j + q])) < .002 for q in range(4)):
                hits += x[i:i + 5]
                break
    return sorted(set(hits))


def close(x, hits):
    k = bisect_left(hits, x)
    return any(abs(x - h) < 60 for h in hits[max(k - 1, 0):k + 1])


def span(date, group, tag, a, b):
    if tag != "sw15_078c":
        return True
    return b <= 16316 if "sw15_078a" in group else a >= 16376


raw, base = clicks(), minutes()
found = {k: dives(v) for k, v in raw.items()}
kept = {}
for tag, (use, ds) in found.items():
    for date, g in SETS:
        if tag in g and date != "sw02_254":
            for other in g:
                if other != tag:
                    shift = g[other] - g[tag]
                    hits = twice(use, [x + shift for x in found[other][0]])
                    ds = [d for d in ds if not close(d[1], hits)]
    if tag in LOCAL:
        ds = [d for d in ds if d[0] + LOCAL[tag] >= 15 * 3600 + 20 * 60]
    if tag.startswith("sw19"):
        o = next(g[tag] for _, g in SETS if tag in g)
        ds = [d for d in ds if {ok for t, ok in base[tag] if d[0] - 60 < t - o < d[1]} == {True}]
    kept[tag] = ds


def check():
    for date, group in SETS:
        z = {tag: dict(raw[tag]) for tag in group}
        for a in group:
            for b in group:
                if a == b or len(kept[b]) < 2:
                    continue
                for s, e in kept[a]:
                    if not span(date, group, a, s, e):
                        continue
                    for p, q in kept[b]:
                        gap = p - s + (group[b] - group[a])
                        if not (180 <= gap < 900 and span(date, group, b, p, q)):
                            continue
                        # Age of B at the two deadlines.
                        wait = e - s - gap + 480.2
                        finish = e - s - gap + 600
                        observed = wait < q - p < finish
                        expected = Fraction()
                        early = Fraction()
                        # Reverse rank = size of the risk set (no ties in these data).
                        durations = sorted((v - u for u, v in kept[b]), reverse=True)
                        assert len(set(durations)) == len(durations)
                        for rank, duration in enumerate(durations, 1):
                            if wait < duration < finish and duration <= q - p:
                                expected += Fraction(1, rank)
                            if wait - 480.2 <= duration <= wait and duration <= q - p:
                                early += Fraction(1, rank)
                        other = [(x, y) for x, y in kept[a] if x != s]
                        deep = observed and z[a][e] >= 100 and z[b][q] >= 100
                        # Fix B's end. Which A durations put it in the remaining time?
                        age_a = q - p + gap
                        count = sum(age_a - 600 < y - x < age_a - 480.2 and
                                    z[a][y] >= 100 and z[b][q] >= 100 for x, y in other)
                        yield (date, wait - 480.2 <= q - p <= wait, early, observed, expected,
                               deep, Fraction(count, len(other)))


rows = list(check())
print("date links early expected late expected deep-late schedule")
for day in sorted({r[0] for r in rows}) + ["all"]:
    subset = [r for r in rows if day == "all" or r[0] == day]
    print(day, len(subset), *(sum(column) for column in list(zip(*subset))[1:]))
