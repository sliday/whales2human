"""Chosen AFTER the score. Where and when are the listener's calls missing?

usage: python3 -I after.py BOINGS_CSV      (needs boing.py beside it, numpy)
"""
import os, sys
from datetime import datetime
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boing as b

W = (10, 30)                      # seconds after arrival, read off the first look at the table
BASE = (120, 300)                 # chance level: the same listener 2 to 5 minutes away, both sides
KIND = ["slow listener, slow neighbour", "slow listener, fast neighbour",
        "fast listener, slow neighbour", "fast listener, fast neighbour"]


def rows(tr, pr, speed=b.C, window=W, lo=0, hi=90):
    """per arrival: observed, due, day, distance, kind, listener, neighbour"""
    pace = [np.searchsorted(t, t + 320) - np.searchsorted(t, t - 320) for t, _, _ in tr]
    out = []
    for i, j, d in pr:
        ta, tb = tr[i][0], tr[j][0]
        real = tb + d / b.C       # who qualifies never depends on the speed tried
        k = (real - 320 >= ta[0]) & (real + 320 <= ta[-1]) & (d >= lo) & (d < hi)
        if not k.any():
            continue
        F = lambda z: np.searchsorted(ta, z)
        a, r = tb[k] + d[k] / speed, real[k]
        o = F(a + window[1]) - F(a + window[0])
        e = (F(r + BASE[1]) - F(r + BASE[0]) + F(r - BASE[0]) - F(r - BASE[1])) * (window[1] - window[0]) / (2 * (BASE[1] - BASE[0]))
        fast = (F(r + 320) - F(r - 320)) >= 8
        out.append(np.c_[o, e, r // 86400, d[k], 2 * fast + (pace[j][k] >= 9), np.full(len(o), i), np.full(len(o), j)])
    return np.concatenate(out)


def r3(q, rng, n=2000):
    days, k = np.unique(q[:, 2], return_inverse=True)
    o, e = np.bincount(k, q[:, 0]), np.bincount(k, q[:, 1])
    M = rng.multinomial(len(days), np.full(len(days), 1 / len(days)), n).astype(float)
    x = (M @ o) / (M @ e)
    return f"{o.sum():.0f} / {e.sum():.0f} = {o.sum() / e.sum():.2f} ({np.percentile(x, 2.5):.2f} to {np.percentile(x, 97.5):.2f}), {len(days)} days"


def main(path):
    rng = np.random.default_rng(1)
    tr = b.load(path)
    pr = b.pairs(tr)
    q = rows(tr, pr)
    bands = ((5, 10), (10, 20), (20, 30), (30, 45), (45, 60), (60, 90))
    print("1. calls 10 to 30 s after arrival, observed / due")
    for k in range(4):
        print(KIND[k])
        for lo, hi in bands:
            print(f"   {lo}-{hi} km: {r3(q[(q[:, 4] == k) & (q[:, 3] >= lo) & (q[:, 3] < hi)], rng)}")
    print("2. does it follow the arrival? slow with slow, 10 to 60 km, same 20 s window, arrival worked out with other speeds")
    pick = lambda z: z[(z[:, 4] == 0) & (z[:, 3] >= 10) & (z[:, 3] < 60)]
    for s in (.75, 1, 1.25, 1.4, 1.5, 1.6, 1.75, 2, 3, 6, 1e9):
        z = pick(rows(tr, pr, speed=s))
        print(f"   {s if s < 100 else 'at once'} km/s: {z[:, 0].sum() / z[:, 1].sum():.3f}")
    print("   best window start for each distance, seconds after the neighbour CALLED (steps of 1 s)")
    for lo, hi in ((10, 15), (15, 20), (20, 25), (25, 30), (30, 35), (35, 40), (40, 45), (45, 55)):
        best = min(((lambda z: z[:, 0].sum() / z[:, 1].sum())(
            (lambda y: y[(y[:, 4] == 0)])(rows(tr, pr, speed=1e9, window=(s, s + 20), lo=lo, hi=hi))), s) for s in range(0, 91, 1))
        m = pick(q)
        m = m[(m[:, 3] >= lo) & (m[:, 3] < hi), 3].mean() if hi <= 60 else 0
        print(f"   {lo}-{hi} km (mean {m:.1f}, travel {m / 1.5:.0f} s): lowest from {best[1]} s, ratio {best[0]:.2f}")
    print("3. slow with slow, 10 to 45 km")
    z = q[(q[:, 4] == 0) & (q[:, 3] >= 10) & (q[:, 3] < 45)]
    print("   all:", r3(z, rng))
    yr = np.array([(lambda t: t.year + (t.month > 7))(datetime.fromtimestamp(x * 86400 + 43200)) for x in z[:, 2]])
    for y in np.unique(yr):
        print(f"   season ending {y}:", r3(z[yr == y], rng))
    days, k = np.unique(z[:, 2], return_inverse=True)
    o, e = np.bincount(k, z[:, 0]), np.bincount(k, z[:, 1])
    m = e >= 10
    print(f"   days with at least 10 calls due: {m.sum()}, fewer than due on {(o < e)[m].sum()}")
    top = np.argmax(e - o)
    print("   without the day that carries most:", r3(z[z[:, 2] != days[top]], rng))
    print("   listeners:", len(np.unique(z[:, 5])))
    print("4. lost by the finder or put off by the whale? slow with slow, 10 to 45 km. A call was due (last call + usual gap)")
    print("   10 to 30 s after arrival; how long was the gap, in usual gaps? Compared with calls due 120 to 300 s from an arrival")
    H, G = [], []
    pace = [np.searchsorted(t, t + 320) - np.searchsorted(t, t - 320) for t, _, _ in tr]
    for i, j, d in pr:
        ta, tb = tr[i][0], tr[j][0]
        g = np.diff(ta)
        if len(g) < 5 or not ((d >= 10) & (d < 45)).any():
            continue
        near = np.array(
                        [np.median(np.r_[g[max(k - 2, 0):k], g[k + 1:k + 3]]) for k in range(len(g))])
        a = (tb + d / b.C)[(d >= 10) & (d < 45) & (pace[j] < 9)]
        a = a[(a > ta[0] + 320) & (a < ta[-1] - 320)]
        slow = near > 180
        due = ta[:-1] + near
        for s, dest in ((0, H), *((x, G) for x in (-300, -240, -180, 180, 240, 300))):
            if not len(a):
                continue
            n = np.searchsorted(a + s + 30, due, side="right") < np.searchsorted(a + s + 10, due, side="right")
            dest.append((g / near)[n & slow])
    H, G = np.concatenate(H), np.concatenate(G)
    cut = [0, .5, .8, .95, 1.05, 1.2, 1.5, 1.8, 2.2, 99]
    h, g = np.histogram(H, cut)[0], np.histogram(G, cut)[0]
    print("   usual gaps    ", " ".join(f"{x:>6}" for x in cut[:-1]), "and over")
    print("   call due after a heard one", len(H), " ".join(f"{x:6.3f}" for x in h / h.sum()), f"median {np.median(H):.3f}")
    print("   call due elsewhere        ", len(G), " ".join(f"{x:6.3f}" for x in g / g.sum()), f"median {np.median(G):.3f}")
    print("5. the same number on tracks moved in time (no link), 10 to 45 km, slow with slow, 40 runs")
    v = []
    for _ in range(40):
        t2 = b.moved(tr, rng)
        y = rows(t2, b.pairs(t2), lo=10, hi=45)
        y = y[y[:, 4] == 0]
        v.append(y[:, 0].sum() / y[:, 1].sum())
    print(f"   mean {np.mean(v):.3f}, lowest {min(v):.3f}, highest {max(v):.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
