"""Post-score. How much movement do two particular links require?"""
import numpy as np

from clocks import limits


def difference(d0, d1, s, q, drift, error):
    """Lower bound (m) on D0 minus D1. D spans two receipt positions.
    Require B at 0. At 1 let s = 1 for A and -1 for B.
    drift bounds the change in q (seconds) between the two B marks.
    q is a bound at 1, upper for s = 1, lower for s = -1.
    """
    eta = 20/(1400-15)
    # First write both distances at an arbitrary common value of q1.
    # The bound on the DIFFERENCE has slope -1400-1600*s in q1.
    x0 = -d0-q-drift
    x1 = s*(d1+q)
    low = 1400*(x0-2*error) - 200*eta
    high = 1600*(x1+2*error+eta) + 1400*eta
    return low-high


def movement(ids, wins, t, d, ms=1, ppm=50, exempt=None):
    """No assumed absolute offset, no use of any other movements to fit a clock."""
    i, j = ids.index(30), ids.index(31)
    if not len(wins) or not wins[:, i].all():
        print('No common requirement for B on 30')
        return
    f, e = ppm/1e6, ms/1000
    lo, hi = limits(d, ms)
    if exempt is not None:
        assert exempt not in (i, j)
        lo[exempt], hi[exempt] = -np.inf, np.inf
    # Largest U31 among the B30/A31 lists. Smallest L31 among B30/B31.
    # Each list gets its own bound from *all* its one-sided constraints.
    allowance = f*abs(t-t[j])
    dt_b = abs(t[j]-t[i])
    dt_a = abs(t[j]-d[j]-t[i]+d[i])
    seconds = dt_a + (1+f)*dt_b + 4*e
    print('30 to 31: two elapsed intervals, sum with allowances',
          np.round([dt_a, dt_b, seconds], 6))
    for who in (0, 1):
        subset = wins[wins[:, j] == who]
        if not len(subset):
            continue
        if who:
            q = np.where(~subset, lo-allowance, -np.inf).max(axis=1).min()
        else:
            q = np.where(subset, hi+allowance, np.inf).min(axis=1).max()
        assert np.isfinite(q)
        change = difference(d[i], d[j], 1-2*who, q, f*dt_b, e)
        print('  caller on 31, lists, limiting q (s), distance fall (m), speed bound (m/s)',
              'ab'[who], len(subset), np.round([q, max(0, change), max(0, change)/seconds], 7))
