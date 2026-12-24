"""Trying to break the repeat, chosen after the score.   attack.py ../company-below/dives.csv"""
import sys
from itertools import permutations

import numpy as np

import stop_other_sea as s

d, rng = s.load(sys.argv[1]), np.random.default_rng(31)
g = s.Group(d)


def p_of(score, draw, n=1999):
    null = np.array([score(draw()) for _ in range(n)])
    real = score(g.length)
    return f"{real:+5.2f} chance {np.nanmean(null):+5.2f} effect {real - np.nanmean(null):+5.2f} p {(1 + (null <= real + 1e-9).sum()) / (1 + n):.4f}"


def near_deal(hours):
    """hunts change places only with others of the same whale that began within the same stretch of the record"""
    shift, out = rng.uniform(0, hours), {}
    for w, v in g.length.items():
        block = np.floor(g.start[w] / 60 / hours + shift / hours).astype(int)
        out[w] = v.copy()
        for b in np.unique(block):
            k = np.flatnonzero(block == b)
            out[w][k] = v[rng.permutation(k)]
    return out


print("hunts change places only within the same stretch, so slow changes of hunt length stay")
for h in (24, 12, 6, 4, 3):
    print(f"  {h:2d} h  {p_of(g.score, lambda: near_deal(h))}", flush=True)

print("whole records slid against each other, order of each whale's hunts and rests kept")
for most in (40, 120, 360):
    null = []
    while len(null) < 1999:
        q = s.Group.__new__(s.Group)
        q.__dict__.update(g.__dict__)
        q.start = {w: v + rng.uniform(-most, most) for w, v in g.start.items()}
        v = q.score(g.length)
        if v == v:
            null.append(v)
    null, real = np.array(null), g.score(g.length)
    print(f"  up to {most} min: {real:+.2f}, chance {null.mean():+.2f}, p {(1 + (null <= real).sum()) / 2000:.4f}")

print("ends of the listener's hunt by minutes from the companion's end: seen, expected from its own hunts (dealt 1,999 times), p more")


def bins(length, order, edges):
    n = np.zeros(len(edges) - 1)
    for a, b in permutations(g.start, 2):
        gap = g.start[a][:, None] - g.start[b][None]
        i, j = np.nonzero((abs(gap) >= g.near) & (abs(gap) < g.far) & (gap * order >= 0))
        n += np.histogram(g.start[a][i] + length[a][i] - g.start[b][j] - length[b][j], edges)[0]
    return n


edges = np.array([-20, -15, -10, -5, -2, 0, 2, 5, 10, 15, 20])
for order, name in ((1, "listener began 3 to 15 min later (the mirror image is the earlier one)"),):
    real, null = bins(g.length, order, edges), np.array([bins(g.dealt(rng), order, edges) for _ in range(1999)])
    print(" ", name)
    for k in range(len(real)):
        print(f"    {edges[k]:+3d} to {edges[k + 1]:+3d}: {real[k]:3.0f} against {null[:, k].mean():5.1f}  p {(1 + (null[:, k] >= real[k]).sum()) / 2000:.3f}")

print("do hunts under way together have like lengths? correlation over pairs of hunts begun 3 to 15 min apart, each length less its whale's mean")


def like(length):
    x, y = [], []
    for a, b in permutations(sorted(g.start), 2):
        if a < b:
            gap = abs(g.start[a][:, None] - g.start[b][None])
            i, j = np.nonzero((gap >= g.near) & (gap < g.far))
            x.extend(length[a][i] - length[a].mean()), y.extend(length[b][j] - length[b].mean())
    return np.corrcoef(x, y)[0, 1]


real, null = like(g.length), np.array([like(g.dealt(rng)) for _ in range(1999)])
print(f"  r {real:+.2f}, chance {null.mean():+.2f}, two-sided p {(1 + (abs(null) >= abs(real)).sum()) / 2000:.4f}")
for h in (12, 6):
    null = np.array([like(near_deal(h)) for _ in range(1999)])
    print(f"  the same within {h} h: chance {null.mean():+.2f}, p {(1 + (null >= real).sum()) / 2000:.4f}")

print("leaving out near ends")
for m in (1, 3, 5):
    q = s.Group(d, apart=m)
    s.tell(f"without hunts ending within {m} min of each other", q, rng)
c = g.cases(g.length)
print("pairs, listener first:", {f"{a}<{b}": (sum(x[1:] == (a, b) for x in c), round(float(np.mean([x[0] for x in c if x[1:] == (a, b)])), 1)) for a, b in sorted({x[1:] for x in c})})
v = np.array([x[0] for x in c])
print(f"{(v < 0).sum()} of {len(v)} listeners stopped sooner than their other hunts, median {np.median(v):+.1f} min; without the five most negative {np.sort(v)[5:].mean():+.2f}")
print("dives with other limits for the youngest hunt")
for y in (3, 8, 10):
    s.YOUNG = y
    s.tell(f"at least {y} min old", s.Group(d), rng)
