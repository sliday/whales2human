"""Primary test of med-asymmetry section 6 (steps 2-5 + outcome rule). Made-up data only.

Integer form. Every cluster size divides 42, so v_c = 42*s_c = k_c*42/n_c is an integer.
With T = sum of all v_c and S = sum of v_c over the 11 clusters called east:
    D = S/(42*11) - (T-S)/(42*14) = (25*S - 11*T) / 6468        (6468 = 42*11*14)
so |D*| >= |D|  <=>  |25*S* - 11*T| >= |25*S - 11*T|, with no floating point.
Two different |D| values differ by at least 1/6468 = 1.5e-4, so the plan's 1e-9 tolerance
can only ever admit exact ties, which the integer >= admits as well.
"""
import math
import numpy as np

UNIT = 42
EAST_N = (14, 6, 6, 3, 3, 3, 2, 2, 1, 1, 1)
WEST_N = (3, 3, 1, 1, 1, 2, 2, 2, 2, 2, 3, 1, 2, 1)
N = np.array(EAST_N + WEST_N, dtype=np.int64)
EAST = np.array([True] * len(EAST_N) + [False] * len(WEST_N))
TOTAL = math.comb(25, 11)


def units(n, k):
    n = [int(x) for x in n]; k = [int(x) for x in k]
    for a, b in zip(n, k):
        if UNIT % a or not 0 <= b <= a:
            raise ValueError(f"bad cluster n={a} k={b}")
    return [b * (UNIT // a) for a, b in zip(n, k)]


def subset_sum_counts(v, m):
    """counts[s] = number of m-element subsets of v whose sum is s (exact int64)."""
    T = sum(v)
    w = np.zeros((m + 1, T + 1), dtype=np.int64)
    w[0, 0] = 1
    for x in v:
        # .copy(): the right side must be the table BEFORE this cluster is added
        w[1:, x:] += w[:-1, :T + 1 - x].copy()
    return w[m]


def exact_test_units(v, east):
    """v: integer shares in units of 1/42; east: booleans. Returns dict."""
    v = [int(x) for x in v]; east = [bool(e) for e in east]
    C = len(v); m = sum(east); r = C - m
    T = sum(v); S = sum(x for x, e in zip(v, east) if e)
    c = subset_sum_counts(v, m)
    total = math.comb(C, m)
    if int(c.sum()) != total:
        raise RuntimeError("subset counts do not add up")
    obs = C * S - m * T
    s = np.arange(T + 1, dtype=np.int64)
    count = int(c[np.abs(C * s - m * T) >= abs(obs)].sum())
    return dict(D=obs / (UNIT * m * r), sign=(obs > 0) - (obs < 0),
                count=count, total=total, p=count / total,
                label=label(count, total, obs))


def label(count, total, obs):
    """Section 6 rule; thresholds compared in integers."""
    if 100 * count <= 2 * total:                 # p <= .02
        return "holds" if obs > 0 else "reversed"
    if 10 * count >= total:                      # p >= .10
        return "not established"
    return "borderline"


def exact_test(region, n, k):
    """region: 'E'/'W' per cluster; n repertoires; k positive repertoires."""
    return exact_test_units(units(n, k), [g == "E" for g in region])


def beta_presence(rng, m_e, m_w, rho_e, rho_w, sets):
    """k_c for `sets` made-up data sets: cluster p ~ Beta(m(1-rho)/rho, (1-m)(1-rho)/rho),
    then k_c ~ Binomial(n_c, p) (= n_c independent repertoires)."""
    m = np.where(EAST, m_e, m_w); r = np.where(EAST, rho_e, rho_w)
    p = rng.beta(m * (1 - r) / r, (1 - m) * (1 - r) / r, size=(sets, len(N)))
    return rng.binomial(N, p)
