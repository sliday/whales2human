"""The lead of T-1229 on whales of another sea: does a hunt end sooner once the hunt of a companion that began 3 to 15 min apart is over?

stop_other_sea.py ../company-below/dives.csv --plan   counts and power on dealt-out hunts, never the true order
stop_other_sea.py ../company-below/dives.csv          the planned score and checks
The dives: 252 of #1540, from Irvine et al. 2019, CC0. Rules: plan.md
"""
import csv
import hashlib
import sys
from datetime import datetime
from itertools import permutations

import numpy as np

SHA256 = "96cf13738d9c4f12a9cca1f8a99567c7c50b9f6eb29dee6333d27f4cc51f4291"
DOWN, UP, YOUNG = 2.9, 5.0, 5.0            # min: surface to first click, last click to surface, youngest hunt that counts (as in T-1642)
NEAR, FAR = 3.0, 15.0                      # min between the starts of the two hunts: the lead
TAGGED = datetime.fromisoformat("2007-03-27T18:50:00+00:00").timestamp()
FROM, FOURTH = 6, 14                       # hours after the last tagging: start of the score, and how long 4405843 stayed near
DRAWS = 9999


def load(path):
    raw = open(path, "rb").read().replace(b"\r", b"")
    assert hashlib.sha256(raw).hexdigest() == SHA256, "another table"
    out = {}
    for r in csv.DictReader(raw.decode().splitlines()):
        a, b = ((datetime.fromisoformat(r[k].replace("Z", "+00:00")).timestamp() - TAGGED) / 60 for k in ("start_utc", "end_utc"))
        out.setdefault(r["whale"], []).append((a, b))
    return {k: np.array(sorted(v)) for k, v in out.items()}


class Group:
    def __init__(self, dives, first=FROM, last=99, near=NEAR, far=FAR, down=DOWN, up=UP, back=0.0, order=0, apart=0.0):
        """back: count from so many minutes before the companion's end. order: +1 only listeners that began later, -1 earlier.
        apart: leave out hunts that end within so many minutes of the companion's."""
        self.near, self.far, self.back, self.order, self.apart = near, far, back, order, apart
        self.start, self.length = {}, {}
        for w, d in dives.items():
            stop = min(last, FOURTH) if w == "4405843" else last
            d = d[(d[:, 0] >= 60 * first) & (d[:, 0] < 60 * stop)] + [down, -up]
            d = d[d[:, 1] - d[:, 0] >= YOUNG]
            if len(d) > 2:
                self.start[w], self.length[w] = d[:, 0], d[:, 1] - d[:, 0]

    def cases(self, length):
        """minutes the listener's hunt goes on past the companion's end, less the mean of its own other hunts that got as old"""
        out = []
        for a, b in permutations(self.start, 2):
            gap = self.start[a][:, None] - self.start[b][None]
            i, j = np.nonzero((abs(gap) >= self.near) & (abs(gap) < self.far) & (gap * self.order >= 0))
            end = self.start[b][j] + length[b][j]
            age, x = end - self.back - self.start[a][i], length[a][i]
            ok = (age >= YOUNG) & (x > age) & (abs(self.start[a][i] + x - end) >= self.apart)
            for k in np.flatnonzero(ok):
                other = np.delete(length[a], i[k])
                other = other[other > age[k]]
                if len(other):
                    out.append((x[k] - other.mean(), a, b))
        return out

    def score(self, length):
        c = [c[0] for c in self.cases(length)]
        return np.mean(c) if len(c) >= 3 else np.nan

    def dealt(self, rng, turn=False):
        return {w: np.roll(v, rng.integers(len(v))) if turn else rng.permutation(v) for w, v in self.length.items()}


def test(g, rng, n=DRAWS, turn=False):
    null = np.array([g.score(g.dealt(rng, turn)) for _ in range(n)])
    null, s = null[~np.isnan(null)], g.score(g.length)
    return s, null.mean(), (1 + (null <= s + 1e-9).sum()) / (1 + len(null)), len(g.cases(g.length))


def tell(name, g, rng, n=1999, **how):
    s, chance, p, k = test(g, rng, n, **how)
    print(f"  {name:46s} {k:3d} cases  {s:+5.1f} min  chance {chance:+5.1f}  effect {s - chance:+5.1f}  p {p:.4f}", flush=True)
    return p


def power(g, rng, share, worlds=400):
    """of the listeners still hunting at the companion's end, this share stops within three minutes of it"""
    null = np.array([g.score(g.dealt(rng)) for _ in range(1999)])
    hit, effect = 0, []
    for _ in range(worlds):
        L = g.dealt(rng)
        new = {w: v.copy() for w, v in L.items()}
        for a, b in permutations(g.start, 2):
            for j, t in enumerate(g.start[b]):
                for i in np.flatnonzero((abs(g.start[a] - t) >= g.near) & (abs(g.start[a] - t) < g.far)):
                    age = t + L[b][j] - g.start[a][i]
                    if YOUNG <= age < L[a][i] and rng.random() < share:
                        new[a][i] = min(new[a][i], age + rng.uniform(0, 3))
        s = g.score(new)
        effect.append(s - np.nanmean(null))
        hit += (1 + (null <= s + 1e-9).sum()) / 2000 <= .05
    return hit / worlds, np.nanmean(effect)


def main():
    d, rng = load(sys.argv[1]), np.random.default_rng(29)
    if "--plan" in sys.argv:
        for first in (0, 6, 12):
            g = Group(d, first)
            print(f"from hour {first}: hunts", {w: (len(v), round(float(np.median(v)), 1), round(float(v.std()), 1)) for w, v in g.length.items()},
                  "cases by chance %.1f" % np.mean([len(g.cases(g.dealt(rng))) for _ in range(200)]))
        g = Group(d)
        for q in (0, .1, .2, .3, .5):
            h, e = power(g, rng, q)
            print(f"   {q:.0%} of listeners stop within 3 min: effect {e:+.1f} min, found in {h:.0%}", flush=True)
        return
    g = Group(d)
    p = tell("PLANNED begun 3 to 15 min apart", g, rng, DRAWS)
    print("  ->", "repeated" if p <= .05 else "not repeated")
    print("planned controls")
    tell("under 3 min apart", Group(d, near=0, far=3), rng)
    tell("15 to 60 min apart", Group(d, near=15, far=60), rng)
    tell("any start", Group(d, near=0, far=600), rng)
    tell("counted from 10 min before the end", Group(d, back=10), rng)
    tell("without hunts ending within 2 min of each other", Group(d, apart=2), rng)
    print("planned checks")
    tell("own hunts rotated, not dealt", g, rng, turn=True)
    tell("listener began later", Group(d, order=1), rng)
    tell("listener began earlier", Group(d, order=-1), rng)
    for first in (0, 3, 12, 24):
        tell(f"from hour {first}", Group(d, first), rng)
    for near, far in ((1, 15), (5, 15), (3, 10), (3, 20)):
        tell(f"begun {near} to {far} min apart", Group(d, near=near, far=far), rng)
    for w in d:
        tell("without " + w, Group({k: v for k, v in d.items() if k != w}), rng)


if __name__ == "__main__":
    main()
