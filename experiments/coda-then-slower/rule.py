"""Descents, codas on the way down and the speed further down. The same code scores Dominica and the Azores."""
import itertools
from collections import namedtuple
from functools import lru_cache

import numpy as np

SURFACE, DEEP, TOP, END, LIMIT = 22.5, 300, 200, 500, 40          # metres, and the limit in log per cent
Descent = namedtuple("Descent", "whale start coda speed")


def descents(whale, col, depth, marks, clicks, top=TOP, end=END):
    """One piece of record: points of the line (column, metres), codas (column, metres), clicks (column, seconds, metres)."""
    edge = np.flatnonzero(np.diff(np.r_[0, (depth > SURFACE).astype(int), 0]))
    out = []
    for a, b in zip(edge[::2], edge[1::2]):
        if a == 0 or depth[a:b].max() < DEEP:
            continue
        first, last = col[a - 1], col[a + int(np.argmax(depth[a:b]))]
        k = clicks[(clicks[:, 0] >= first) & (clicks[:, 0] <= last)]
        i, j = np.flatnonzero(k[:, 2] >= top), np.flatnonzero(k[:, 2] >= end)
        if not len(j) or k[j[0], 1] <= k[i[0], 1]:
            continue
        i, j = k[i[0]], k[j[0]]
        coda = any(first <= c <= last and SURFACE < d < top for c, d in marks)
        out.append(Descent(whale, first, coda, (j[2] - i[2]) / (j[1] - i[1])))
    return out


def change(X, v):
    """X has one deal of codas per row, v the speeds. For each coda: 100 ln(speed / mean speed of the nearest silent
    descent before and the nearest after), held between -40 and 40. The other places are 0."""
    X, i, n = np.atleast_2d(X), np.arange(len(v)), len(v)
    before = np.maximum.accumulate(np.where(X, -1, i), axis=1)
    after = np.minimum.accumulate(np.where(X, n, i)[:, ::-1], axis=1)[:, ::-1]
    w = np.r_[v, 0]                                            # places -1 and n both read this 0
    near = (w[before] + w[after]) / ((before >= 0) * 1 + (after < n))
    return np.where(X, np.clip(100 * np.log(v / near), -LIMIT, LIMIT), 0)


@lru_cache(None)
def deals(n, k):
    return np.array([np.isin(np.arange(n), c) for c in itertools.combinations(range(n), k)])


def whales(D):
    """Codas and speeds of each whale that has descents with a coda and without."""
    for w in sorted({d.whale for d in D}):
        E = sorted((d for d in D if d.whale == w), key=lambda d: d.start)
        x, v = np.array([d.coda for d in E]), np.array([d.speed for d in E])
        if x.any() and not x.all():
            yield w, x, v


def score(D, turn=False):
    """Descents with a coda, how many are slower, their mean change, the mean expected, and the chance of so low a mean or lower.
    Sums are rounded to tenths, so the chance is exact."""
    n, slow, seen, low, pmf = 0, 0, 0, 0, np.array([1.])
    for _, x, v in whales(D):
        own = change(x, v)[0]
        X = np.array([np.roll(x, g) for g in range(len(x))]) if turn else deals(len(x), int(x.sum()))
        s = np.round(10 * change(X, v).sum(1)).astype(int)
        pmf = np.convolve(pmf, np.bincount(s - s.min()) / len(s))
        low, n, slow, seen = low + s.min(), n + int(x.sum()), slow + int((own < 0).sum()), seen + int(np.round(10 * own.sum()))
    if not n:
        return 0, 0, np.nan, np.nan, np.nan
    return n, slow, seen / 10 / n, float(pmf @ (low + np.arange(len(pmf)))) / 10 / n, float(pmf[:seen - low + 1].sum())


def show(name, D, turn=False):
    print("{:<58} {:>3} {:>6} {:>7.1f} {:>8.1f} {:>9.2g}".format(name, *score(D, turn)))


HEAD = f"{'':<58} {'n':>3} {'slower':>6} {'change':>7} {'expected':>8} {'chance':>9}"
