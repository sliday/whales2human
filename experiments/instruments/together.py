"""Two rows of one recording were called "surely two whales" in after.py and again.py. A whale that falls silent and starts again gives two rows.
Here the same likeness with pairs heard at the same time for two minutes, the rule of ../adeon/far.py. After review of #2150, no vote.

    python3 together.py PACE.csv COURSE.csv ../adeon/far-*.csv.gz"""
import csv
import gzip
import sys

import numpy as np

import forecast as f

span = {}
for path in sys.argv[3:]:
    for r in csv.DictReader(gzip.open(path, "rt")):
        if r["tilt"] == "0":
            k, s = (r["recording"], int(r["whale"])), float(r["second"])
            a, b = span.get(k, (s, s))
            span[k] = min(a, s), max(b, s)
for what, path in zip(("course", "pace"), (sys.argv[2], sys.argv[1])):
    D = f.read(path)
    y = D["z"].copy() if what == "course" else np.log(D["pace"])
    for s in set(D["season"]):
        m = D["season"] == s
        y[m] = (y[m] - (0 if what == "course" else y[m].mean())) / y[m].std()
    whales = list(csv.DictReader(open(path)))
    a, b = np.array([span[r["recording"], int(r["whale"])] for r in whales]).T
    n, week = np.arange(len(y)), (D["hour"] // 168).astype(int) * 10 + np.unique(D["season"], return_inverse=True)[1]
    apart = abs((D["bearing"][:, None] - D["bearing"] + 180) % 360 - 180)
    c = np.cos(np.radians(apart)) if what == "course" else np.ones(apart.shape)
    one = (D["recording"][:, None] == D["recording"]) & (n[:, None] > n)
    common = np.minimum(b[:, None], b) - np.maximum(a[:, None], a)
    for lo, hi in ((15, 181), (12, 30), (30, 60), (60, 181)):
        for name, k in (("as published", common > -1e9), ("heard together for two minutes", common >= 120), ("never heard together", common <= 0)):
            i, j = np.nonzero(one & k & (apart >= lo) & (apart < hi))
            u, g = np.unique(week[i], return_inverse=True)
            if len(u) < 5:
                print(f"{what:7s} {lo:3d} to {min(hi, 180):3d} degrees, {name:31s} {len(i)} pairs, {len(u)} weeks, too few")
                continue
            w = 1 / np.sqrt(np.bincount(g))
            p, q = w * np.bincount(g, y[i] * y[j] * c[i, j]), w * np.bincount(g, c[i, j] ** 2)
            r = np.random.default_rng(0).integers(len(u), size=(f.REPS, len(u)))
            x = np.percentile(p[r].sum(1) / q[r].sum(1), [2.5, 97.5])
            print(f"{what:7s} {lo:3d} to {min(hi, 180):3d} degrees, {name:31s} {p.sum() / q.sum():+.2f} ({x[0]:+.2f} to {x[1]:+.2f})  {len(i)} pairs, {len(u)} weeks")
