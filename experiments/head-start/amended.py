"""Corrections of amendment.md: planted effects in coherent made-up worlds, and a forecast from earlier hunts only.

amended.py clall.txt --test   checks that the three faults are gone, prints no result
amended.py clall.txt          corrected planted effects and forecast
"""
import copy
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head_start as hs

WORLDS, RULED, BLOCK = 2000, 400, 100
SHARES = (0, .25, .5, .75, 1)


class World:
    """Starts are real. length[d][i][r] is the length of a run and clicks[d][i][r] the run its clicks come from."""

    def __init__(self, dates):
        self.dates = dates
        self.length = {d: [w.length.copy() for w in D.whales] for d, D in dates.items()}
        self.clicks = {d: [np.arange(len(w.length)) for w in D.whales] for d, D in dates.items()}

    def deal(self, rng):
        for d, D in self.dates.items():
            for i, w in enumerate(D.whales):
                at = np.flatnonzero(w.hunt)
                order = deal(self.length[d][i][at], w.room[at], rng)
                self.length[d][i][at] = self.length[d][i][at][order]
                self.clicks[d][i][at] = self.clicks[d][i][at][order]
        return self

    def silent_for(self, d, j, r, now):
        """Seconds since the latest click of run r at the moment now."""
        w, since = self.dates[d].whales[j], now - self.dates[d].whales[j].start[r]
        if since >= self.length[d][j][r]:
            return since - self.length[d][j][r]
        own = self.clicks[d][j][r]
        then = w.start[own] + since  # the same moment in the run the clicks come from
        if then >= w.end[own]:
            return 0.0  # a lengthened hunt clicks throughout
        return then - w.t[np.searchsorted(w.t, then, "right") - 1]

    def row(self, d, i, h, shift=None):
        """The plan's row rule: the head start, or None."""
        W, best = self.dates[d].whales, None
        for j, c in enumerate(W):
            if j == i:
                continue
            now = W[i].start[h] - (0 if shift is None else shift[j] - shift[i])
            r = np.searchsorted(c.start, now, "right") - 1
            if r < 0 or not c.seen[r] or c.doubt[r]:
                continue
            lead = now - c.start[r]
            if lead <= hs.LONGEST_LEAD and self.silent_for(d, j, r, now) <= hs.STILL and (best is None or lead < best[0]):
                best = lead, i, h, j, r
        return best

    def rows(self, shift=None):
        out = {}
        for d, D in self.dates.items():
            s = shift[d] if shift else None
            found = [self.row(d, i, h, s) for i, w in enumerate(D.whales) for h in np.flatnonzero(w.hunt)]
            out[d] = [r for r in found if r]
        return out

    def plant(self, share, extend, rng):
        """In the order hunts begin, a share of listeners ends 0 to 300 s after the companion ends in this world."""
        done = []
        for d, D in self.dates.items():
            for s, i, h in sorted((w.start[h], i, h) for i, w in enumerate(D.whales) for h in np.flatnonzero(w.hunt)):
                row = self.row(d, i, h)
                if row and rng.random() < share:
                    _, _, _, j, r = row
                    goal = D.whales[j].start[r] + self.length[d][j][r] + rng.uniform(0, 300) - s
                    if hs.SHORTEST <= goal <= D.whales[i].room[h] and (extend or goal < self.length[d][i][h]):
                        self.length[d][i][h] = goal
                        done.append((d, i, h, j, r))
        return done

    def weights(self):
        return weights({(d, i): self.length[d][i][w.hunt] for d, D in self.dates.items() for i, w in enumerate(D.whales)})


def deal(length, room, rng):
    """hs.deal, returning the order."""
    order = list(range(len(length)))
    length, room = length.tolist(), room.tolist()
    move = [k for k in order if length[k] <= room[k]]
    if len(move) > 1:
        for a, b in rng.integers(0, len(move), (30 * len(move), 2)).tolist():
            a, b = move[a], move[b]
            if length[order[a]] <= room[b] and length[order[b]] <= room[a]:
                order[a], order[b] = order[b], order[a]
    return order


def weights(hunts):
    """hs.weights for {(date, whale): hunt lengths}."""
    ss = {k: ((x - x.mean()) ** 2).sum() if len(x) else 0.0 for k, x in hunts.items()}
    free = {k: max(len(x) - 1, 0) for k, x in hunts.items()}
    pooled = sum(ss.values()) / sum(free.values())
    return {k: pooled * (free[k] + hs.PRIOR) / (ss[k] + hs.PRIOR * pooled) for k in ss}


def moments(rows, length, weight):
    part = np.array([hs.moments(d, v, length[d], weight) for d, v in rows.items()])
    return part[part[:, 1] > 0]


def lowest(part, rng, n=999):
    pick = part[rng.integers(0, len(part), (n, len(part)))].sum(1)
    return np.quantile(pick[:, 0] / pick[:, 1], .025)


def ruled(world, rows, weight, part, low, rng):
    """The frozen rule applied to a made-up world: both comparisons, verdict."""
    b = part[:, 0].sum() / part[:, 1].sum()
    # whales with one row or none add nothing to the slope, so their hunts need no dealing
    used = [(d, i, np.array([r[0] for r in v]), [r[2] for r in v]) for d in rows for i, v in hs.by_whale(rows[d]).items() if len(v) > 1]
    plan = []
    for d, i, x, h in used:
        w = world.dates[d].whales[i]
        at = np.flatnonzero(w.hunt)
        plan.append((world.length[d][i][at], w.room[at], np.searchsorted(at, h), weight[d, i] * (x - x.mean()) / part[:, 1].sum()))

    def dealt():
        return sum(c @ y[deal(y, room, rng)][h] for y, room, h, c in plan)

    def moved():
        while True:
            far = world.rows({d: shifts(len(D.whales), rng) for d, D in world.dates.items()})
            if sum(map(len, far.values())) >= 20:
                return hs.slope(far, world.length, weight)

    both = passes(b, dealt, 199, .05) and passes(b, moved, 99, .10)
    rest = (part[:, 0].sum() - part[:, 0]) / (part[:, 1].sum() - part[:, 1])
    if both and rest.max() < 0:
        return both, "yes"
    return both, "no" if low > hs.HALF else "open"


def passes(b, draw, n, limit):
    """Is (1 + draws at or below b) / (1 + n) at most the limit? Stops as soon as it cannot be."""
    low = 0
    for _ in range(n):
        low += draw() <= b
        if (1 + low) / (1 + n) > limit:
            return False
    return True


def shifts(n, rng):
    while True:
        s = rng.choice([-1, 1], n) * rng.uniform(600, 7200, n)
        s[0] = 0
        gaps = np.abs(s[:, None] - s)[np.triu_indices(n, 1)]
        if ((gaps >= 600) & (gaps <= 7200)).all():
            return s


def block(job):
    """BLOCK made-up worlds of one line. The seed belongs to the block, so the number of processors does not matter."""
    path, line, extend, share, first = job
    rng = np.random.default_rng([2528, line, first])
    if not NEAR:
        clicks = hs.read(path)
        NEAR.update({d: hs.Date(clicks, *v) for d, v in hs.NEAR.items()})
    near = NEAR
    old_rows, old_weight = {d: D.rows() for d, D in near.items()}, hs.weights(near)
    out = []
    for k in range(first, first + BLOCK):
        world = World(near).deal(rng)
        world.plant(share, extend, rng)
        rows, weight = world.rows(), world.weights()
        part = moments(rows, world.length, weight)
        low = lowest(part, rng)
        only_end = end_only(near, old_rows, old_weight, share, extend, rng)
        out.append((part[:, 0].sum() / part[:, 1].sum(), low, sum(map(len, rows.values())), only_end)
                   + (ruled(world, rows, weight, part, low, np.random.default_rng([2528, line, k, 1])) if k < RULED else (None, None)))
    return line, out


NEAR = {}  # kept by each process between blocks


def end_only(near, rows, weight, share, extend, rng):
    """The old planted effect with nothing but the companion's end corrected: old rows, old weights."""
    world = World(near).deal(rng)
    for d, listed in rows.items():
        W = near[d].whales
        for _, i, h, j, r in sorted(listed, key=lambda q: W[q[1]].start[q[2]]):
            if rng.random() < share:
                goal = W[j].start[r] + world.length[d][j][r] + rng.uniform(0, 300) - W[i].start[h]
                if hs.SHORTEST <= goal <= W[i].room[h] and (extend or goal < world.length[d][i][h]):
                    world.length[d][i][h] = goal
    return hs.slope(rows, world.length, weight)


def without(d, near, rows, real):
    """Slope on the other dates, with weights from the other dates."""
    others = {k: v for k, v in rows.items() if k != d}
    return hs.slope(others, real, hs.weights({k: near[k] for k in others}))


def forecasts(d, near, rows, real, fallback):
    """(whale, hunt, true, own history, with the head start) in minutes, from earlier rows of the whale only."""
    b = without(d, near, rows, real)
    others = np.array([(r[0], real[k][r[1]][r[2]]) for k, v in rows.items() if k != d for r in v]).mean(0)
    out = []
    for i, v in hs.by_whale(rows[d]).items():
        v = sorted(v, key=lambda r: near[d].whales[i].start[r[2]])
        x, y = np.array([(r[0], real[d][i][r[2]]) for r in v]).T
        for k, r in enumerate(v):
            if k or fallback:
                mx, my = (x[:k].mean(), y[:k].mean()) if k else others
                out.append((i, r[2], y[k] / 60, my / 60, (my + b * (x[k] - mx)) / 60))
    return out


def forecast(near, rows, real, fallback):
    old, new, gain = [], [], []
    for d in rows:
        got = np.array([f[2:] for f in forecasts(d, near, rows, real, fallback)])
        if len(got):
            one, two = (got[:, 0] - got[:, 1]) ** 2, (got[:, 0] - got[:, 2]) ** 2
            gain.append(one.mean() - two.mean())
            old, new = old + list(one), new + list(two)
    print(f"  own history {np.mean(old):.2f}, with the head start {np.mean(new):.2f}, {len(old)} hunts; "
          f"better on {sum(g > 0 for g in gain)} of {len(gain)} dates, equal-date gain {np.mean(gain):+.2f}")


def test(near, rows, real):
    world = World(near)
    assert {d: [r[1:] for r in v] for d, v in world.rows().items()} == {d: [tuple(r[1:]) for r in v] for d, v in rows.items()}
    assert abs(hs.slope(world.rows(), world.length, world.weights()) - hs.slope(rows, real, hs.weights(near))) < 1e-12
    print("the real world gives the published rows and slope")
    rng, n, late = np.random.default_rng(5), 0, 0
    for k in range(200):
        world = World(near).deal(rng)
        for d, i, h, j, r in world.plant(1, bool(k % 2), rng):
            W = near[d].whales
            after = W[i].start[h] + world.length[d][i][h] - W[j].start[r] - world.length[d][j][r]
            assert -1e-6 <= after <= 300 + 1e-6 and world.silent_for(d, j, r, W[i].start[h]) <= hs.STILL
            n += 1
    print(f"1. all {n} planted listeners end 0 to 300 s after the companion's end in their own world")
    for d in rows:
        if not rows[d]:
            continue
        other = copy.deepcopy(near)
        for w in other[d].whales:
            w.length = w.length[::-1] * 3 + 100
        assert without(d, near, rows, real) == without(d, other, rows, hs.lengths_of(other))
    print("3. changing every hunt of a left-out date leaves the slope fitted without it as it was")
    for d in rows:
        for fallback in (False, True):
            before = {f[:2]: f[3:] for f in forecasts(d, near, rows, real, fallback)}
            for i, h in before:
                other = {k: [x.copy() for x in v] for k, v in real.items()}
                changed = copy.deepcopy(near)
                other[d][i][h:] += 5000  # this hunt and all later ones
                changed[d].whales[i].length[h:] += 5000
                after = {f[:2]: f[3:] for f in forecasts(d, changed, rows, other, fallback)}
                assert after[i, h] == before[i, h]
                late += 1
    print(f"2. changing a hunt and all later ones leaves its own forecast as it was, {late} forecasts")


def main():
    clicks = hs.read(sys.argv[1])
    near = {d: hs.Date(clicks, *v) for d, v in hs.NEAR.items()}
    rows, real = {d: D.rows() for d, D in near.items()}, hs.lengths_of(near)
    if "--test" in sys.argv:
        return test(near, rows, real)
    weight = hs.weights(near)
    seen = hs.slope(rows, real, weight)
    print(f"slope seen {seen:+.3f}, as published\n")
    print("slope without each date, weights from the other dates only (before: weights from all dates)")
    for d in rows:
        if moments({d: rows[d]}, real, weight).size:
            others = {k: v for k, v in rows.items() if k != d}
            print(f"  {d}  {without(d, near, rows, real):+.3f}  ({hs.slope(others, real, weight):+.3f})")
    print("\nforecast of a left-out date from earlier hunts only, squared error in square minutes")
    print("no forecast for a whale's first row")
    forecast(near, rows, real, False)
    print("first rows from the means of the other dates")
    forecast(near, rows, real, True)

    lines = [(extend, share) for extend in (False, True) for share in SHARES]
    jobs = [(sys.argv[1], k, *line, first) for k, line in enumerate(lines) for first in range(0, WORLDS, BLOCK)]
    got = defaultdict(list)
    with ProcessPoolExecutor() as pool:
        for k, out in pool.map(block, jobs):
            got[k] += out
    print(f"\nplanted effects in coherent worlds, {WORLDS:,} a line, the frozen rule on {RULED}")
    print("listeners that end 0 to 5 min    rows  slope    sd   as high as   range above  both p   "
          "verdict of the frozen rule        only the end corrected:")
    print("after the companion                                  seen or more     -0.08     pass   "
          "supported  not supported  open    slope   as high as seen")
    for k, (extend, share) in enumerate(lines):
        b, low, n, end = np.array([g[:4] for g in got[k]]).T
        rule = [g[4:] for g in got[k] if g[5]]
        say = [np.mean([v == word for _, v in rule]) for word in ("yes", "no", "open")]
        print(f"  {'sooner or later' if extend else 'sooner only    '} {share:4.0%}          {n.mean():5.1f}  {b.mean():+.3f}  {b.std():.3f}"
              f"   {np.mean(b >= seen):6.1%}      {np.mean(low > hs.HALF):6.1%}    {np.mean([p for p, _ in rule]):4.0%}"
              f"      {say[0]:4.0%}        {say[1]:4.0%}       {say[2]:4.0%}     {end.mean():+.3f}   {np.mean(end >= seen):6.1%}")


if __name__ == "__main__":
    main()
