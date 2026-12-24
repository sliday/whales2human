"""Second calculation for neighbour-style-plan.md with other code, plus checks added after the scores.

  python -I neighbour_style_check.py figure_4.pdf pacific_coda_data.csv
"""
import csv
import math
import random
import re
import statistics as st
import sys
import zlib
from itertools import permutations

rng = random.Random(5)
NAMES = {"205 150 205": "FP", "205 173 0": "RI", "255 127 0": "PALI", "67 110 238": "PO", "154 205 50": "REG", "178 34 34": "SH", "93 71 139": "SI"}
CLANS = list(NAMES.values())


def circles():
    """Every marker is two filled half discs. Take each half's own outline, not the marker position used by the main program."""
    raw = open(sys.argv[1], "rb").read()
    code = zlib.decompressobj().decompress(raw[raw.index(b"stream") + 7:].lstrip(b"\r\n")).decode("latin-1").split()
    halves, stack, colour, path = [], [], None, []
    for w in code:
        if re.fullmatch(r"-?\d*\.?\d+", w):
            stack.append(float(w))
            continue
        if w == "rg":
            colour = NAMES.get(" ".join(str(round(255 * v)) for v in stack[-3:]))
        elif w in "mlc" and len(stack) >= 2:
            path = path if w != "m" else []
            path += [(stack[i], stack[i + 1]) for i in range(0, len(stack) - 1, 2)]
        elif w == "f":
            size = [max(v) - min(v) for v in zip(*path)] if path else [0, 0]
            if colour and abs(size[0] - 3) < .01 and abs(size[1] - 6) < .01:  # half a marker, not the other coloured shapes
                halves.append((colour, [p[0] for p in path], [p[1] for p in path]))
            path = []
        stack = []
    return halves


halves = circles()
marks = []
for first, second in zip(halves[::2], halves[1::2]):
    ys, xs = first[2] + second[2], first[1] + second[1]
    marks.append((first[0], second[0], (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))
print("markers", len(marks), "halves", len(halves))
# Axes from the tick marks printed in the figure: 0.2 and 1.0 across, 2 and 10 up.
# The right panel shares the left one's height scale and has no labels of its own.
left, right = marks[:42], marks[42:]
assert max(m[2] for m in left) < 203 < min(m[2] for m in right)
value = lambda y: 2 + 8 * (y - 59.475341) / (151.274809 - 59.475341)

place, clan = {}, {}
with open(sys.argv[2], encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["clan_name"] in CLANS:
            clan[r["grpvar"]] = r["clan_name"]
            place.setdefault(r["grpvar"], []).append((float(r["latitude"]), float(r["longitude"])))
place = {k: (st.fmean(p[0] for p in v), st.fmean(p[1] for p in v)) for k, v in place.items()}


def km(p, q):
    a, b, c, d = map(math.radians, (*p, *q))
    return 6371 * math.acos(max(-1, min(1, math.sin(a) * math.sin(c) + math.cos(a) * math.cos(c) * math.cos(b - d))))


over = {}
for a in CLANS:
    mine = [r for r in clan if clan[r] == a]
    for b in CLANS:
        if a != b:
            over[a, b] = st.fmean(any(km(place[r], place[o]) <= 1000 for o in clan if clan[o] == b) for r in mine)


def centred(v):
    m = st.fmean(v)
    return [x - m for x in v]


def pearson(x, y):
    x, y = centred(x), centred(y)
    return sum(a * b for a, b in zip(x, y)) / math.sqrt(sum(a * a for a in x) * sum(b * b for b in y))


def relabelled(x, y, keys):
    out = []
    for p in permutations(CLANS):
        to = dict(zip(CLANS, p))
        out.append(pearson([x[k] for k in keys], [y[to[k[0]], to[k[1]]] for k in keys]))
    return out[0], st.fmean(r <= out[0] + 1e-12 for r in out), st.fmean(abs(r) >= abs(out[0]) - 1e-12 for r in out)


def two_way(m):
    """Remove what belongs to the first clan and to the second clan of a pair, by alternating averages."""
    m = dict(m)
    for _ in range(200):
        for side in (0, 1):
            for c in CLANS:
                keys = [k for k in m if k[side] == c]
                a = st.fmean(m[k] for k in keys)
                for k in keys:
                    m[k] -= a
    return m


for title, panel in (("identity", left), ("non-identity", right)):
    d = {(a, b): value(y) for a, b, x, y in panel}
    keys = sorted(d)
    print("%s: %d pairs, r %.3f, relabelling one-sided %.3f, two-sided %.3f" % (title, len(d), *relabelled(over, d, keys)))
    half = [k for k in keys if k[0] < k[1]]
    mean = lambda m: {k: (m[k] + m[k[::-1]]) / 2 for k in m}
    print("   each pair once, averaged: r %.3f, relabelling one-sided %.3f, two-sided %.3f" % relabelled(mean(over), mean(d), half))
    print("   after removing each clan's own level as first and second: r %.3f, one-sided %.3f, two-sided %.3f" % relabelled(two_way(over), two_way(d), keys))
    signs = [(over[k] - over[k[::-1]]) * (d[k] - d[k[::-1]]) for k in half]
    print("   within a pair, the direction with more overlap has the smaller distance in %d of %d" % (sum(s < 0 for s in signs), sum(s != 0 for s in signs)))
    if title == "non-identity":
        print("   first clan: mean distance, mean overlap | as second clan")
        for c in CLANS:
            print("     %-4s %.2f %.2f | %.2f %.2f" % (c, st.fmean(d[k] for k in keys if k[0] == c), st.fmean(over[k] for k in keys if k[0] == c),
                                                      st.fmean(d[k] for k in keys if k[1] == c), st.fmean(over[k] for k in keys if k[1] == c)))
        nonid = {"FP": 2003, "PALI": 875, "PO": 831, "REG": 4744, "RI": 1351, "SH": 4866, "SI": 724}  # their Table S1
        for side, name in ((0, "first"), (1, "second")):
            print("   distance against ln(number of non-identity codas) of the %s clan: r %.3f" % (name, pearson([math.log(nonid[k[side]]) for k in keys], [d[k] for k in keys])))
        # Resample clans instead of codas: a pair drawn twice counts twice, a clan is never paired with itself.
        boot = []
        while len(boot) < 4000:
            s = [rng.choice(CLANS) for _ in CLANS]
            ks = [(a, b) for a in s for b in s if a != b]
            x, y = centred([over[k] for k in ks]), centred([d[k] for k in ks])
            if len(set(s)) > 2 and sum(a * a for a in x) > 1e-9:
                boot.append(sum(a * b for a, b in zip(x, y)) / sum(a * a for a in x))
        boot.sort()
        x, y = centred([over[k] for k in keys]), centred([d[k] for k in keys])
        print("   slope %.2f, middle 95%% when clans are resampled %.2f to %.2f" % (sum(a * b for a, b in zip(x, y)) / sum(a * a for a in x), boot[100], boot[3899]))
