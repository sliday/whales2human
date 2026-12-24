"""Checks made after the score.

    python3 after.py held-out.csv files.csv OUT      OUT: the click tables of buoys.py detect"""
import collections
import csv
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import buoys as B
import score as Q


def lines(path):
    """Whales found in a file as it is and with the delays shuffled among its clicks: files, clicks and steady intervals of each"""
    d = np.load(path)["d"].astype(float)
    g = (d[:, 4] < 0.35) & (d[:, 3] > 0.6) & (d[:, 2] > 9)
    t, y = d[g, 0], d[g, 1]
    out = []
    for n, delay in enumerate((y, np.random.default_rng(1).permutation(y))):
        for k in B.follow(t, delay):
            k = k[np.r_[True, np.diff(t[k]) > 0.12]]
            i = B.steady(t[k])
            if len(i) >= B.LEAST:
                out.append((n, len(k), len(i)))
    return out


def moving(a, b, most=6.0, width=0.004):
    """Largest share of the clicks of b, in any 40 s, that follow a click of a by one delay that may drift by 3 ms per s, as an echo of a diving whale does"""
    top = 0.0
    for s in np.arange(max(a[0], b[0]), min(a[-1], b[-1]), 20.0):
        x, y = b[(b >= s) & (b < s + 40)], a[(a >= s - most) & (a < s + 40 + most)]
        if len(x) < 10 or len(y) < 10:
            continue
        lag, at = (y[None] - x[:, None]).ravel(), np.repeat(x - s, len(y))
        lag, at = lag[abs(lag) < most], at[abs(lag) < most]
        for drift in np.arange(-3, 3.01, 0.1) * 1e-3:
            h = np.bincount(((lag - drift * at + most + 0.2) / width).astype(int), minlength=2)
            top = max(top, (h[:-1] + h[1:]).max() / len(x))
    return top


def copies(a):
    """That share for two whales, and the same after one is moved by 13.7 s"""
    path, spans = a
    d = np.load(path)["d"].astype(float)
    g = (d[:, 4] < 0.35) & (d[:, 3] > 0.6) & (d[:, 2] > 9)
    t, y = d[g, 0], d[g, 1]
    found = [k[np.r_[True, np.diff(t[k]) > 0.12]] for k in B.follow(t, y)]
    out = []
    for one, two in spans:
        x, z = (t[next(k for k in found if abs(t[k[0]] - s) < 0.06 and abs(t[k[-1]] - e) < 0.06 and len(k) == n)] for s, e, n in (one, two))
        out.append([max(moving(x, z + m), moving(z + m, x)) for m in (0, 13.7)])
    return out


def errors(d, p, z):
    """Neighbours beyond length if part of the spread in measured length is error. Length as a straight line, the error is taken out of its variance"""
    near = np.full(len(z), np.nan)
    for k in np.unique(p):
        near[k] = np.mean([z[a if b == k else b] for a, b in p if k in (a, b)])
    k = np.flatnonzero(np.isfinite(near) & (d["clear"] == 1))
    i = np.unique(d["day"][k], return_inverse=True)[1]
    n = np.bincount(i)
    w = (np.minimum(n, Q.FULL) / n)[i]
    x, a, y = np.log(d["spacing"][k]), near[k], z[k]
    G = list(Q.draws(d["encounter"][k], 4000))

    def slope(g, true):
        v = w * g / (w * g).sum()
        X = np.c_[a, x]
        X = X - v @ X
        S = X.T @ (X * v[:, None])
        S[1, 1] *= true
        return np.linalg.solve(S, X.T @ (v * (y - v @ y)))[0] if np.linalg.det(S) > 1e-9 else np.nan

    for true in (1, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4):
        c = np.nanpercentile([slope(g, true) for g in G], [2.5, 97.5])
        print(f"    {true:.0%} of the spread in length is true: neighbours beyond length {slope(np.ones(len(k)), true):+.2f}  95% [{c[0]:+.2f}, {c[1]:+.2f}]")


def main(table, files, out):
    d = Q.read([table])
    raw = list(csv.DictReader(open(table)))
    n, steady = (np.array([int(r[k]) for r in raw]) for k in ("clicks", "steady"))
    p, y = Q.pairs(d), np.log(d["pace"])
    z = Q.centred(d, np.unique(p), y)
    again = lambda name, q: Q.line(name, d, Q.centred(d, np.unique(q), y), q)
    print("Are the whales real?")
    paths = [out / (f + ".npz") for f in np.unique(d["file"])]
    with Pool(4) as pool:
        r = np.array([x for v in pool.map(lines, paths) for x in v])
        for m, name in enumerate(("as recorded", "delays shuffled among the clicks")):
            s = r[r[:, 0] == m]
            print(f"  {name}: {len(s)} lines with a steady rhythm, {(s[:, 2] >= 0.4 * s[:, 1]).sum()} with four tenths steady intervals or more")
        for part in (0.4, 0.5, 0.6):
            again(f"steady intervals {part:.0%} or more", p[(steady[p] >= part * n[p]).all(1)])
        by = collections.defaultdict(list)
        for i, j in p:
            by[d["file"][i]].append((i, j))
        span = lambda i: (d["start"][i], d["end"][i], n[i])
        got = pool.map(copies, [(out / (f + ".npz"), [(span(i), span(j)) for i, j in v]) for f, v in by.items()])
    q, c = np.array([x for v in by.values() for x in v]), np.array([x for v in got for x in v])
    print("One whale twice? An echo from the bottom drifts when the whale dives. The plan looked for fixed delays only")
    for limit in (0.5, 0.4, 0.35):
        print(f"  {(c[:, 0] >= limit).sum()} pairs share {limit:.0%} of their clicks at a drifting delay, {(c[:, 1] >= limit).sum()} after moving one whale by 13.7 s")
        again("without them", q[c[:, 0] < limit])
    for a in (1.0, 2.0):
        again(f"at least {a:.0f} ms of delay apart", Q.pairs(d, a))
    print("One encounter alone?")
    for e in np.unique(d["encounter"][p[:, 0]]):
        again(f"without encounter {e}", p[d["encounter"][p[:, 0]] != e])
    print("Which whales?")
    count = np.array([(d["file"] == f).sum() for f in d["file"]])
    for lo, hi in ((2, 3), (4, 99)):
        again(f"{lo} to {hi} whales in the file" if hi < 99 else f"{lo} whales in the file or more", p[(count[p[:, 0]] >= lo) & (count[p[:, 0]] <= hi)])
    k, r = np.unique(p), y.copy()
    for s in np.unique(d["survey"][k]):
        m = k[d["survey"][k] == s]
        X = np.c_[np.ones(len(m)), np.log(count[m])]
        r[m] = y[m] - X @ np.linalg.lstsq(X, y[m], rcond=None)[0]
    Q.line("number of whales taken out", d, Q.centred(d, k, r), p)
    clear = d["clear"] == 1
    q = p[clear[p].all(1)]
    Q.line("likeness of pulse spacing", d, Q.centred(d, np.unique(q), np.log(d["spacing"])), q)
    r = np.random.default_rng(0)
    gap = abs(y[p[:, 0]] - y[p[:, 1]])
    i, j = r.choice(k, 40000), r.choice(k, 40000)
    other = (d["survey"][i] == d["survey"][j]) & (d["encounter"][i] != d["encounter"][j])
    days, at = np.unique(d["day"][p[:, 0]], return_inverse=True)
    print(f"  typical difference in pace: {np.expm1(np.median([np.median(gap[at == m]) for m in range(len(days))])):.0%} for whales heard together (middle of the days), "
          f"{np.expm1(np.median(abs(y[i] - y[j])[other])):.0%} for whales of other encounters")
    for lo, hi in ((1, 1), (2, 3), (4, 99)):
        m = clear & (count >= lo) & (count <= hi)
        print(f"  {lo} to {hi} whales in the file: spacing {np.median(d['spacing'][m]):.1f} ms, pace {np.median(d['pace'][m]):.2f} s, {m.sum()} whales with a clear spacing, {len(np.unique(d['encounter'][m]))} encounters")
    m = np.flatnonzero(steady >= 0.4 * n)
    g = np.unique(d["day"][m], return_inverse=True)[1]
    own = lambda v: v - (np.bincount(g, v) / np.bincount(g))[g]
    a, b = own(np.log(count[m])), own(y[m])
    print(f"  within one day of an encounter the pace changes by {2 ** (a @ b / (a @ a)) - 1:+.0%} when the number of whales in the file doubles")
    small = d["clear"] * (d["spacing"] < 5) == 1
    again("both with a clear spacing below 5 ms", p[small[p].all(1)])
    print("How long does it last? Whales of the same encounter, every one with company, z as in the score")
    for lo, hi in ((0.05, 1.5), (1.5, 6), (6, 24), (24, 240)):
        q = np.array([(i, j) for i in k for j in k if i < j and d["encounter"][i] == d["encounter"][j] and lo <= abs(d["hour"][i] - d["hour"][j]) < hi], int).reshape(-1, 2)
        Q.line(f"{lo} to {hi} hours apart", d, z, q)
    print("What if the measured length is partly wrong?")
    errors(d, p, z)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]))
