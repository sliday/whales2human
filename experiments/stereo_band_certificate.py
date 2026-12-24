"""Post hoc continuous test of a common spectral weighting on fixed marks."""
from itertools import product

import numpy as np


PAIRS = ((13, 14), (142, 143), (66, 67))
CORNERS = np.array(list(product([0.5, 2.0], repeat=6)))
TOL = 1e-11


def _rows(scores, energy, require_quality=False):
    """Return possible winning ticks and necessary linear inequalities per tick."""
    if not (scores.shape == (6, 307) and energy.shape == (2, 6)
            and np.isfinite(scores).all() and np.isfinite(energy).all()
            and (energy >= 0).all() and (energy.sum(axis=1) > 0).all()):
        raise ValueError("Invalid score or energy matrix")
    scale = np.sqrt(np.prod(energy.sum(axis=1)))
    v = scores.T / scale
    x, y = energy / scale

    # Any winner must beat the unweighted winner somewhere in the full box.
    delta = v - v[v.sum(axis=1).argmax()]
    lag = np.flatnonzero((delta * np.where(delta > 0, 2, 0.5)).sum(axis=1) >= -TOL)
    # Neighbors are necessary competitors. Omitting other rivals is conservative.
    neighbors = np.clip(lag[:, None] + [-1, 1], 0, 306)
    compare = v[lag, None] - v[neighbors]

    quality = np.zeros_like(v[lag])
    if require_quality:
        # Lower chord for sqrt(X*Y), where X and Y are weighted channel energies.
        ratio = np.sqrt((CORNERS @ x) / (CORNERS @ y))
        a, b = ratio.min() * (1 - TOL), ratio.max() * (1 + TOL)
        quality = v[lag] - 0.7 * (x + a * b * y) / (a + b)
    return lag - 153, np.concatenate([compare, quality[:, None]], axis=1)


def _screen(tracks, pairs, gate):
    """Build a test that can retain extra gain boxes but must keep every witness."""
    marks = []
    calls = []
    for pair in pairs:
        for line in pair:
            start = len(marks)
            marks.extend(_rows(*entry) for entry in tracks[line].values())
            if len(marks) - start < 3:
                raise ValueError("Missing call")
            calls.append(slice(start, len(marks)))
    # Only this one additional mark has to meet the correlation threshold.
    line, rank = gate
    marks.append(_rows(*tracks[line][rank], require_quality=True))
    ticks, equations = zip(*marks)
    first = np.cumsum([0] + [len(t) for t in ticks[:-1]])
    lag = np.concatenate(ticks)
    d = np.concatenate(equations).reshape(-1, 6)
    coeff = np.column_stack([np.maximum(d, 0), np.minimum(d, 0)])

    def possible(low, high):
        # Each inequality is maximized separately. Keep near ties and edge lags.
        bounds = np.column_stack([high, low]) @ coeff.T
        ok = bounds.reshape(len(low), len(lag), -1).min(axis=2) >= -TOL
        lo = np.minimum.reduceat(np.where(ok, lag, 999), first, axis=1)
        hi = np.maximum.reduceat(np.where(ok, lag, -999), first, axis=1)
        valid = np.all(lo <= hi, axis=1)
        # Coordinatewise monotonicity of the median gives outer coda intervals.
        left = np.array([2 * np.median(lo[:, c], axis=1) for c in calls])
        right = np.array([2 * np.median(hi[:, c], axis=1) for c in calls])
        close = ((left[::2] <= right[1::2] + 30)
                 & (left[1::2] <= right[::2] + 30))
        return valid & close.all(axis=0)

    return possible


def _exclude(possible, limit):
    # Positive scaling cancels, so normalize the greatest gain to 2.
    low = np.full((6, 6), 0.5)
    np.fill_diagonal(low, 2)
    high = np.full_like(low, 2)
    count = 0
    while len(low):
        n = min(len(low), 128)
        count += n
        if count > limit:
            raise RuntimeError("Unresolved gain boxes")
        keep = possible(low[:n], high[:n])
        a, b = low[:n][keep], high[:n][keep]
        # Split priorities affect work only. Both closed halves are tested.
        axis = np.argmax((b - a) * [1, 3, 2, 1, 1, 2], axis=1)
        index = (np.arange(len(a)), axis)
        a2, b1 = a.copy(), b.copy()
        a2[index] = b1[index] = ((a + b) / 2)[index]
        low = np.vstack([low[n:], a, a2])
        high = np.vstack([high[n:], b1, b])
    return count


def common_exclusion(tracks, limit=50000):
    """Return counts of boxes visited, raising if either test is inconclusive.

    tracks[line][rank] = (scores, energy) for the original 3 ms accepted marks.
    Use one-based ranks, (6, 307) cross scores in lag order and (2, 6) energies
    at the same scale. Include the six event lines, 106 rank 1 and 191 rank 5.
    The two tests respectively exclude both #737 switches together when 106:1
    passes and the #548 switch alone when 191:5 passes.
    """
    both = _exclude(_screen(tracks, PAIRS[:2], (106, 1)), limit)
    single = _exclude(_screen(tracks, PAIRS[2:], (191, 5)), limit)
    return both, single
