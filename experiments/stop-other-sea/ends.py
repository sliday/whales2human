"""Does the real end of the companion's hunt matter in this score, beyond when hunts began and how long the listener's own were?
@Shalimov04 found in #2509 that it does not in #2501. Here the listeners keep their real hunts, and only the companions' lengths change places.

ends.py dives.csv        half a minute on six cores. No plan, written after the score.
Until 24 December "fits" allowed a dealt hunt the whole time to the next first click. As in feasible.py it must now leave room for the way
up and the way down, and the hunts are swapped long enough that more swaps change nothing (review of #2477)."""
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations

import numpy as np

import stop_other_sea as s

GROUPS = (("begun 3 to 15 min apart", {}), ("any start", {"near": 0, "far": 600}))
RULES = (("whole record", None, False), ("fits before its next dive", None, True), ("fits, swapped within 6 hours", 6, True))
SWAPS = (8, 60, 200)  # tried swaps for each hunt between two deals


def score(g, ends):
    """the planned score with the companion's hunts ending as in `ends`"""
    out = []
    for a, b in permutations(g.start, 2):
        own, gap = g.length[a], g.start[a][:, None] - g.start[b][None]
        i, j = np.nonzero((abs(gap) >= g.near) & (abs(gap) < g.far))
        age, x = g.start[b][j] + ends[b][j] - g.start[a][i], own[i]
        for k in np.flatnonzero((age >= s.YOUNG) & (x > age)):
            other = np.delete(own, i[k])
            other = other[other > age[k]]
            if len(other):
                out.append(x[k] - other.mean())
    return np.mean(out), len(out)


def deals(g, w, hours, fit, swaps, n, rng):
    """n times the lengths of whale w, swapped two at a time between hunts begun at most `hours` apart; if fit, a hunt must end in time for
    the way up and down before the next one. One chain that never goes back to the real order, started with 1,000 swaps a hunt."""
    v, t = g.length[w].tolist(), g.start[w]
    m = len(v)
    room = np.maximum(np.r_[np.diff(t) - s.DOWN - s.UP, np.inf], v).tolist() if fit else [np.inf] * m
    near = (np.ones((m, m), bool) if hours is None else abs(t[:, None] - t[None]) <= 60 * hours).tolist()
    for k in range(n + 1):
        for x, y in rng.integers(m, size=((swaps if k else 1000) * m, 2)).tolist():
            if near[x][y] and v[x] <= room[y] and v[y] <= room[x]:
                v[x], v[y] = v[y], v[x]
        if k:
            yield np.array(v)


def row(job):
    path, how, hours, fit, swaps, n = job
    g, rng = s.Group(s.load(path), **how), np.random.default_rng(2477)
    chains = {w: deals(g, w, hours, fit, swaps, n, rng) for w in g.length}
    null = np.array([score(g, {w: next(c) for w, c in chains.items()}) for _ in range(n)])
    return null, score(g, g.length)[0]


def main():
    d = s.load(sys.argv[1])
    jobs = [(sys.argv[1], how, hours, fit, swaps, 1999) for _, how in GROUPS for _, hours, fit in RULES for swaps in SWAPS]
    with ProcessPoolExecutor(6) as pool:
        done = iter(list(pool.map(row, jobs)))
    for name, how in GROUPS:
        g = s.Group(d, **how)
        real, n = score(g, g.length)
        assert np.isclose(real, g.score(g.length))
        print(f"{name}: {real:+.2f} min, {n} cases")
        for label, _, _ in RULES:
            for swaps in SWAPS:
                null, _ = next(done)
                lo, hi = np.quantile(null[:, 0], [.025, .975])
                print(f"  companion's ends dealt, {label:29s} {swaps:3d} swaps a hunt  {null[:, 0].mean():+.2f} ({lo:+.2f} to {hi:+.2f}), "
                      f"{null[:, 1].mean():.0f} cases, p {(1 + (null[:, 0] <= real + 1e-9).sum()) / 2000:.4f}")


if __name__ == "__main__":
    main()
