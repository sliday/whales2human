"""Rests and coda marks of the Azores whales from Figure III.2 of the thesis (S300Z), page 68 of the file.

Make the drawing first:  pdftocairo -svg -f 68 -l 68 thesis.pdf page68.svg
All numbers below are in units of the drawing before its own transform."""
import re, sys

sys.path.insert(0, sys.argv[1])
import numpy as np
from resting import rests

HOUR0, HOUR = 92.83, 56.324                      # left end and one hour of the time axis
AXIS = {"211b": (699.01, 631.83), "222a": (605.76, 538.56), "222b": (512.49, 444.28), "226a": (419.22, 352.04),
        "228a": (325.94, 258.77), "228b": (232.68, 167.50), "230a": (142.43, 76.23)}    # 0 m and 1,000 m
PIECES = {"228a": [(0, 19.5)], "230a": [(0, 3 + 46 / 60), (4 + 47 / 60, 99)]}           # hours with sound


def paths(svg):
    for m in re.finditer(r"<path\b([^>]*)/>", open(svg).read()):
        f = dict(re.findall(r'([a-zA-Z-]+)="([^"]*)"', m.group(1)))
        if "transform" in f and f.get("stroke-width") == "0.14" and f.get("stroke"):
            v = np.array([float(a) for a in re.findall(r"-?\d+(?:\.\d+)?", f["d"])])
            yield f["stroke"], "C" in f["d"], v[::2], v[1::2]


def panel(y):
    """The whale whose axis holds this height: from 7 units above 0 m to 88 below."""
    return next((k for k, (zero, _) in AXIS.items() if zero - 88 <= y <= zero + 7), None)


def whales(svg):
    """For each whale the pieces of record: columns, metres, coda marks (column, metres)."""
    lines, marks = {k: [] for k in AXIS}, {k: [] for k in AXIS}
    for colour, curved, x, y in paths(svg):
        if x.min() < HOUR0 - 8 or (x.min() > 1200 and y.max() < 150):        # axis numbers, legend
            continue
        if curved and colour.startswith("rgb(87.0"):
            mid = (y.min() + y.max()) / 2
            marks[panel(mid)].append((np.floor((x.min() + x.max()) / 2), mid))
        elif not curved and colour.startswith("rgb(31.3") and len(x) > 1:
            whale = panel(y.max())
            if whale == "230a" and x.min() >= HOUR0 + 210 and x.max() <= HOUR0 + 272:   # frame around the missing sound
                continue
            lines[whale].append((np.floor(x), y))
    out = {}
    for k, (zero, kilo) in AXIS.items():
        x = np.concatenate([a for a, _ in lines[k]])
        z = (zero - np.concatenate([b for _, b in lines[k]])) * 1000 / (zero - kilo)
        pieces = []
        for start, end in PIECES.get(k, [(0, 99)]):
            a, b = HOUR0 + start * HOUR, HOUR0 + end * HOUR
            on = (x >= a) & (x <= b)
            pieces.append((x[on], z[on], sorted({(m, (zero - y) * 1000 / (zero - kilo)) for m, y in marks[k] if a <= m <= b})))
        out[k] = pieces
    return out


def collect(svg):
    out = []
    for k, pieces in whales(svg).items():
        for x, z, marks in pieces:
            out += rests(k, x, z, marks)[0]
    return out
