"""Calibrating two moments when only a subset of a risk set can be reweighted."""

import math
import numpy as np
from scipy.optimize import linprog, brentq


def boundary(g, e, o, tot, lower=0, upper=None):
    """Extrema of sum E at sum C=tot. Unbounded multipliers give a closure."""
    valid = (g > 0) & (e + o > 0)
    lo = np.zeros_like(g)
    hi = np.zeros_like(g)
    lo[valid] = (lower - 1) * g[valid] / (1 + (lower - 1) * g[valid])
    hi[valid] = (
        1.0 if upper is None else (upper - 1) * g[valid] / (1 + (upper - 1) * g[valid])
    )
    base = (g + e).sum()
    change = tot - base
    min_x, max_x = float(o @ lo), float(o @ hi)
    ans = {
        "min_C": base + min_x,
        "max_C": base + max_x,
        "reachable_in_closure": bool(min_x - 1e-8 <= change <= max_x + 1e-8),
    }
    if not ans["reachable_in_closure"]:
        return ans
    target = np.clip(change, min_x, max_x)
    ans["at_limit"] = bool(
        upper is None and max_x > min_x and abs(target - max_x) < 1e-9
    )
    # Greedy primal allocation. Independent LP is checked on each section.
    for sign, name in [(1, "max_E"), (-1, "min_E")]:
        cost = sign * e
        start = np.where((o == 0) & (cost < 0), hi, lo)
        residual = target - o @ start
        order = sorted(
            np.flatnonzero((o > 0) & (hi > lo)), key=lambda i: cost[i] / o[i]
        )
        v = start.copy()
        # Split equal-cost segments together to test attainment at an open face.
        import itertools

        for _, block in itertools.groupby(order, key=lambda i: cost[i] / o[i]):
            ids = list(block)
            width = o[ids] @ (hi[ids] - lo[ids])
            fraction = min(1, max(0, residual / width))
            v[ids] = lo[ids] + fraction * (hi[ids] - lo[ids])
            residual -= fraction * width
        val = e.sum() - e @ v
        lp = linprog(
            cost,
            A_eq=o[None, :],
            b_eq=[target],
            bounds=list(zip(lo, hi)),
            method="highs",
        )
        if not lp.success:
            raise ArithmeticError(lp.message)
        assert abs((e.sum() - sign * lp.fun) - val) < 1e-6
        assert abs(o @ v - target) < 1e-7
        ans[name] = val
        # Numerical flag only, not an exact classification of tied slopes.
        ans[name + "_uses_limit"] = bool(
            upper is None and np.any(valid & (v >= 1 - 1e-10))
        )
    return ans


def root_tilt(p, observed):
    """Common odds factor matching the expected conditional count."""
    p = np.asarray(p)
    if (p == 1).sum() >= observed or (p > 0).sum() <= observed:
        return None

    def obj(t):
        q = math.exp(t)
        return (q * p / ((1 - p) + q * p)).sum() - observed

    return math.exp(brentq(obj, -45, 45))


def aggregate(p, f, masks):
    # Each mask is disjoint. No division by a rounded complement of near-one.
    vals = np.stack([np.add.reduceat(p * x, f) for x in masks])
    assert np.allclose(vals.sum(0), 1, atol=1e-9, rtol=0)
    return vals


def cell_stats(a, g, b, yg, ye):
    """a=early, g=ready and b=outside are baseline masses; y flags actual choices."""
    c = g + a
    n = len(c)
    unready = ~yg
    pi = np.divide(a, a + b, out=np.zeros_like(a), where=(a + b) > 0)
    expected = c.sum()
    obs = (yg | ye).sum()
    cap = pi.sum()
    missed = ye.sum() - cap
    excess = obs - expected
    # Keep total probability outside G fixed and double E:O odds within it.
    ll = ye * math.log(2) - unready * np.log1p(pi)
    allgain = (yg | ye) * math.log(2) - np.log1p(c)
    readygain = yg * math.log(2) - np.log1p(g)
    return dict(
        n=n,
        joins=int(obs),
        ready=int(yg.sum()),
        early=int(ye.sum()),
        expected=expected,
        expect_E=a.sum(),
        expect_G=g.sum(),
        cap_E=cap,
        residual=missed,
        excess=excess,
        share=missed / excess if excess > 1e-8 else None,
        moment_odds=root_tilt(pi[unready], int(ye.sum())),
        expected_non_G=pi[unready].sum(),
        log_gain=ll.mean(),
        start_gain=allgain.mean(),
        ready_gain=readygain.mean(),
        conditional_choices=int((unready & (a > 0) & (b > 0)).sum()),
    )
