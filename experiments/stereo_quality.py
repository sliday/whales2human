"""Bound the quality of 106.1 if one weighting erases both J737 pairs."""
from fractions import Fraction
from itertools import combinations, product
from math import sqrt

import numpy as np


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def _det(m):
    if not m:
        return 1
    return sum((-1)**i * x * _det([r[:i]+r[i+1:] for r in m[1:]])
               for i, x in enumerate(m[0]))


def _vertices(cuts):
    """Integer multiples of vertices of [1,4]^6 intersected with cuts @ x >= 0."""
    # Six independent active constraints suffice. Choose h cuts and 6-h box
    # endpoints. Solve the remaining h coordinates by Cramer's rule, h <= 3.
    for h in range(len(cuts)+1):
        for active in combinations(cuts, h):
            for free in combinations(range(6), h):
                fixed = [i for i in range(6) if i not in free]
                matrix = [[z[i] for i in free] for z in active]
                d = _det(matrix)
                if d == 0:
                    continue
                for limits in product((1, 4), repeat=len(fixed)):
                    x = [0]*6
                    for i, limit in zip(fixed, limits):
                        x[i] = limit
                    rhs = [-_dot(z, x) for z in active]
                    x = [v*abs(d) for v in x]
                    for i, j in enumerate(free):
                        sub = [row[:i]+[b]+row[i+1:] for row, b in zip(matrix, rhs)]
                        x[j] = _det(sub)*(1 if d > 0 else -1)
                    if min(x) < abs(d) or max(x) > 4*abs(d):
                        continue
                    assert all(_dot(z, x) == 0 for z in active)
                    if all(_dot(z, x) >= 0 for z in cuts):
                        yield x


def upper_bound(tracks):
    """Input per accepted click: normalized score (6,307), energy (2,6)."""
    if not __debug__:
        raise RuntimeError("Enable assertions")

    def rounded(a):
        assert np.isfinite(a).all() and np.max(np.abs(a)) < 10
        return np.rint(a * 10**9).astype(np.int64)

    def peak(a):
        # Maximum linear form over [1,4]^6. Before switching to Python
        # integers, the bounds above keep even 2nd differences below 10^12.
        return np.where(a > 0, 4*a, a).sum(axis=-1)

    for i, n in ((13, 4), (14, 5), (142, 3), (143, 5)):
        assert set(tracks[i]) == set(range(1, n+1))

    keys = [(13, 1), (13, 2), (13, 3), (14, 1), (14, 2), (14, 3),
            (142, 1), (142, 3), *[(143, j) for j in range(1, 6)], (106, 1)]
    z = {k: rounded(tracks[k[0]][k[1]][0].T) for k in keys}
    assert all(a.shape == (307, 6) for a in z.values())
    energy = rounded(tracks[106][1][1])
    assert energy.shape == (2, 6)

    def certify(eps):
        # Outward relaxation, per coefficient, in units of 10^-9.
        def interval(k):
            a = z[k]
            # Each winning lag must at least tie every alternative.
            best = peak(a[:, None] - a[None, :] + 2*eps)
            idx, = np.nonzero(best.min(axis=1) >= 0)
            return int(idx.min()-153), int(idx.max()-153)

        box = {k: interval(k) for k in keys}
        def step(k, t):
            return z[k][t+153] - z[k][t+152]

        def concave(k, lo, hi):
            for t in range(lo+1, hi):
                assert peak(step(k, t+1) - step(k, t) + 4*eps) < 0

        def cut(k, t, sign):
            return tuple(map(int, sign*step(k, t) + 2*eps))

        # Erasing 142 to 143 forces lag >= -9 at 142.1. That rules out
        # lag -56 at 14.3. Hence the median of 14 cannot exceed -57.
        assert all(box[143, j][0] >= 6 for j in range(1, 6))
        assert box[142, 3][1] < -9
        concave((142, 1), -10, box[142, 1][1])
        first = cut((142, 1), -9, 1)
        assert box[14, 3][1] <= -56 and all(box[14, j][1] <= -57 for j in (1, 2))
        assert not any(_vertices([first, cut((14, 3), -56, 1)]))

        # If both pairs lose separation, the sum of the two smallest
        # lags among the first three clicks of 13 is at most -84.
        assert box[13, 1][0] >= 9 and box[13, 2][0] >= -11 and box[13, 3][0] >= -95
        concave((13, 2), -11, 9)
        concave((13, 3), -95, -72)
        scores = (z[106, 1] + eps).tolist()
        left, right = (energy - eps).tolist()
        best = Fraction(0)
        counts = {}
        for u in range(-11, 10):
            # u = min(9, lag at 13.2). Then lag at 13.3 <= -84-u.
            cuts = [first, cut((13, 3), -83-u, -1)]
            if u < 9:
                cuts.append(cut((13, 2), u+1, -1))
            for x in _vertices(cuts):
                counts[u] = counts.get(u, 0) + 1
                a, b = _dot(x, left), _dot(x, right)
                assert a > 0 and b > 0
                score = max(0, max(_dot(x, row) for row in scores))
                best = max(best, Fraction(score**2, a*b))
        # The geometric mean of two positive linear forms is concave.
        # Each score is linear. The upper bound extends from all vertices.
        print("Padding in 1e-9, vertices by u, quality bound", eps, counts, sqrt(best))
        return best

    assert certify(2) < Fraction(691645, 10**6)**2
    assert certify(1000) < Fraction(699, 1000)**2
