"""Does a call that ends a longer silence have more clicks? See plan-4.md.

Usage: python3 -I silence.py S19A.csv S62R_DIR --planted | --real      (NumPy, pandas, xlrd)
"""
import collections
import csv
import itertools
import pathlib
import sys

import numpy as np

rng = np.random.default_rng(1)


def tags():
    """S19A: exchanges (date, start times, clicks)"""
    C = collections.defaultdict(list)
    with open(sys.argv[1]) as f:
        r = csv.reader(f)
        n = next(r).index("nClicks")
        for x in r:
            if x[4] in ("1.0", "0.0") and not (x[0] == "sw106a" and float(x[1]) > 30625):  # the tag came off there, T-298
                C[x[0][2:].lstrip("0")].append((float(x[1]), int(float(x[n]))))
    out = []
    for t, c in C.items():
        c.sort()
        s = np.array([x[0] for x in c])
        k = [0, *(np.flatnonzero(np.diff(s) > 60) + 1), len(c)]
        out += [(t[:-1], s[a:b], np.array([x[1] for x in c[a:b]], float)) for a, b in zip(k, k[1:])]
    return out


def boats():
    """S62R: the same from later.py, with the times kept"""
    src = pathlib.Path(__file__).with_name("later.py").read_text()
    a = "out.append((g, np.array([c[1] for c in calls[a:b]], float)))"
    assert a in src
    g = {"__name__": "x"}
    old, sys.argv = sys.argv, ["x", sys.argv[2]]
    exec(compile(src.replace(a, "out.append((g, s[a:b], np.array([c[1] for c in calls[a:b]], float)))"), "later.py", "exec"), g)
    E = g["load"]()[0]
    sys.argv = old
    return E


def pairs(E):
    """for each exchange without its first call: (group, log silence from the start of the call before, clicks up to 10)"""
    out = []
    for g, s, v in E:
        x, y = np.log(np.maximum(np.diff(s), 1)), np.minimum(v[1:], 10)
        if len(x) >= 8 and np.ptp(y) > 0:
            out.append((g, x, y))
    return out


def slope(P, deal=False):
    """clicks more for each doubling of the silence, within exchanges, pooled for each group"""
    d = collections.defaultdict(lambda: [0, 0])
    for g, x, y in P:
        a = x - x.mean()
        d[g][0] += a @ (rng.permutation(y) if deal else y)
        d[g][1] += a @ a
    v = np.array([(a / b * np.log(2), np.sqrt(b)) for a, b in d.values()])
    return v[:, 0], v[:, 1]


mean = lambda v, w: (v * w).sum() / w.sum()

if __name__ == "__main__":
    for word, E in (("tags of 2014 to 2016", tags()), ("boats of 2022 and 2023", boats())):
        P = pairs(E)
        x = np.exp(np.concatenate([p[1] for p in P]))
        print(f"{word}: {len(P)} exchanges, {len({p[0] for p in P})} groups, {len(x)} calls after the first; silence before a call {np.median(x):.1f} s in the median, over 10 s before {np.sum(x > 10)}")
        z = np.array([mean(*slope(P, True)) for _ in range(3000)])
        if "--planted" in sys.argv:
            for b in (0, .05, .1, .2):
                hit = np.mean([mean(*slope([(g, a, rng.permutation(y) + b * a / np.log(2)) for g, a, y in P])) > np.quantile(z, .975) for _ in range(300)])
                print(f"   {b} clicks more for each doubling: found in {100 * hit:.0f}%")
        if "--real" in sys.argv:
            v, w = slope(P)
            f = np.array(list(itertools.product((1, -1), repeat=len(v)))) @ (v * w)
            i = rng.integers(len(v), size=(4000, len(v)))
            b = (v[i] * w[i]).sum(1) / w[i].sum(1)
            print(f"   THE VOTE: {mean(v, w):+.3f} clicks for each doubling of the silence (95% over groups {np.quantile(b, .025):+.3f} to {np.quantile(b, .975):+.3f}), above zero on {(v > 0).sum()} of {len(v)}; one-sided p {(1 + (z >= mean(v, w)).sum()) / 3001:.4f} with calls dealt anew, {np.mean(f >= (v * w).sum() - 1e-12):.4f} by sign flips")
            a, y = np.concatenate([p[1] for p in P]), np.concatenate([p[2] - p[2].mean() for p in P])
            print("   clicks against the mean of the exchange, by the silence before the call: " + ", ".join(f"{n} {y[k].mean():+.2f} ({k.sum()})" for n, lo, hi in (("under 2 s", 0, 2), ("2 to 5", 2, 5), ("5 to 10", 5, 10), ("10 to 20", 10, 20), ("20 to 60", 20, 61)) if (k := (np.exp(a) >= lo) & (np.exp(a) < hi)).any()))
