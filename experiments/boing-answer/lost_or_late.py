"""Chosen AFTER the score. Are the missing calls lost by the finder, or put off by the whale?

A lost call leaves a gap of two usual gaps. A call put off by half a minute leaves a slightly longer one.
usage: python3 -I lost_or_late.py BOINGS_CSV      (needs boing.py beside it, numpy)
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boing as b

LO, HI = 10, 45
SHIFT = (-300, -240, -180, 180, 240, 300)


def pace(t):
    return np.searchsorted(t, t + 320) - np.searchsorted(t, t - 320)


def slow_neighbours(tr, pr):
    """for each listener: [(neighbour's call times, travel times)] for calls of slow neighbours 10 to 45 km away"""
    p = [pace(t) for t, _, _ in tr]
    out = {}
    for i, j, d in pr:
        m = (d >= LO) & (d < HI) & (p[j] < 9)
        if m.any():
            out.setdefault(i, []).append((tr[j][0][m], d[m] / b.C))
    return out


def gaps(tr, near, zone):
    """share of double gaps among calls due in the zone and among calls due elsewhere; day-wise range of the difference"""
    rows = []
    for i, lst in near.items():
        t = tr[i][0]
        g = np.diff(t)
        if len(g) < 5:
            continue
        use = np.array([np.median(np.r_[g[max(k - 2, 0):k], g[k + 1:k + 3]]) for k in range(len(g))])
        due, ok = t[:-1] + use, use > 180
        for call, trip in lst:
            for s in (0, *SHIFT):
                z = call + s
                a, e = (z + trip + 10, z + trip + 30) if zone == "heard" else (z - trip, z + trip)
                k = (a > t[0]) & (e < t[-1])
                a, e = np.sort(a[k]), np.sort(e[k])
                n = (np.searchsorted(a, due, side="right") > np.searchsorted(e, due, side="right")) & ok
                q = (g / use)[n]
                rows.append(np.c_[due[n] // 86400, np.full(len(q), s == 0), (q > 1.05) & (q < 1.5), (q >= 1.6) & (q < 2.4)])
    r = np.concatenate(rows)
    days, k = np.unique(r[:, 0], return_inverse=True)
    T = np.array([[np.bincount(k, (r[:, 1] == f) * w, len(days)) for w in (np.ones(len(r)), r[:, 2], r[:, 3])] for f in (1, 0)])
    rng = np.random.default_rng(3)
    M = rng.multinomial(len(days), np.full(len(days), 1 / len(days)), 1000).astype(float)
    f = lambda c: (T[0, c].sum() / T[0, 0].sum(), T[1, c].sum() / T[1, 0].sum(),
                   *np.percentile((M @ T[0, c]) / (M @ T[0, 0]) - (M @ T[1, c]) / (M @ T[1, 0]), [2.5, 97.5]))
    return int(T[0, 0].sum()), f(1), f(2)


def hit(tr, near, rng, share, how, zone):
    """on tracks without a link: calls of slow listeners in the zone are lost, or put off by 10 to 60 s"""
    new = list(tr)
    for i, lst in near.items():
        t, x, y = tr[i]
        slow, m = pace(t) < 9, np.zeros(len(t), bool)
        for call, trip in lst:
            a, e = (call + trip + 10, call + trip + 30) if zone == "heard" else (call - trip, call + trip)
            m |= np.searchsorted(np.sort(a), t, side="right") > np.searchsorted(np.sort(e), t, side="right")
        m &= slow & (rng.random(len(t)) < share)
        m[0] = m[-1] = False
        if how == "lost":
            new[i] = (t[~m], x[~m], y[~m])
        else:
            u = t + m * rng.uniform(10, 60, len(t))
            k = np.argsort(u)
            new[i] = (u[k], x[k], y[k])
    return new


def show(name, r):
    n, late, two = r
    print(f"{name}: calls due {n}; gap 1.05 to 1.5 usual {late[0]:.3f}, elsewhere {late[1]:.3f} (difference {late[2]:+.3f} to {late[3]:+.3f}); "
          f"gap 1.6 to 2.4 usual {two[0]:.3f}, elsewhere {two[1]:.3f} (difference {two[2]:+.3f} to {two[3]:+.3f})", flush=True)


def zone_ratio(tr, pr):
    """neither has heard the other: calls less than the travel time apart, by pace of the two"""
    p = [pace(t) for t, _, _ in tr]
    O, E = np.zeros(4), np.zeros(4)
    for i, j, d in pr:
        t, u = tr[i][0], tr[j][0]
        trip = d / b.C
        k = (u - 400 >= t[0]) & (u + 400 <= t[-1]) & (d >= LO) & (d < HI)
        if not k.any():
            continue
        F = lambda z: np.searchsorted(t, z)
        u, w = u[k], trip[k]
        o = F(u + w) - F(u - w)
        e = np.mean([F(u + s + w) - F(u + s - w) for s in np.r_[-300:-119:20, 120:301:20]], axis=0)
        c = 2 * ((F(u + 320) - F(u - 320)) >= 8) + (p[j][k] >= 9)
        O += np.bincount(c, o, 4)
        E += np.bincount(c, e, 4)
    print("neither has heard the other, 10 to 45 km, observed / due: " + "; ".join(
        f"{n} {o:.0f} / {e:.0f} = {o / e:.2f}" for n, o, e in zip(("slow-slow", "slow-fast", "fast-slow", "fast-fast"), O, E)))


if __name__ == "__main__":
    tr = b.load(sys.argv[1])
    pr = b.pairs(tr)
    near = slow_neighbours(tr, pr)
    zone_ratio(tr, pr)
    show("REAL, 10 to 30 s after a heard call", gaps(tr, near, "heard"))
    show("REAL, neither has heard the other", gaps(tr, near, "unheard"))
    rng = np.random.default_rng(4)
    for zone, share in (("heard", .35), ("unheard", .25)):
        for how in ("lost", "late"):
            t2 = b.moved(tr, rng)
            n2 = slow_neighbours(t2, b.pairs(t2))
            show(f"made up, {share:.0%} {how}, {zone} zone", gaps(hit(t2, n2, rng, share, how, zone), n2, zone))
