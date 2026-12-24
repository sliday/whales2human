"""How the hunts of near whales end around each other, chosen after the score.   shape.py ../company-below/dives.csv

Chance here: hunts change places only within stretches of 6 h (attack.py, far.py show why)."""
import sys
from itertools import combinations

import numpy as np

import stop_other_sea as s

d, rng = s.load(sys.argv[1]), np.random.default_rng(35)
ANY = dict(near=0, far=600)


def deal(g, hours=6):
    shift, out = rng.uniform(0, 1), {}
    for w, v in g.length.items():
        block, out[w] = np.floor(g.start[w] / 60 / hours + shift).astype(int), v.copy()
        for b in np.unique(block):
            k = np.flatnonzero(block == b)
            out[w][k] = v[rng.permutation(k)]
    return out


def tell(name, g, n=1999):
    real, null = g.score(g.length), np.array([g.score(deal(g)) for _ in range(n)])
    print(f"  {name:52s} {len(g.cases(g.length)):3d} cases  effect {real - np.nanmean(null):+.2f} min  p {(1 + (null <= real + 1e-9).sum()) / (1 + n):.4f}", flush=True)


print("listener's hunt after the companion's end, any start")
tell("all", s.Group(d, **ANY))
for m in (1, 2, 3, 5):
    tell(f"without hunts ending within {m} min of each other", s.Group(d, apart=m, **ANY))
for b in (3, 5, 10):
    tell(f"counted from {b} min before the companion's end", s.Group(d, back=b, **ANY))
tell("listener began later", s.Group(d, order=1, **ANY))
tell("listener began earlier", s.Group(d, order=-1, **ANY))
tell("under 3 min apart", s.Group(d, near=0, far=3))
tell("under 3 min apart, not ending within 2", s.Group(d, near=0, far=3, apart=2))
tell("3 to 15 min apart, not ending within 2", s.Group(d, apart=2))
for first, last in ((6, 24), (24, 99)):
    tell(f"hours {first} to {last}", s.Group(d, first, last, **ANY))
for w in d:
    tell("without " + w, s.Group({k: v for k, v in d.items() if k != w}, **ANY))

print("time between the ends of two hunts that overlap, pairs of whales: seen against expected")
g, edges = s.Group(d, **ANY), np.array([0, 1, 2, 3, 5, 8, 12, 20, 60])


def ends(length):
    n = np.zeros(len(edges) - 1)
    for a, b in combinations(g.start, 2):
        u, v = g.start[a][:, None], g.start[b][None]
        x, y = u + length[a][:, None], v + length[b][None]
        n += np.histogram(abs(x - y)[(np.minimum(x, y) > np.maximum(u, v))], edges)[0]
    return n


real, null = ends(g.length), np.array([ends(deal(g)) for _ in range(1999)])
for k in range(len(real)):
    print(f"    {edges[k]:2d} to {edges[k + 1]:2d} min: {real[k]:3.0f} against {null[:, k].mean():5.1f}  p more {(1 + (null[:, k] >= real[k]).sum()) / 2000:.4f}  p fewer {(1 + (null[:, k] <= real[k]).sum()) / 2000:.4f}")
