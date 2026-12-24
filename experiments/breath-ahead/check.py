"""Second program, no shared code: ranks inside each tag, one correlation per tag. And the stay at the surface itself.

Usage: check.py clall.txt S06_DIR S06_NEW_DIR
"""
import csv
import glob
import os
import sys

import numpy as np
import scipy.io
from scipy.stats import rankdata

rng = np.random.default_rng(3)


def partial(x, y, others):
    """rank correlation of x and y with the ranks of the others taken out"""
    M = np.column_stack([np.ones(len(x))] + [rankdata(o) for o in others])
    r = lambda v: rankdata(v) - M @ np.linalg.lstsq(M, rankdata(v), rcond=None)[0]
    a, b = r(x), r(y)
    n = np.sqrt((a @ a) * (b @ b))
    return a @ b / n if n > 1e-9 else np.nan


def verdict(word, rows, k):
    """rows: per tag (rest, next length, next depth, last length, last depth). One value per tag, weight = rests less the parameters"""
    for name, j in (("next length", 1), ("next depth", 2)):
        v = [(partial(t[:, 0], t[:, j], [t[:, 3], t[:, 4]]), len(t) - 4) for t in rows if len(t) >= k]
        r, w = np.array([x for x in v if np.isfinite(x[0])]).T
        m = np.average(r, weights=w)
        flips = np.array([np.average(r * rng.choice([-1, 1], len(r)), weights=w) for _ in range(20000)])
        print(f"{word}, rest with {name}: {len(r)} tags, {int(w.sum()) + 4 * len(r)} rests, mean rank correlation {m:+.3f}, positive on {(r > 0).sum()}, one-sided p {np.mean(flips >= m):.4f}")


clicks = {}
with open(sys.argv[1]) as f:
    next(f)
    for line in csv.reader(f, delimiter=" "):
        if line[3] != "NA":
            clicks.setdefault(line[2], []).append((float(line[1]), float(line[3])))
rows = []
for t, v in clicks.items():
    v.sort()
    hunts, now = [], [v[0]]
    for c in v[1:]:
        if c[0] - now[-1][0] > 480:
            hunts.append(now)
            now = []
        now.append(c)
    hunts.append(now)
    hunts = [h for h in hunts if len(h) > 301]
    if len(hunts) > 2:
        g = [(b[0][0] - a[-1][0], b[-1][0] - b[0][0], max(z for _, z in b), a[-1][0] - a[0][0], max(z for _, z in a)) for a, b in zip(hunts, hunts[1:-1])]
        rows.append(np.array([x for x in g if 480 < x[0] < 1800]).reshape(-1, 5))
verdict("clicks", rows, 6)
# depth records: a dive goes below 200 m, the stay is the time above 10 m between two dives
rows = []
for f in sorted(sum((glob.glob(os.path.join(d, "sw*prh*.mat")) for d in sys.argv[2:4]), [])):
    m = scipy.io.loadmat(f, variable_names=["p", "fs"])
    z = np.nan_to_num(m["p"].ravel())[::int(float(m["fs"].squeeze()))]
    top = np.r_[False, z < 10, False]
    e = np.flatnonzero(np.diff(top.astype(int)))
    a, b = e[::2], e[1::2]  # stays above 10 m
    dives = [(b[i], a[i + 1], z[b[i]:a[i + 1]].max()) for i in range(len(a) - 1)]
    big = [d for d in dives if d[2] > 200]
    g = []
    for x, y in zip(big, big[1:]):
        shallow = max([d[2] for d in dives if x[1] <= d[0] < y[0]] + [0])
        if y[0] - x[1] < 1800 and shallow < 40:
            g.append((y[0] - x[1], y[1] - y[0], y[2], x[1] - x[0], x[2]))
    rows.append(np.array(g).reshape(-1, 5))
print("stays at the surface: " + f"{sum(map(len, rows))} on {len(rows)} tags, median {np.median(np.concatenate(rows)[:, 0]) / 60:.1f} min")
verdict("depth records", rows, 6)
