"""From a depth trace on the grid of the figure to rests. The same code reads Dominica and the Azores."""
from collections import namedtuple

import numpy as np

SURFACE, DEEP = 22.5, 200      # metres
Rest = namedtuple("Rest", "whale length open codas dips")


def rests(whale, col, depth, marks):
    """One piece of record: vertices in time order (column, metres) and coda marks (column, metres).

    A rest starts in the column of the first surface vertex after a deep dive. It ends in the column
    of the last surface vertex before the next deep dive, or stays open if the piece ends first.
    Ages of codas and of vertices below the surface count columns from the start.
    Returns the rests and the number of deep dives."""
    col, depth = np.asarray(col, float), np.asarray(depth, float)
    under = np.r_[0, (depth > SURFACE).astype(int), 0]
    edge = np.flatnonzero(np.diff(under))
    dives = [(a, b) for a, b in zip(edge[::2], edge[1::2]) if depth[a:b].max() >= DEEP]
    out = []
    for i, (a, b) in enumerate(dives):
        if b >= len(col):
            continue
        last = i + 1 == len(dives)
        stop = len(col) if last else dives[i + 1][0]
        start, end = col[b], col[stop - 1]
        codas = sorted({c - start for c, z in marks if z <= SURFACE and start <= c <= end})
        dips = sorted(set((col[b:stop] - start)[depth[b:stop] > SURFACE]))
        out.append(Rest(whale, end - start, last, tuple(codas), tuple(dips)))
    return out, len(dives)
