"""Does the first call foretell how long an exchange will be? See plan.md.

Usage: python3 -I score.py S19A.csv S06_DIR S06_NEW_DIR --planted | --real      (NumPy, SciPy)
"""
import collections
import csv
import glob
import re
import sys

import numpy as np
import scipy.io

rng = np.random.default_rng(1)
QUIET = 60  # s of silence that ends an exchange


def load():
    """exchanges: (tag, place of the wearer at the first call, clicks of the first call up to 10, log number of calls in the exchange, the first one counted, type of the first call)"""
    C, Z = collections.defaultdict(list), {}
    with open(sys.argv[1]) as f:
        r = csv.reader(f)
        n = next(r).index("nClicks")
        for x in r:
            if x[4] in ("1.0", "0.0") and not (x[0] == "sw106a" and float(x[1]) > 30625):  # the tag came off there, T-298
                C[x[0][2:].lstrip("0")].append((float(x[1]), min(int(float(x[n])), 10), x[3]))
    for f in glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat"):
        t = re.search(r"sw\d\d_(\d+[a-z])", f)[1].lstrip("0")
        if t in C:
            m = scipy.io.loadmat(f, variable_names=["p", "fs"])
            z, fs = np.nan_to_num(m["p"].ravel()), float(m["fs"].squeeze())
            Z[t] = z[(np.arange(int(len(z) / fs)) * fs).astype(int)]
    out = []
    for t, c in C.items():
        if t not in Z:
            continue
        c.sort()
        s = np.array([x[0] for x in c])
        cut = [0, *(np.flatnonzero(np.diff(s) > QUIET) + 1), len(c)]
        for a, b in zip(cut, cut[1:]):
            i = int(min(max(s[a], 10), len(Z[t]) - 11))
            v = Z[t][i + 10] - Z[t][i - 10]
            place = "surface" if Z[t][i] < 30 else "down" if v > 10 else "up or level"
            out.append((t, place, c[a][1], np.log(b - a), c[a][2]))
    return out


def tie(E, x=None):
    """slope of the log number of calls on the clicks of the first call, within date and place, every exchange with the same weight"""
    x = np.array([e[2] for e in E], float) if x is None else x
    y = np.array([e[3] for e in E])
    k = np.array([e[0][:-1] + e[1] for e in E])
    c = lambda v: v - np.array([v[k == q].mean() for q in k])
    a, b = c(x), c(y)
    return a @ b / (a @ a)


def deal(E):
    """first calls dealt anew among the exchanges of one date and place"""
    x = np.array([e[2] for e in E], float)
    k = np.array([e[0][:-1] + e[1] for e in E])
    for q in np.unique(k):
        i = np.flatnonzero(k == q)
        x[i] = x[rng.permutation(i)]
    return x


if __name__ == "__main__":
    E = load()
    n = np.exp([e[3] for e in E])
    print(f"{len(E)} exchanges of {len({e[0] for e in E})} tags on {len({e[0][:-1] for e in E})} dates; calls in one: median {np.median(n):.0f}, a quarter above {np.quantile(n, .75):.0f}, one call alone {np.sum(n < 1.5)}; places {dict(collections.Counter(e[1] for e in E))}; first call of 6 clicks or more {np.mean([e[2] >= 6 for e in E]) * 100:.0f}%")
    z = np.array([tie(E, deal(E)) for _ in range(5000)])
    if "--planted" in sys.argv:
        y0 = np.array([e[3] for e in E])
        for b in (0, .05, .1, .15, .2):
            hit = 0
            for _ in range(400):
                x = deal(E)
                F = [(e[0], e[1], v, y + b * v) for e, v, y in zip(E, x, y0)]
                hit += tie(F) > np.quantile(z, .9875)
            print(f"each click more in the first call makes the exchange {100 * (np.exp(b) - 1):.0f}% longer: found in {hit / 4:.0f}%")
    if "--real" in sys.argv:
        b = tie(E)
        dates = sorted({e[0][:-1] for e in E})
        one = [tie([e for e in E if e[0][:-1] != d]) for d in dates]
        print(f"THE VOTE: each click more in the first call goes with an exchange {100 * (np.exp(b) - 1):+.1f}% longer (chance from {100 * (np.exp(np.quantile(z, .025)) - 1):+.1f} to {100 * (np.exp(np.quantile(z, .975)) - 1):+.1f}), two-sided p {(1 + (np.abs(z - z.mean()) >= abs(b - z.mean())).sum()) / 5001:.4f}; one date left out {100 * (np.exp(min(one)) - 1):+.1f} to {100 * (np.exp(max(one)) - 1):+.1f}")
        for p in ("surface", "down", "up or level"):
            q = [e for e in E if e[1] == p]
            lo, hi = ([np.exp(e[3]) for e in q if (e[2] >= 6) == w] for w in (False, True))
            print(f"   {p}: first call of 5 clicks or fewer, median {np.median(lo):.0f} calls ({len(lo)}); 6 or more, {np.median(hi):.0f} ({len(hi)})")
