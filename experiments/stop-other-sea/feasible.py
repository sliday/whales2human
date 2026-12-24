"""A stricter chance, after #2405 by @NikitaZhidkov: no dealt hunt may outlast the whale's own next start. After the score.
feasible.py ../company-below/dives.csv

Hunts of one whale change places two at a time, only if both still end before the next hunt begins (and, if asked, began within so many hours)."""
import sys

import numpy as np

import stop_other_sea as s

d, rng = s.load(sys.argv[1]), np.random.default_rng(37)


def room(g, w, rest):
    """longest hunt that fits at each start: to the next start of the same whale, less a rest of so many minutes and the two trips"""
    return np.r_[np.diff(g.start[w]) - s.DOWN - s.UP - rest, np.inf]


def worlds(g, n, rest=0.0, hours=None, burn=40, thin=6):
    now, out = {w: v.copy() for w, v in g.length.items()}, []
    space = {w: np.maximum(room(g, w, rest), g.length[w]) for w in now}
    for step in range(burn + n * thin):
        for w, v in now.items():
            t = g.start[w] / 60
            for _ in range(len(v)):
                i, j = rng.integers(len(v), size=2)
                if v[i] <= space[w][j] and v[j] <= space[w][i] and (hours is None or abs(t[i] - t[j]) <= hours):
                    v[i], v[j] = v[j], v[i]
        if step >= burn and (step - burn) % thin == 0:
            out.append({w: v.copy() for w, v in now.items()})
    return out


print("share of plainly dealt hunts that outlast the next start:",
      {w: f"{np.mean([(rng.permutation(v) > room(g0, w, 0)).mean() for _ in range(500)]):.0%}" for g0 in [s.Group(d)] for w, v in g0.length.items()})
for name, how in (("PLANNED 3 to 15 min apart", {}), ("not ending within 2 min", dict(apart=2)), ("under 3 min apart", dict(near=0, far=3)),
                  ("any start", dict(near=0, far=600)), ("any start, not ending within 2 min", dict(near=0, far=600, apart=2)),
                  ("any start, listener later", dict(near=0, far=600, order=1))):
    g = s.Group(d, **how)
    real = g.score(g.length)
    for label, more in (("fits", {}), ("fits, 5 min rest", dict(rest=5.0)), ("fits, within 6 h", dict(hours=6))):
        null = np.array([g.score(x) for x in worlds(g, 1999, **more)])
        print(f"  {name:36s} {label:18s} {real:+.2f}  chance {np.nanmean(null):+.2f}  effect {real - np.nanmean(null):+.2f}  p {(1 + (null <= real + 1e-9).sum()) / 2000:.4f}", flush=True)
