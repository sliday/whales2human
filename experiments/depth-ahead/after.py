"""Tried to break the result after the score. No vote.

    python3 after.py"""
import numpy as np

import ahead as A


def line(P, d, D, m, say):
    if len(set(P.j[m])) >= 15:
        print(f"  {say}: {A.text(P.likeness(d, D, m))}")


def other_days(P, d):
    """earlier whales of a day against later whales of other days, 3 days or more apart, at the same distances"""
    W, c = P.W, np.zeros(2)
    for s in dict.fromkeys(W.dep):
        k = np.flatnonzero(W.dep == s)
        i, j = np.meshgrid(k, k, indexing="ij")
        m = (abs(W.when[i] - W.when[j]) >= 3) & (np.hypot(W.x[i] - W.x[j], W.y[i] - W.y[j]) > 1000)
        c += (d[i[m]] * d[j[m]]).sum(), (d[i[m]] ** 2 + d[j[m]] ** 2).sum() / 2
    return c[0] / c[1]


def forecast(P, d, b, D):
    """share of the squared error taken off by b times the mean of the earlier whales"""
    x, y, k = A.slope(P, d)
    n = k.max() + 1
    e, v = np.bincount(k, y ** 2 - (y - b * x) ** 2, n), np.bincount(k, y ** 2, n)
    q = np.random.default_rng(1).integers(n, size=(A.REPS, n))
    lo, hi = np.percentile(e[q].sum(1) / v[q].sum(1), [2.5, 97.5])
    return f"{e.sum() / v.sum():.0%} ({lo:.0%} to {hi:.0%}), {len(y)} later whales"


for season in ("development", "test"):
    print(season)
    for speed, spare in ((2.5, 300.0), (2.5, 800.0), (3.5, 300.0), (5.0, 300.0)):
        A.SPEED, A.SPARE = speed, spare
        P = A.Later(season)
        d, D = P.W.plain(), P.draws(A.REPS)
        line(P, d, D, np.ones(len(P.i), bool), f"farther than {speed} m/s and {spare:.0f} m")
        line(P, d, D, ~P.heavy, "    without 10 and 11 September 2018")
    A.SPEED, A.SPARE = 2.5, 300.0
    P = A.Later(season)
    W = P.W
    d, D = W.plain(), P.draws(A.REPS)
    turn = abs((W.a[P.i] - W.a[P.j] + 180) % 360 - 180)
    line(P, d, D, turn >= 45, "bearings 45 degrees apart or more, so that a wrong range cannot make two whales of one")
    line(P, d, D, (turn >= 45) & ~P.heavy, "    without 10 and 11 September 2018")
    line(P, d, D, (W.r[P.i] < 2500) & (W.r[P.j] < 2500), "both nearer than 2.5 km")
    w = np.bincount(P.day, 1 / np.bincount(P.j)[P.j])
    for n in (1, 3):
        line(P, d, D, ~np.isin(P.day, np.argsort(w)[-n:]), f"without the {n} heaviest days")
    up = [P.likeness(d, D, P.day == q)[0] for q in range(len(P.names)) if len(set(P.j[P.day == q])) >= 3]
    print(f"  days with three later whales or more: {np.sum(np.array(up) > 0)} of {len(up)} above 0")
    print(f"  whales of other days at the same distances: {other_days(P, d):+.2f}")
    n = np.bincount(P.j, minlength=len(d))
    print(f"  forecast 0.34 times the mean of the earlier whales: {forecast(P, d, 0.34, D)}")
    e = P.less_the_usual(d)
    m = np.isfinite(e)
    print(f"  metres: the later whale lies {np.median(abs(W.z[P.i] - W.z[P.j])):.0f} m from the earlier one in the middle")
