"""The planned test of depth-elsewhere again, with pairs that surely are two whales. After the score.

    python3 same_time.py"""
import csv

import numpy as np

import whales as E

SITES = {"Savannah Deep and Wilmington": ("sav", "wil"), "Blake Escarpment": ("ble",)}
REPS = 4000


def alike(W, d, m):
    m = m & np.isfinite(d[W.i]) & np.isfinite(d[W.j])
    i, j, f = W.i[m], W.j[m], W.file[W.i[m]]
    w = np.zeros(len(i))
    for q in dict.fromkeys(f):                          # every whale weighs one
        k = f == q
        w[k] = len(np.unique(np.r_[i[k], j[k]])) / k.sum()
    u, k = np.unique(W.day[i], return_inverse=True)
    c, v = np.bincount(k, w * d[i] * d[j]), np.bincount(k, w * (d[i] ** 2 + d[j] ** 2) / 2)
    q = np.random.default_rng(0).integers(len(u), size=(REPS, len(u)))
    lo, hi = np.percentile(c[q].sum(1) / v[q].sum(1), [2.5, 97.5])
    return f"{c.sum() / v.sum():+.2f} ({lo:+.2f} to {hi:+.2f}), {len(i)} pairs on {len(u)} days"


rows = list(csv.DictReader(open("whales.csv")))
for say, sites in SITES.items():
    r = [q for q in rows if q["deployment"][:3] in sites]
    W = E.Whales([(q["deployment"], q["file"], float(q["depth"]), float(q["range"]), float(q["bearing"])) for q in r])
    a, b = np.array([(float(q["first"]), float(q["last"])) for q in r]).T
    both = np.minimum(b[W.i], b[W.j]) - np.maximum(a[W.i], a[W.j])
    apart = np.hypot(W.x[W.i] - W.x[W.j], W.y[W.i] - W.y[W.j])
    d, e = W.plain(), W.strangers(W.plain())
    one = (both <= 0) & (apart < 3.0 * np.maximum(-both, 0) + 300)
    print(say)
    for name, m in (("all pairs", both > -1e9), ("could be one whale heard twice, 3 m/s and 300 m", one), ("all others", ~one), ("both click at the same time for 30 s", both >= 30)):
        if m.sum() > 5:
            print(f"  {name}: {alike(W, d, m)}; less strangers at the spot {alike(W, e, m)}")
