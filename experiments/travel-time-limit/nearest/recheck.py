"""The receipt of section 5: works out pusher and push again from a finished set. Imported by nearest.py.

It shares no function with the planting. The random numbers are drawn again from the seed by the published receipt. Pushers
are chosen by code of its own: recorded clicks and directions are whole numbers (10 us and 0.05 us), A is moved forward
instead of B back, and all whales are laid side by side for a whole track instead of click by click.
"""

from typing import NamedTuple

import numpy as np
from numba import njit
from receipt import redraw
from second import minutes as recorded_minutes

SECOND, MS = 100_000, 20_000  # units per second and per ms
TIE = 1e-9
NONE = -(2**40)  # no direction in this bin


class Book(NamedTuple):
    """One encounter in whole numbers."""

    n: np.ndarray  # clicks of all tracks. Track i holds off[i] to off[i + 1] - 1
    off: np.ndarray
    ok: np.ndarray  # is the interval that starts at this click regular?
    way: np.ndarray  # directions. Track i holds way_off[i] to way_off[i + 1] - 1, from bin first_bin[i] on
    way_off: np.ndarray
    first_bin: np.ndarray
    source: tuple  # filled copy: clicks in s, offsets, regular


def book(e):
    """Whole numbers of one encounter, and for each track {minute: its changes} by the published second program."""
    x, ways = e.clicks, e.ways
    way = np.where(np.isnan(ways.way), NONE, np.rint(np.nan_to_num(ways.way) * MS)).astype(np.int64)
    n = np.rint(x.t * SECOND).astype(np.int64)
    tracks = [n[lo:hi] for lo, hi in zip(x.off, x.off[1:], strict=False)]
    counted = [{w: k for w, k, _, _ in recorded_minutes(m, np.zeros(len(m)))} for m in tracks]
    return Book(n, x.off, x.ok, way, ways.off, ways.first, tuple(e.filled)), counted


@njit(cache=True)
def add_gaps(row, b_way, a_way, ahead, first_minute, first_bin):
    """Gap in ms by minute of B, where it is at least 0.5 ms. ahead: bins from B's first to A's first, once moved."""
    total, shared = np.zeros(len(row), np.int64), np.zeros(len(row), np.int64)
    for i in range(max(0, -ahead), min(len(a_way), len(b_way) - ahead)):
        w = (first_bin + ahead + i) // 6 - first_minute
        if 0 <= w < len(row) and a_way[i] != NONE and b_way[ahead + i] != NONE:
            total[w] += a_way[i] - b_way[ahead + i]
            shared[w] += 1
    for w in range(len(row)):
        if shared[w] and abs(total[w]) / shared[w] / MS >= 0.5 - TIE:
            row[w] = abs(total[w]) / shared[w] / MS


@njit(cache=True)
def clear(b, changes, a, a_ok):
    """How many of these changes of B could the score use with A? All in whole numbers, A already moved."""
    n = 0
    for k in changes:
        j = np.searchsorted(a, b[k], side="right") - 1
        good = j >= 0 and a_ok[j]
        for q in (k - 1, k, k + 1):
            i = np.searchsorted(a, b[q])
            good = good and not (i < len(a) and a[i] - b[q] <= 1500) and not (i > 0 and b[q] - a[i - 1] <= 1500)
        n += good
    return n


@njit(cache=True)
def cosines(out, t, a_t, a_ok, shift, turn, slide):
    """The push of one whale at every click of the finished track. Stays NaN where the whale has no phase."""
    for k in range(len(t)):
        j = np.searchsorted(a_t, t[k] - shift + TIE, side="right") - 1
        if j >= 0 and a_ok[j]:
            cycles = (t[k] - (a_t[j] + shift)) / (a_t[j + 1] - a_t[j])
            out[k] = np.cos(2 * np.pi * cycles + turn + slide * t[k])


@njit(cache=True)
def side_by_side(gaps, push, x, b, who, waves, now, first_minute, move, delay):
    """Fills in, for every whale that B hears, its gap in each minute and its push at each click."""
    source, source_off, source_ok = x.source
    b_way = x.way[x.way_off[b] : x.way_off[b + 1]]
    for h in range(len(who)):
        a = who[h]
        ahead = x.first_bin[a] + move - x.first_bin[b]
        add_gaps(gaps[h], b_way, x.way[x.way_off[a] : x.way_off[a + 1]], ahead, first_minute, x.first_bin[b])
        part = slice(source_off[a], source_off[a + 1])
        cosines(push[h], now, source[part], source_ok[part], 10.0 * move + delay, waves[h, 0], waves[h, 1])


@njit(cache=True)
def only_usable(gaps, x, b, who, w, changes, move):
    """Takes the gap of minute w from every whale with fewer than 15 usable clicks there."""
    n = x.n[x.off[b] : x.off[b + 1]]
    for h in range(len(who)):
        part = slice(x.off[who[h]], x.off[who[h] + 1])
        if gaps[h, w] < np.inf and clear(n, changes, x.n[part] + 10 * SECOND * move, x.ok[part]) < 15:
            gaps[h, w] = np.inf


def receipt(books, pushed, pushers, cell, i):
    """Largest |rebuilt interval - recorded interval - push| in seconds, and the clicks with another pusher."""
    spans = [(x.n[x.off[:-1]] / SECOND, x.n[x.off[1:] - 1] / SECOND) for x, _ in books]
    moves, draws = redraw(1_000_000_000 + 10_000_000 * cell.number + i, spans)
    mute = np.random.default_rng(2_000_000_000 + 10_000_000 * cell.number + i)
    worst, wrong = 0.0, 0
    for (x, counted), t, move, each, by in zip(books, pushed, moves, draws, pushers, strict=True):
        for b, (who, waves) in enumerate(each):
            here = slice(x.off[b], x.off[b + 1])
            n, now, chosen = x.n[here], t[here], by[here]
            minute = n // (60 * SECOND)
            first = minute[0]
            minute = minute - first
            quiet = mute.random(minute[-1] + 1) < 0.43  # drawn for every track, also one that hears nobody
            gaps = np.full((len(who) + 1, minute[-1] + 1), np.inf)  # the last row stands for nobody
            push = np.full((len(who) + 1, len(n)), np.nan)
            side_by_side(gaps, push, x, b, who, waves, now, first, move, float(cell.delay))
            if cell.who in ("usable", "muted"):
                for w in range(minute[-1] + 1):
                    if w + first in counted[b]:
                        only_usable(gaps, x, b, who, w, counted[b][w + first], move)
                    else:
                        gaps[:, w] = np.inf
            if cell.who == "muted":
                gaps[:, quiet] = np.inf
            mine = gaps[:, minute]
            if cell.who == "now":
                mine = np.where(np.isnan(push), np.inf, mine)
            least = mine.min(axis=0)
            row = np.where(np.isfinite(least), np.argmax(mine <= least + TIE, axis=0), len(who))
            wrong += int((np.append(who, -2)[row] != chosen)[:-1].sum())
            made = cell.size / 1000 * np.nan_to_num(push[row, np.arange(len(n))])
            left = np.diff(now) - np.diff(n) / SECOND - made[:-1]
            worst = max(worst, float(np.abs(left).max(initial=0)))
    return [worst, wrong]
