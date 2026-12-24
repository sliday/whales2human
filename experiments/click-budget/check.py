"""Second program, no shared code: hunts in a row. Usage: check.py clall.txt

Two hunts in a row of one tag whose greatest depths differ by less than 100 m: change in length against change in gap (mean time a click, pauses
above 4 s left out). Median slope through the pairs (Theil and Sen) over all tags, whole tags drawn anew.
"""
import csv
import sys

import numpy as np

rng = np.random.default_rng(3)
data = {}
with open(sys.argv[1]) as f:
    next(f)
    for x in csv.reader(f, delimiter=" "):
        if x[3] != "NA":
            data.setdefault(x[2], []).append((float(x[1]), float(x[3])))
P = {}
for tag, v in data.items():
    t, z = np.array(sorted(v)).T
    g = np.diff(t)
    e = np.concatenate([[0], np.flatnonzero(g > 300) + 1, [len(t)]])
    h = []
    for a, b in list(zip(e, e[1:]))[1:-1]:
        k = g[a:b - 1]
        k = k[(k > .1) & (k < 4)]
        h.append((np.log(t[b - 1] - t[a]), np.log(k.mean()), z[a:b].max()) if b - a > 600 and z[a:b].max() > 200 else None)
    for a, b in zip(h, h[1:]):
        if a and b and abs(a[2] - b[2]) < 100:
            P.setdefault(tag, []).append((b[1] - a[1], b[0] - a[0]))
A = {t: np.array(v) for t, v in P.items()}


def ts(x):
    k = np.abs(x[:, 0]) > .02
    s, w = x[k, 1] / x[k, 0], np.abs(x[k, 0])
    o = np.argsort(s)
    c = np.cumsum(w[o])
    return s[o][np.searchsorted(c, c[-1] / 2)]  # weighted median of the slopes


names = list(A)
b = [ts(np.concatenate([A[names[i]] for i in rng.integers(len(names), size=len(names))])) for _ in range(3000)]
x = np.concatenate(list(A.values()))
print(f"{len(x)} pairs of hunts in a row on {len(A)} tags, slope {ts(x):+.2f} (95% {np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f}); 0 = by time, 1 = by count")
