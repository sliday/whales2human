"""After the scores: is it only that a whale with long calls begins? Usage: same_whale.py S19A.csv

The first call of an exchange against the later calls of the same role in the same exchange, 3 of them or more. The first calls of the other
roles, when they join, against their own later calls stand beside it.
"""
import collections
import csv
import itertools
import sys

import numpy as np

rng = np.random.default_rng(1)
C = collections.defaultdict(list)
with open(sys.argv[1]) as f:
    r = csv.reader(f)
    h = next(r)
    n, w = h.index("nClicks"), h.index("Whale")
    for x in r:
        if x[4] in ("1.0", "0.0") and not (x[0] == "sw106a" and float(x[1]) > 30625):  # the tag came off there, T-298
            C[x[0][2:].lstrip("0")].append((float(x[1]), x[w], int(float(x[n]))))
begin, join = [], []
for t, c in C.items():
    c.sort()
    cut = [0, *(np.flatnonzero(np.diff([x[0] for x in c]) > 60) + 1), len(c)]
    for a, b in zip(cut, cut[1:]):
        who = collections.defaultdict(list)
        for x in c[a:b]:
            who[x[1]].append(x[2])
        for k, v in who.items():
            if len(v) >= 4:
                (begin if k == c[a][1] else join).append((t[:-1], np.array(v, float)))
for word, E in (("the whale that begins", begin), ("a whale that joins", join)):
    d, z, day = [], [], collections.defaultdict(list)
    for i, (t, v) in enumerate(E):
        f = lambda s: s - (v.sum() - s) / (len(v) - 1)
        d.append(f(v[0]))
        z.append(f(rng.choice(v, 5000)))
        day[t].append(i)
    d, z = np.array(d), np.array(z)
    m = np.array([d[k].mean() for k in day.values()])
    u = np.array([z[k].mean(0) for k in day.values()]).mean(0)
    s = np.array(list(itertools.product((1, -1), repeat=len(m)))) @ m
    b = [m[rng.integers(len(m), size=len(m))].mean() for _ in range(4000)]
    print(f"{word}, first call against its own later ones: {len(d)} cases on {len(m)} dates, {m.mean():+.2f} clicks (95% over dates {np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f}), above zero on {(m > 0).sum()}; one-sided p {(1 + (u >= m.mean() - 1e-12).sum()) / 5001:.4f} with calls dealt anew, {np.mean(s >= m.sum() - 1e-12):.4f} by sign flips over dates; mean over cases {d.mean():+.2f}")
