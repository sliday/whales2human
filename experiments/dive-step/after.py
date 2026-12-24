"""Checks made after the score of step.py. No verdict hangs on them.      python3 after.py test.csv.gz development.csv.gz"""
import sys

import numpy as np

import step as S


def ratio(d, i, j, near=S.NEAR, far=S.FAR, alike=False, m=None):
    """Pairs less than near apart over those expected: how often a whale leaves the surface close to another's leaving, 1 = as at any other time"""
    g = abs(d["left"][i] - d["left"][j]) / 60
    a, b = np.triu_indices(len(d["left"]), 1)
    kind = np.char.partition(d["file"], " ")[:, 0]
    o = (d["day"][a] != d["day"][b]) & (kind[a] == kind[b]) & S.both(d, a, b)
    if m is not None:
        o &= m[a] & m[b]
    h = abs(d["left"][a[o]] - d["left"][b[o]]) / 60
    c = (h < near).sum() / ((h >= near) & (h < far)).sum()
    u, k = np.unique(d["day"][i], return_inverse=True)
    x, y = np.bincount(k, g < near, len(u)), np.bincount(k, (g >= near) & (g < far), len(u)) * c
    if alike:
        w = 1 / (x + y / c)
        x, y = x * w, y * w
    r = np.random.default_rng(0).integers(len(u), size=(S.REPS, len(u)))
    q = np.percentile(x[r].sum(1) / np.maximum(y[r].sum(1), 1e-9), [2.5, 97.5])
    return x.sum() / y.sum(), q, int((g < near).sum()), len(u), (x, y, u)


def say(name, *a, **k):
    v, q, n, days, z = ratio(*a, **k)
    print(f"  {name:52s} {v:.2f} ({q[0]:.2f} to {q[1]:.2f}), {n} pairs, {days} days")
    return z


def join(*d):
    return {k: np.concatenate([x[k] for x in d]) for k in d[0]}


if __name__ == "__main__":
    test, dev = S.load(sys.argv[1]), S.load(sys.argv[2])
    i, j = S.pairs(test)
    print("How often a whale leaves the surface close to another's leaving. 1 = as at any other time")
    x, y, u = say("as planned, within 3 minutes", test, i, j)
    for n in (1, 2, 5):
        say(f"within {n} minute{'s' * (n > 1)}", test, i, j, near=float(n))
    say("against pairs 5 to 20 minutes apart, within 5", test, i, j, near=5.0)
    say("against pairs 3 to 10 minutes apart", test, i, j, far=10.0)
    say("every day alike", test, i, j, alike=True)
    one = [(x.sum() - a) / (y.sum() - b) for a, b in zip(x, y)]
    print(f"  {'one day left out':52s} {min(one):.2f} to {max(one):.2f}, most without {u[np.argmax(one)]}, least without {u[np.argmin(one)]}")
    sure = (test["first_depth"] < 300) & (test["to"] - test["from"] >= 100)
    m = sure[i] & sure[j]
    say("moment well known: first depth above 300 m, 100 s", test, i[m], j[m], m=sure)
    for lab, lo, hi in (("less than 1 km apart", 0, 1000), ("1 to 2.5 km", 1000, 2500), ("2.5 km or more", 2500, 1e9)):
        p = S.distance(test, i, j)
        m = (p >= lo) & (p < hi)
        say(lab, test, i[m], j[m])
    both = join(test, dev)
    i, j = S.pairs(both)
    say("test and development together", both, i, j)
    say("  within 1 minute", both, i, j, near=1.0)
    say("  every day alike", both, i, j, alike=True)
    p = S.distance(both, i, j)
    say("  less than 1 km apart", both, i[p < 1000], j[p < 1000])
    print("Share of the pairs less than 20 minutes apart that are less than 3 apart, by the number of pairs on that day")
    for name, d in (("test", test), ("development", dev)):
        i, j = S.pairs(d)
        g, c = abs(d["left"][i] - d["left"][j]) / 60, S.chance(d)
        _, k = np.unique(d["day"][i], return_inverse=True)
        n = np.bincount(k)[k]
        for lab, lo, hi in (("1 or 2", 1, 2), ("3 to 9", 3, 9), ("10 or more", 10, 999)):
            m = (n >= lo) & (n <= hi) & (g < S.FAR)
            print(f"  {name}, {lab:46s} {(g[m] < S.NEAR).sum()} of {m.sum()} = {(g[m] < S.NEAR).mean():.0%}, by chance {c / (1 + c):.0%}")
