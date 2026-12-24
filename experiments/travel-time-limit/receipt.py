"""The receipt of section 7: works out the pushes again from a finished track. Imported by limit.py.

It shares no function with the planting. It draws the random numbers again from the seed, moves A forward instead of B back,
goes whale by whale instead of click by click, and compares directions as whole numbers.
"""

import numpy as np
from numba import njit

STEP = 10.0  # s, one bin
TIE = 1e-9
NONE = -(2**40)  # no direction in this bin


@njit(cache=True)
def louder(t, a_t, a_ok, shift, late, turn, slide, push, pusher, name):
    """Add the push of one whale to every interval of B. pusher holds who may push at each click, -1 for everybody."""
    j = -1
    for k in range(len(t) - 1):
        now = t[k]
        while j + 1 < len(a_t) and a_t[j + 1] + shift + late <= now + TIE:
            j += 1
        while j >= 0 and a_t[j] + shift + late > now + TIE:
            j -= 1
        if j >= 0 and a_ok[j] and (pusher[k] == -1 or pusher[k] == name):
            cycles = (now - (a_t[j] + shift + late)) / (a_t[j + 1] - a_t[j])
            push[k] += np.cos(2 * np.pi * cycles + turn + slide * now)


@njit(cache=True)
def choose(b_way, b_first, n_minutes, way, way_off, way_first, heard, move):
    """For each minute the heard whale with the smallest gap of at least 0.5 ms, -2 if there is none."""
    best, who = np.full(n_minutes, np.inf), np.full(n_minutes, -2)
    gaps = np.full((len(heard), n_minutes), np.inf)
    for h, a in enumerate(heard):
        total, n = np.zeros(n_minutes, np.int64), np.zeros(n_minutes, np.int64)
        for i in range(way_off[a], way_off[a + 1]):
            there = way_first[a] + i - way_off[a] + move
            at = there - b_first
            if 0 <= at < len(b_way) and b_way[at] != NONE and way[i] != NONE:
                total[there // 6] += way[i] - b_way[at]
                n[there // 6] += 1
        for w in range(n_minutes):
            if n[w] and abs(total[w]) / n[w] / 20000 >= 0.5 - TIE:
                gaps[h, w] = abs(total[w]) / n[w] / 20000
                best[w] = min(best[w], gaps[h, w])
    for w in range(n_minutes):
        for h in range(len(heard)):
            if best[w] < np.inf and gaps[h, w] <= best[w] + TIE:
                who[w] = heard[h]
                break
    return who


def redraw(seed, spans):
    """Moves, and for each encounter and track the heard whales with their turn and slide, from the seed alone."""
    rng = np.random.default_rng(seed)
    moves = [int(rng.integers(12, 61) * rng.choice([-1, 1])) for _ in spans]
    draws = []
    for (first, last), move in zip(spans, moves, strict=True):
        each = []
        for b in range(len(first)):
            meets = (first + STEP * move < last[b] - TIE) & (last + STEP * move > first[b] + TIE)
            meets[b] = False
            who = np.flatnonzero(meets)
            each.append((who, 2 * np.pi * rng.uniform((0, -0.2 / 60), (1, 0.2 / 60), (len(who), 2))))
        draws.append(each)
    return moves, draws


def receipt(encounters, pushed, seed, size, delay, nearest, planted_by):
    """Largest |rebuilt interval - recorded interval - pushes| in seconds, and the clicks with another pusher than planted."""
    spans = [(e.clicks.t[e.clicks.off[:-1]], e.clicks.t[e.clicks.off[1:] - 1]) for e in encounters]
    moves, draws = redraw(seed, spans)
    worst, wrong = 0.0, 0
    for e, t, move, each, by in zip(encounters, pushed, moves, draws, planted_by, strict=True):
        x, source, ways = e.clicks, e.filled, e.ways
        way = np.where(np.isnan(ways.way), NONE, np.rint(np.nan_to_num(ways.way) * 20000)).astype(np.int64)
        for b, (who, waves) in enumerate(each):
            lo, hi = x.off[b], x.off[b + 1]
            pusher = np.full(hi - lo, -1)
            if nearest:
                minute = np.floor((x.t[lo:hi] + TIE) / 60).astype(int)
                mine = way[ways.off[b] : ways.off[b + 1]]
                bins = ways.first[b] + len(mine)
                chosen = choose(
                    mine, ways.first[b], max(minute.max(), bins // 6) + 1, way, ways.off, ways.first, who, move
                )
                pusher = chosen[minute]
                wrong += (pusher[:-1] != by[lo : hi - 1]).sum()
            push = np.zeros(hi - lo)
            for a, (turn, slide) in zip(who, waves, strict=True):
                part = slice(source.off[a], source.off[a + 1])
                louder(t[lo:hi], source.t[part], source.ok[part], STEP * move, delay, turn, slide, push, pusher, a)
            left = np.diff(t[lo:hi]) - np.diff(x.t[lo:hi]) - size / 1000 * push[:-1]
            worst = max(worst, np.abs(left).max(initial=0))
    return float(worst), int(wrong)
