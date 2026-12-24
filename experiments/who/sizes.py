"""Are males that hunt in the same recording closer in size than males of the same days? See sizes-plan.md.   python3 sizes.py NAME [...]"""
import sys

import numpy as np

import who as W

CLOSE, DAYS, APART = 0.5, (24, 240), 12


def pairs(d, hours=DAYS[1]):
    i, j, dt, one, _ = W.relate(d, hours)
    gap = abs(d["best"][i, 0] - d["best"][j, 0])
    side = abs((d["bearing"][i] - d["bearing"][j] + 180) % 360 - 180)
    return gap, dt, one & (side > APART), one, d["week"][i], np.exp(-abs(d["pace"][i] - d["pace"][j])), side


def share(gap, m, week, close=CLOSE, reps=4000):
    """Share of pairs closer than CLOSE among those that are not one and the same spacing"""
    m = m & (gap > W.SAME)
    g = np.unique(week, return_inverse=True)[1]
    n, s = np.bincount(g[m], minlength=g.max() + 1), np.bincount(g[m], gap[m] < close, g.max() + 1)
    r = np.random.default_rng(0).integers(len(n), size=(reps, len(n)))
    return s.sum() / n.sum(), s[r].sum(1) / np.maximum(n[r].sum(1), 1), int(n.sum()), int((n > 0).sum())


def main(names):
    P = [np.concatenate(x) for x in zip(*(pairs(W.load(n)) for n in names))]
    gap, dt, one, any_one, week = P[:5]
    away = dt > DAYS[0]
    print(" and ".join(names))
    base, b0, n0, _ = share(gap, away, week)
    print(f"  closer than {CLOSE} ms: 1 to 10 days apart {base:.1%} of {n0} pairs")
    for lab, m in (("one recording, PLANNED", one), ("12 to 90 minutes apart", ~any_one & (dt > .2) & (dt < 1.5)), ("1.5 to 6 hours apart", (dt > 1.5) & (dt < 6)), ("6 to 24 hours apart", (dt > 6) & (dt < 24)),
                   ("one recording, more than 25 degrees apart", one & (P[6] > 25))):
        v, b, n, k = share(gap, m, week)
        print(f"    {lab:42s} {v:.1%} of {n} pairs in {k} weeks, more by {v - base:+.1%} ({np.percentile(b - b0, 2.5):+.1%} to {np.percentile(b - b0, 97.5):+.1%})")
    for c in (.3, 1.0, 1.5):
        v, b, *_ = share(gap, one, week, c)
        u, a, *_ = share(gap, away, week, c)
        print(f"    one recording, closer than {c} ms             {v:.1%} against {u:.1%}, more by {v - u:+.1%} ({np.percentile(b - a, 2.5):+.1%} to {np.percentile(b - a, 97.5):+.1%})")


if __name__ == "__main__":
    main(sys.argv[1:])
