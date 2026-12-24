"""Read one whole-record page of FFI 21/00688 Appendix B: depth, clicking and the auditor's marks against time.

Pages come from `pdftocairo -svg -f N -l N`. Every length below is in points of that page."""
import re
from itertools import product

import numpy as np

COLOUR = {"black": (0, 0, 0), "pink": (100, 0, 100), "green": (49, 100, 63.1), "cyan": (0, 100, 100), "blue": (0, 0, 100),
          "grid": (87.3, 87.3, 87.3), "axis": (14.9, 14.9, 14.9)}
# The digits are outlines. Their drawing commands tell them apart, except 6 from 9.
DIGIT = {"MCCCCCCZMCCCCZM": "0", "MLLLLCLZM": "1", "MLCLCCCCCLCCCCLCLZM": "2", "MLCCCLCCCCCCCLCCCCCZM": "3", "MLLLLLLLLLLZMLLZM": "4",
         "MLLLCCCCLCCCCCLLZM": "5", "MCCCCCCCCCCZMCCCCZM": "[69]", "MLLLCLCZM": "7", "MCCCCCCCCZMCCCCZMCCCCZM": "8", "MLLLZMLLLZM": ":"}
NUMBER = re.compile(r"-?\d+\.?\d*")


def shapes(svg):
    """(fill, line, width, drawing commands, corner points on the page) of every path."""
    def colour(v):
        c = [float(x) for x in NUMBER.findall(v or "")]
        return next((k for k, r in COLOUR.items() if len(c) == 3 and max(abs(a - b) for a, b in zip(c, r)) < .2), None)
    out = []
    for m in re.finditer(r"<path ([^>]*?)/>", svg):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', m[1]))
        n = np.array(NUMBER.findall(a.get("d", "")), float)
        if len(n) < 2 or len(n) % 2:
            continue
        q = n.reshape(-1, 2)
        if "transform" in a:
            A = [float(x) for x in NUMBER.findall(a["transform"])]
            q = np.c_[q[:, 0] * A[0] + A[4], q[:, 1] * A[3] + A[5]]
        out.append((colour(a.get("fill")), colour(a.get("stroke")), float(a.get("stroke-width", 0)), "".join(re.findall("[A-Z]", a["d"])), q))
    return out


def rows(svg):
    """Printed digits by baseline height."""
    glyph = dict(re.findall(r'<g id="(glyph-\d+-\d+)">\s*<path d="([^"]*)"', svg))
    out = {}
    for g, x, y in re.findall(r'<use xlink:href="#(glyph-\d+-\d+)" x="([-\d.]+)" y="([-\d.]+)"', svg):
        out.setdefault(float(y), []).append((float(x), DIGIT.get("".join(re.findall("[A-Z]", glyph.get(g, ""))), "")))
    return {y: sorted(v) for y, v in out.items()}


def line(at, labels, clock=False):
    """Straight line through the labels, trying 6 and 9 for each unclear digit. Hours go on after midnight."""
    best = None
    for c in product(*[[t.replace("[69]", "%s") % k for k in product("69", repeat=t.count("["))] for t in labels]):
        v = np.array([int(t[:2]) + int(t[3:]) / 60 if clock else int(t) for t in c], float)
        if clock:
            v += 24 * np.r_[0, np.cumsum(np.diff(v) < 0)]
        fit = np.polyfit(at, v, 1)
        off = abs(np.polyval(fit, at) - v).max()
        if best is None or off < best[0]:
            best = off, fit
    assert best[0] < (.01 if clock else .5), (labels, best)
    return lambda x: np.polyval(best[1], x)


def read(path):
    svg = open(path).read()
    S, R = shapes(svg), rows(svg)
    flat = lambda q, k: len(q) == 2 and abs(q[0, k] - q[1, k]) < 1e-3
    right = max(q[0, 0] for f, s, w, c, q in S if s == "axis" and flat(q, 0) and 60 < abs(q[0, 1] - q[1, 1]) < 80)
    grid = np.array(sorted({round(q[0, 1], 3) for f, s, w, c, q in S if s == "grid" and flat(q, 1) and 380 < q[0, 1] < 556}))
    texts = [(y, "".join(t for x, t in r if 33 < x < 55)) for y, r in R.items() if 390 < y < 556]
    texts = [(y, t) for y, t in texts if t and abs(grid + 3.755 - y).min() < .5]
    depth = line([grid[abs(grid + 3.755 - y).argmin()] for y, t in texts], [t for y, t in texts])
    ticks = sorted({round(q[0, 0], 3) for f, s, w, c, q in S if s == "axis" and flat(q, 0) and 668 < q[:, 1].max() < 674 and abs(q[0, 1] - q[1, 1]) < 40})
    clock = min((y for y in R if any(t == ":" for x, t in R[y])), key=lambda y: abs(y - 684.4))
    hour = line(ticks, re.findall(r"(?:\[69\]|\d){2}:\d0", "".join(t for x, t in R[clock])), clock=True)
    put = lambda q: np.c_[hour(q[:, 0]) * 3600, depth(q[:, 1])]
    trace, clicking, marks = [], [], {"slow": [], "coda": [], "clang": [], "buzz": []}
    for f, s, w, c, q in S:
        mid = (q.min(0) + q.max(0)) / 2
        if q[:, 1].min() < grid[0] - 12 or q[:, 1].max() > 556 or not 58 < mid[0] < right + .5:
            continue
        if f is None and set(c) <= set("ML") and s in ("black", "pink") and len(q) > 1:
            (trace if s == "black" else clicking).append(put(q))
        kind = {"green": "slow", "cyan": "clang", "blue": "buzz"}.get(f) or ("coda" if s == "cyan" and c == "MLLZM" else None)
        if kind:
            marks[kind].append(put(mid[None])[0])
    sonar = sorted({hour(q[0, 0]) * 3600 for f, s, w, c, q in S if w > 15 and s != "pink" and flat(q, 0) and abs(q[0, 1] - q[1, 1]) > 100 and 380 < q[:, 1].min() < 400})
    return dict(trace=trace, clicking=clicking, marks={k: np.array(sorted(map(tuple, v))).reshape(-1, 2) for k, v in marks.items()}, sonar=sonar)
