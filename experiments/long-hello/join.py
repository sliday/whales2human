"""Does another whale join sooner after a long first call? See plan-3.md.

Usage: python3 -I join.py S19A.csv S06_DIR S06_NEW_DIR --planted | --real      (NumPy, SciPy)
"""
import collections
import csv
import glob
import itertools
import re
import sys

import numpy as np
import scipy.io

rng = np.random.default_rng(1)
LONG, END = 7, 60


def load():
    """exchanges: (date, place, long first call, log seconds from the end of the first call to the first call of another whale, up to 60)"""
    C, Z = collections.defaultdict(list), {}
    with open(sys.argv[1]) as f:
        r = csv.reader(f)
        h = next(r)
        n, w = h.index("nClicks"), h.index("Whale")
        for x in r:
            if x[4] in ("1.0", "0.0") and not (x[0] == "sw106a" and float(x[1]) > 30625):  # the tag came off there, T-298
                C[x[0][2:].lstrip("0")].append((float(x[1]), float(x[2]), x[w], int(float(x[n]))))
    for f in glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat"):
        t = re.search(r"sw\d\d_(\d+[a-z])", f)[1].lstrip("0")
        if t in C:
            m = scipy.io.loadmat(f, variable_names=["p", "fs"])
            z, fs = np.nan_to_num(m["p"].ravel()), float(m["fs"].squeeze())
            Z[t] = z[(np.arange(int(len(z) / fs)) * fs).astype(int)]
    out = []
    for t, c in C.items():
        c.sort()
        s = np.array([x[0] for x in c])
        for a in [0, *(np.flatnonzero(np.diff(s) > END) + 1)]:
            if s[a] < END:  # the silence before it is not known
                continue
            i = int(min(max(s[a], 10), len(Z[t]) - 11))
            v = Z[t][i + 10] - Z[t][i - 10]
            place = "surface" if Z[t][i] < 30 else "down" if v > 10 else "up or level"
            o = next((x[0] for x in c[a + 1:] if x[2] != c[a][2]), 1e9) - s[a] - c[a][1]
            out.append((t[:-1], place, c[a][3] >= LONG, np.log(np.clip(o, .5, END))))
    return out


def by_date(E, x=None):
    """for each date: seconds to join after a long first call less after a shorter one (logarithm), within places, weighted by their size"""
    x = np.array([e[2] for e in E]) if x is None else x
    y, k = np.array([e[3] for e in E]), np.array([e[0] + "|" + e[1] for e in E])
    d = collections.defaultdict(list)
    for q in np.unique(k):
        i = k == q
        a, b = y[i & x], y[i & ~x]
        if len(a) and len(b):
            d[q.split("|")[0]].append((a.mean() - b.mean(), len(a) * len(b) / (len(a) + len(b))))
    return {q: (np.average([v for v, _ in z], weights=[w for _, w in z]), sum(w for _, w in z)) for q, z in d.items()}


def pooled(d):
    v = np.array(list(d.values()))
    return (v[:, 0] * v[:, 1]).sum() / v[:, 1].sum()


def deal(E):
    x, k = np.array([e[2] for e in E]), np.array([e[0] + "|" + e[1] for e in E])
    for q in np.unique(k):
        i = np.flatnonzero(k == q)
        x[i] = x[rng.permutation(i)]
    return x


if __name__ == "__main__":
    E = load()
    d = by_date(E)
    y = np.array([e[3] for e in E])
    print(f"{len(E)} exchanges after a silence of {END} s, {sum(e[2] for e in E)} begin with {LONG} clicks or more; another whale calls within {END} s in {100 * np.mean(y < np.log(END)):.0f}%, after {np.exp(np.median(y)):.0f} s in the median; {len(d)} dates have both kinds in one place")
    z = np.array([pooled(by_date(E, deal(E))) for _ in range(5000)])
    if "--planted" in sys.argv:
        for f in (1, .7, .5, .35):
            hit = 0
            for _ in range(300):
                x = deal(E)
                F = [(e[0], e[1], v, np.clip(e[3] + np.log(f) * v, np.log(.5), np.log(END))) for e, v in zip(E, x)]
                hit += pooled(by_date(F)) < np.quantile(z, .025)
            print(f"another whale joins in {f} of the time after a long first call: found in {hit / 3:.0f}%")
    if "--real" in sys.argv:
        m, v = pooled(d), np.array([a * w for a, w in d.values()])
        f = np.array(list(itertools.product((1, -1), repeat=len(v)))) @ v
        print(f"THE VOTE: after a long first call another whale joins in {np.exp(m):.2f} of the time (chance from {np.exp(np.quantile(z, .025)):.2f} to {np.exp(np.quantile(z, .975)):.2f}); one-sided p for sooner {(1 + (z <= m).sum()) / 5001:.4f} with first calls dealt anew, {np.mean(f <= v.sum() + 1e-12):.4f} by sign flips over dates; sooner on {sum(a < 0 for a, _ in d.values())} of {len(d)}")
        for p in ("surface", "down", "up or level"):
            for w, k in (("long", True), ("shorter", False)):
                q = np.array([e[3] for e in E if e[1] == p and e[2] == k])
                if len(q):
                    print(f"   {p}, {w} first call: {len(q)} exchanges, joined in {100 * np.mean(q < np.log(END)):.0f}%, median {np.exp(np.median(q)):.1f} s")
