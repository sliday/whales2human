"""Figure V.2 of Oliveira's thesis, page 106 of the PDF: the depth curve and the slow-click circles of six whales.

pdftocairo -svg -f 106 -l 106 thesis.pdf p106.svg"""
import re

import numpy as np

from tables import shift

# Scale and offset of a panel in the drawing: whale, metres and hours between two ticks. The depth labels of sw10_149a
# (600 to 1200 m) do not fit the public depths of that tag. Steps of 500 m as in the other panels do.
PANELS = {(0.190161, 373.414309): ("sw05_196a", 500, 5), (0.189949, 373.414309): ("sw05_199a", 500, 5),
          (0.190207, 522.294252): ("sw05_199b", 500, 2), (0.190205, 522.294252): ("sw05_199c", 500, 5),
          (0.190461, 671.184183): ("sw10_147a", 500, 5), (0.190464, 671.184183): ("sw10_149a", 500, 5)}
GREY, RED = 'stroke="rgb(50.19', 'stroke="rgb(84.69'


def read(svg):
    """Seconds from the start of the time axis and metres."""
    raw = {n: dict(axis=[], line=[], slow=[]) for n, m, h in PANELS.values()}
    for p in re.findall(r"<path[^>]*>", open(svg).read()):
        tr = re.search(r'transform="matrix\(([^)]*)\)"', p)
        if not tr:
            continue
        a = [float(x) for x in tr.group(1).split(",")]
        key = next((k for k in PANELS if abs(k[0] - a[0]) < 2e-7 and abs(k[1] - a[5]) < 1e-3), None)
        if key is None:
            continue
        o, d = raw[PANELS[key][0]], re.search(r' d="([^"]*)"', p).group(1)
        q = np.array(re.findall(r"(-?[\d.]+) (-?[\d.]+)", d), float)
        thin = 'stroke-width="0.14"' in p
        if 'stroke="rgb(0%, 0%, 0%)"' in p and thin:
            o["axis"].append(q)
        elif GREY in p:
            o["line"].append(q)
        elif RED in p and thin and "C" in d:
            o["slow"].append((q.min(0) + q.max(0)) / 2)
    out = {}
    for n, m, h in PANELS.values():
        o, ends = raw[n], [q for q in raw[n]["axis"] if len(q) == 2]
        lo = np.concatenate(ends).min(0)
        x = sorted({q[0, 0] for q in ends if q[0, 0] == q[1, 0] and abs(q[0, 1] - q[1, 1]) < 20 and abs(q[0, 1] - lo[1]) < 2})
        y = sorted({q[0, 1] for q in ends if q[0, 1] == q[1, 1] and abs(q[0, 0] - q[1, 0]) < 20 and abs(q[0, 0] - lo[0]) < 2})
        y = y[:-1] if y[-1] - y[-2] < 50 else y              # the frame just above the zero tick
        sec, met = h * 3600 * (len(x) - 1) / (x[-1] - x[0]), m * (len(y) - 1) / (y[-1] - y[0])
        real = lambda q: np.c_[(q[:, 0] - x[0]) * sec, (y[-1] - q[:, 1]) * met]
        out[n] = dict(line=[real(q) for q in o["line"]], slow=real(np.array(o["slow"])), column=sec, row=met, ticks=(x, y))
    return out


def settle(T, x, y, column):
    """The second within one column of the circle at which the depth of the table, straight between rows, fits the circle best."""
    out = []
    for a, b in zip(x, y):
        s = np.arange(a - column, a + column + 1, 2.)
        s = s[(s >= T["t"][0]) & (s <= T["t"][-1] + 59)]
        if len(s):
            off = abs(np.interp(s, T["t"], T["z"]) - b)
            if off.min() <= 15:
                out.append(s[(off + .02 * abs(s - a)).argmin()])
    return np.sort(out)


def tag(o, T, fit=True):
    """The table of a whale with its slow clicks, and what the reading can tell without them. Without a fit a circle stays at its middle."""
    L = np.concatenate(o["line"])
    L = L[np.argsort(L[:, 0], kind="stable")]
    off, d = shift(T, L[:, 0], L[:, 1], 0, 300, 5)
    slow = settle(T, o["slow"][:, 0] - d, o["slow"][:, 1], o["column"]) if fit else np.sort(o["slow"][:, 0] - d)
    last = L[-1, 0] - d
    return dict(T, slow=slow, heard=T["heard"] & (T["t"] + 60 <= last)), dict(difference=off, shift=d, circles=len(o["slow"]), used=len(slow), column=o["column"], row=o["row"])
