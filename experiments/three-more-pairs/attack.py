"""Trying to break it, all after the score. attack.py clall.txt S06"""
import sys
from itertools import permutations, product

import numpy as np

import three_more_pairs as t

H, _ = t.hunts(*sys.argv[1:3])
g = t.Pairs(H)
rng = np.random.default_rng(3)
print("each case: listener, start after the companion's (min), age when it fell silent, went on for, own other hunts that got as old | companion's hunt against its own others")
for a, b in permutations(g.start, 2):
    if a[:8] == b[:8]:
        for i, j in product(range(len(g.start[a])), range(len(g.start[b]))):
            gap = g.start[a][i] - g.start[b][j]
            age, x = g.start[b][j] + g.length[b][j] - g.start[a][i], g.length[a][i]
            if t.NEAR <= abs(gap) < t.FAR and t.YOUNG <= age < x:
                other = np.delete(g.length[a], i)
                other = other[other > age]
                print(f"  {a[2:]} hunt {i + 1} of {len(g.start[a])}: {gap:+.1f}, {age:.1f}, {x - age:.1f}, {np.sort(other).round(1).tolist()} | {g.length[b][j] - np.delete(g.length[b], j).mean():+.1f}")


def exact(g):
    """every order of every listener's and companion's hunts that fits, date by date, joined by sums over cases"""
    dates = sorted({k[:8] for k in g.start})
    total = {(0.0, 0): 1}
    for d in dates:
        w = [k for k in g.start if k[:8] == d]
        q = t.Pairs({k: g.H[k] for k in w})
        orders = []
        for k in w:
            L = q.length[k]
            room = np.maximum(np.r_[np.diff(q.start[k]) - q.rest, np.inf], L)
            orders.append([p for p in permutations(L) if (np.array(p) <= room + 1e-9).all()])
        here = {}
        if len(orders[0]) * len(orders[1]) > 60000:                          # only the lengths that can matter: hunts in the band, all values of the others as a set
            for _ in range(60000):
                c = [v[0] for v in q.cases(q.dealt(rng))]
                here[round(sum(c), 6), len(c)] = here.get((round(sum(c), 6), len(c)), 0) + 1
        else:
            for x, y in product(*orders):
                c = [v[0] for v in q.cases({w[0]: np.array(x), w[1]: np.array(y)})]
                here[round(sum(c), 6), len(c)] = here.get((round(sum(c), 6), len(c)), 0) + 1
        print(f"  {d}: {len(orders[0])} by {len(orders[1])} orders that fit")
        yield here


real = g.score(g.length)
parts = [(np.array([k[0] for k in h]), np.array([k[1] for k in h]), np.array(list(h.values()), float)) for h in exact(g)]
draw = [(s[i], n[i]) for s, n, c in parts for i in [rng.choice(len(s), 400000, p=c / c.sum())]]
S, N = sum(d[0] for d in draw), sum(d[1] for d in draw)
print(f"p from the orders of each date, 400,000 draws: {(S[N > 0] / N[N > 0] <= real + 1e-9).mean():.4f}")
print("other choices")
for name, value in (("SILENT", 360), ("SILENT", 600), ("DEEP", 100), ("DEEP", 400), ("LAST", 0), ("LAST", 200)):
    keep = getattr(t, name)
    setattr(t, name, value)
    t.tell(f"{name} {value}", t.Pairs(t.hunts(*sys.argv[1:3])[0]), rng)
    setattr(t, name, keep)
for near, far in ((0, 3), (1, 15), (2, 15), (5, 15), (3, 10), (3, 20), (3, 30), (15, 30)):
    if len(t.Pairs(H, near=near, far=far).cases(g.length)):
        t.tell(f"{near} to {far} min apart", t.Pairs(H, near=near, far=far), rng)
    else:
        print(f"  {near} to {far} min apart: no case")
