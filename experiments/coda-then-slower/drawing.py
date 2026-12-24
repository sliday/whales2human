"""The seven Azores dives of Figure III.2 (S300Z, page 68 of the file) joined with the click table (S429C).

Make the drawing first:  pdftocairo -svg -f 68 -l 68 thesis.pdf page68.svg
Numbers are in units of the drawing before its own transform."""
import re

import numpy as np

from rule import descents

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


def lines_and_marks(svg):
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
    return lines, marks


def clicks(table):
    """Column, second of the tag and depth of every click of the seven tags, in time order."""
    out = {k: [] for k in AXIS}
    with open(table) as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()[:4]
            tag = tag.strip('"')
            if tag.startswith("pm10_") and tag[5:] in out and z != "NA":
                out[tag[5:]].append((np.floor(HOUR0 + float(t) / 3600 * HOUR), float(t), float(z)))
    return {k: np.array(sorted(v, key=lambda r: r[1])) for k, v in out.items()}


def collect(svg, table, **limits):
    lines, marks = lines_and_marks(svg)
    K, out = clicks(table), []
    for k, (zero, kilo) in AXIS.items():
        x = np.concatenate([a for a, _ in lines[k]])
        z = (zero - np.concatenate([b for _, b in lines[k]])) * 1000 / (zero - kilo)
        for start, end in PIECES.get(k, [(0, 99)]):
            a, b = np.floor(HOUR0 + start * HOUR), np.floor(HOUR0 + end * HOUR)
            on = (x >= a) & (x <= b)
            m = sorted({(c, (zero - y) * 1000 / (zero - kilo)) for c, y in marks[k] if a <= c <= b})
            out += descents(k, x[on], z[on], m, K[k], **limits)
    return out
