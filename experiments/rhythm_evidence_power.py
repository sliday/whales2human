"""Bounds on optimal power for a prescribed sequence of stopped odds shifts.

The only inputs are signed Fraction shifts in chronological order. Each episode
ends at the first event or at its final tick. The size is fixed at 1/20.
No field data or random draws are used by the standalone checks.
"""
from fractions import Fraction as F
from math import factorial

import numpy as np


UNIT = 1 << 29
LOG2_LO = F(693147180, 10**9)
LOG2_HI = F(693147181, 10**9)


def exp_interval(x):
    """Terms 0 to 15 and a geometric upper bound starting at term 16."""
    low = sum(x**k / factorial(k) for k in range(16))
    return low, low + x**16 / factorial(16) / (1 - x/17)


def odds_bounds(z):
    """Lower and upper odds for feasible policies, outer odds for tangents."""
    if not isinstance(z, F) or not 0 < abs(z) <= 2:
        raise ValueError("use nonzero Fraction shifts with magnitude at most 2")
    if z.denominator == 1:
        r = F(2)**int(z)
        return r, r, r
    a = exp_interval(abs(z) * LOG2_LO)[0]
    b = exp_interval(abs(z) * LOG2_HI)[1]
    outer = F(-(-b * 10**9 // 1), 10**9)
    if z < 0:
        a, b, outer = 1/b, 1/a, 1/outer
    return F(a * 10**12 // 1, 10**12), F(-(-b * 10**12 // 1), 10**12), outer


def vertices(outer, sides, m):
    """Tangent intersections of the odds curve, rounded away from diagonal."""
    points = []
    for i in range(sides):
        a, b = F(i, sides), F(i+1, sides)
        den = 2 + (outer-1)*(a+b)
        p = (a+b + 2*(outer-1)*a*b) / den
        q = outer*(a+b) / den
        if q >= p:
            points.append((p*m // 1, -(-q*m // 1)))
        else:
            points.append((-(-p*m // 1), q*m // 1))
    return np.array(points, dtype=np.int64).T[:, :, None]


def policies(lo, hi, sides, m):
    """Candidate null risks p and outer endpoints for true alternative q."""
    points = []
    for i in range(1, sides):
        p = F(i, sides)
        left = lo*p / (1-p+lo*p)
        right = hi*p / (1-p+hi*p)
        points.append((p*m // 1, left*m // 1, -(-right*m // 1)))
    return np.array(points, dtype=np.int64).T[:, :, None]


def mixture(sizes, powers):
    """Publicly randomized pair of policies bracketing the size 1/20."""
    hull = []
    for a, b in sorted(set(zip(map(int, sizes), map(int, powers)))):
        if hull and hull[-1][0] == a:
            hull.pop()
        while len(hull) >= 2:
            x, y = hull[-2]
            s, t = hull[-1]
            if (t-y)*(a-s) > (b-t)*(s-x):
                break
            hull.pop()
        hull.append((a, b))
    for (a, b), (c, d) in zip(hull, hull[1:]):
        if 20*a <= UNIT < 20*c:
            return F((20*c-UNIT)*b + (UNIT-20*a)*d, 20*(c-a)*UNIT)
    raise ArithmeticError("missing endpoint policies")


def bracket(episodes, grid, sides):
    """Return exact fractions bounding the ideal power from below and above.

    Supply a reversible sequence of reversible sequences of Fraction values.
    grid and sides are powers of two. Use (2048,32) or (512,16).
    """
    if not __debug__:
        raise RuntimeError("run without -O so integer checks are active")
    if not (isinstance(grid, int) and 4 <= grid <= 8192 and UNIT % grid == 0):
        raise ValueError("invalid posterior grid")
    m = (1 << 62) // (UNIT * grid)
    if not (isinstance(sides, int) and 2 <= sides <= 128 and m % sides == 0):
        raise ValueError("invalid probability subdivision")
    assert exp_interval(LOG2_LO)[1] < 2 < exp_interval(LOG2_HI)[0]
    den = m*grid
    assert den*(UNIT+1) < 1 << 63 and 4*den*grid < 1 << 63
    j = np.arange(1, grid, dtype=np.int64)

    def perspective(a, b, child):
        # Branch probability times interpolated value, scaled by den.
        mass = (grid-j)*a + j*b
        k, t = np.divmod((grid*j)*b, mass)
        return (mass-t)*child[k] + t*child[k+1]

    def index(a, b):
        # Any child policy is legal. The nearest node is a convenient choice.
        mass = (grid-j)*a + j*b
        return (2*grid*j*b + mass) // (2*mass)

    # Terminal value at prior j/grid is max(2j/grid - 1, 0).
    value = np.maximum(0, 2*np.arange(grid+1, dtype=np.int64)-grid)*(UNIT//grid)
    size = np.where(value > 0, np.int64(UNIT), np.int64(0))
    power = size.copy()
    for episode in reversed(episodes):
        exit_v, exit_s, exit_b = value.copy(), size.copy(), power.copy()
        for z in reversed(episode):
            # Skipping with p=0 preserves continuation and dominates early exit.
            if z == 0:
                continue
            lo, hi, outer = odds_bounds(z)
            a, b = vertices(outer, sides, m)
            assert 0 < a.min() and a.max() < m and 0 < b.min() and b.max() < m
            top = perspective(a, b, exit_v) + perspective(m-a, m-b, value)
            upper = (top.max(axis=0)+den-1) // den
            # The other polygon endpoints are p=0 and p=1. The p=0 value
            # already dominates p=1 since the remaining ticks can be skipped.
            value[1:-1] = np.maximum(value[1:-1], upper)
            assert 0 <= value.min() and value.max() <= UNIT

            x, left, right = policies(lo, hi, sides, m)
            assert 0 < left.min() and right.max() < m and (left <= right).all()
            i = index(x, left)
            k = index(m-x, m-left)
            # Round size up. Take the adverse q endpoint and round power down.
            s = (x*exit_s[i] + (m-x)*size[k] + m-1) // m
            y = np.where(exit_b[i] >= power[k], left, right)
            t = (y*exit_b[i] + (m-y)*power[k]) // m
            score = j*t - (grid-j)*s
            best = np.argmax(score, axis=0)
            use = score[best, j-1] > j*power[1:-1] - (grid-j)*size[1:-1]
            size[1:-1] = np.where(use, s[best, j-1], size[1:-1])
            power[1:-1] = np.where(use, t[best, j-1], power[1:-1])
            assert 0 <= size.min() and size.max() <= UNIT
            assert 0 <= power.min() and power.max() <= UNIT
    lower = mixture(size, power)
    upper = min(F(grid*int(value[i]), UNIT*i) + F(grid-i, 20*i)
                for i in range(1, grid+1))
    assert F(1, 20) <= lower <= upper <= 1
    return lower, upper


def synthetic():
    for q in range(1, 14):
        for p in range(-2*q, 2*q+1):
            if p:
                lo, hi, outer = odds_bounds(F(p, q))
                assert lo**q <= F(2)**p <= hi**q
                assert (outer**q >= F(2)**p if p > 0 else outer**q <= F(2)**p)
    assert bracket(((F(0),),), 128, 8) == (F(1, 20), F(1, 20))
    for sign in (-1, 1):
        lo, hi = bracket(((F(sign),),), 512, 16)
        assert lo <= F(2, 21) <= hi < F(1, 10)
    # Exact stopped two-tick optima for each sign, rounded outwards.
    for sign, floor in ((1,96341644),(-1,133581474)):
        lo, hi = bracket(((F(sign), F(sign)),), 512, 16)
        assert lo < F(floor,10**9) < F(floor+1,10**9) < hi
    mixed = ((F(1), F(-1))*4,)*8
    for episodes in (mixed, ((F(1),),)*32):
        lo, hi = bracket(episodes, 512, 16)
        assert hi-lo < F(1, 50)
    print("Synthetic odds and power checks passed")


if __name__ == "__main__":
    synthetic()
