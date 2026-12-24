"""After the score: how often would a habit give a score as low as the one found?      python3 limit.py test.csv.gz planted.csv"""
import csv
import sys

import numpy as np

import step as S

d = S.load(sys.argv[1])
lost = np.array([[float(r["behind"]), float(r["off"])] for r in csv.DictReader(open(sys.argv[2]))])
rng, n = np.random.default_rng(5), len(d["left"])
seen = S.excess(d, *S.pairs(d))
print(f"  found {seen[0]:+.1f}, upper end {seen[1][1]:+.1f}")
for habit in (0, 0.05, 0.1, 0.15):
    out = []
    for k in range(400):
        # followers are laid beside whales of the test itself, whole days drawn anew, so that crowded days keep their weight
        u, w = np.unique(d["day"], return_inverse=True)
        f = np.flatnonzero(rng.random(n) < habit)
        z = lost[rng.integers(len(lost), size=len(f))]
        f, z = f[np.isfinite(z[:, 1])], z[np.isfinite(z[:, 1])]
        new = {a: np.r_[v, v[f]] for a, v in d.items()}
        new["left"][n:] += z.sum(1)
        new["bearing"][n:] += rng.uniform(30, 330, len(f))
        i, j = S.pairs(new)
        g, c = abs(new["left"][i] - new["left"][j]) / 60, S.chance(new)
        kk = np.searchsorted(u, new["day"])
        a, b = (np.bincount(kk[i][m], minlength=len(u)) for m in (g < S.NEAR, (g >= S.NEAR) & (g < S.FAR)))
        m, r = np.bincount(kk, minlength=len(u)), rng.integers(len(u), size=len(u))
        out.append(100 * (a[r].sum() - c * b[r].sum()) / m[r].sum())
    out = np.array(out)
    if habit == 0:
        base = out.mean()
    print(f"  followers added to {habit:4.0%} of the whales: score moves by {out.mean() - base:+.1f}, runs differ by {out.std():.1f}. If nobody follows now, a score of {seen[0]:+.1f} or lower comes in {np.mean(out - base <= seen[0]):.1%}")
