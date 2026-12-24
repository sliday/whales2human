"""Descents, coda marks and the first hunting click. The same code scores Dominica and the Azores."""
from collections import namedtuple

import numpy as np

SURFACE, DEEP, NEAR, FAR = 22.5, 300, 7.5, 52.5        # metres
Descent = namedtuple("Descent", "whale start deepest codas onset")


def onset(t, z):
    """Depth of the first of 21 clicks in a row whose 20 gaps are all at most 2 s, with a middle gap of .4 s or more."""
    g = np.diff(t)
    for i in range(len(g) - 19):
        w = g[i:i + 20]
        if w.max() <= 2 and np.median(w) >= .4:
            return z[i]
    return np.inf


def descents(whale, col, depth, marks, clicks):
    """One piece of record: corners of the line (column, metres), marks (column, metres), clicks (column, seconds, metres)."""
    edge = np.flatnonzero(np.diff(np.r_[0, (depth > SURFACE).astype(int), 0]))
    out = []
    for a, b in zip(edge[::2], edge[1::2]):
        if a == 0 or depth[a:b].max() < DEEP:
            continue
        low = a + int(np.argmax(depth[a:b]))
        k = clicks[(clicks[:, 0] >= col[a - 1]) & (clicks[:, 0] <= col[min(b, len(col) - 1)])]
        codas = tuple(sorted(d for c, d in marks if col[a - 1] <= c <= col[low] and d > SURFACE))
        out.append(Descent(whale, col[a - 1], depth[low], codas, onset(k[:, 1], k[:, 2])))
    return out


def close(codas, x, near=NEAR, far=FAR):
    return any(near <= x - c <= far for c in codas)


def older(codas, x):
    """Codas on the way, but none in the last stretch."""
    return any(x - c > FAR for c in codas) and not any(-NEAR <= x - c <= FAR for c in codas)


def score(D, near=NEAR, far=FAR, same=False, least=5, cue=None):
    """For every start of hunting: was there a coda just above it, and how many descents still silent there had one?"""
    cue = cue or (lambda d, x: close(d.codas, x, near, far))
    rows = []
    for d in D:
        x = d.onset
        if not 30 <= x < np.inf:
            continue
        risk = [e for e in D if e.onset >= x and e.deepest >= x and (not same or e.whale == d.whale)]
        if len(risk) < (2 if same else least):
            continue
        rows.append((d, cue(d, x), float(np.mean([cue(e, x) for e in risk])), len(risk)))
    return rows


def tail(rows):
    """Seen, expected and the chance of so many or more."""
    pmf = np.array([1.])
    for _, _, p, _ in rows:
        pmf = np.convolve(pmf, [1 - p, p])
    seen = sum(r[1] for r in rows)
    return seen, sum(r[2] for r in rows), float(pmf[seen:].sum())


def show(name, rows):
    seen, want, p = tail(rows)
    print(f"{name:<58} {len(rows):>4} {seen:>5} {want:>9.2f} {p:>9.2g}")
