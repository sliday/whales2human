"""The look at Dominica 2014 to 2016 that gave the idea, and attempts to break it. Usage: look.py S19A.csv S06_DIR S06_NEW_DIR      (NumPy, SciPy)

An exchange is a run of listed calls of any whale without a silence of 60 s, 6 calls or more. Its place is what the wearer does at the first call.
"""
import collections
import csv
import glob
import re
import sys

import numpy as np
import scipy.io

rng = np.random.default_rng(1)
C = collections.defaultdict(list)
with open(sys.argv[1]) as f:
    r = csv.reader(f)
    n = next(r).index("nClicks")
    for x in r:
        if x[4] in ("1.0", "0.0") and not (x[0] == "sw106a" and float(x[1]) > 30625):  # the tag came off there, T-298
            C[x[0][2:].lstrip("0")].append((float(x[1]), x[3], x[4] == "1.0", int(float(x[n]))))
Z = {}
for f in glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat"):
    t = re.search(r"sw\d\d_(\d+[a-z])", f)[1].lstrip("0")
    if t in C:
        m = scipy.io.loadmat(f, variable_names=["p", "fs"])
        z, fs = np.nan_to_num(m["p"].ravel()), float(m["fs"].squeeze())
        Z[t] = z[(np.arange(int(len(z) / fs)) * fs).astype(int)]


def way(t, s):
    z, s = Z[t], int(min(max(s, 10), len(Z[t]) - 11))
    return "near the surface" if z[s] < 30 else "going down" if z[s + 10] - z[s - 10] > 10 else "going up" if z[s + 10] - z[s - 10] < -10 else "level"


def exchanges(quiet=60):
    out = []
    for t, c in C.items():
        c.sort()
        cut = [0, *(np.flatnonzero(np.diff([x[0] for x in c]) > quiet) + 1), len(c)]
        out += [(t, c[a:b]) for a, b in zip(cut, cut[1:]) if b - a >= 6]
    return out


def test(word, E, first=1, change=lambda v: v):
    day, d, z = collections.defaultdict(list), [], []
    for t, e in E:
        v = change(np.array([x[3] for x in e], float))
        if len(v) < 6:
            continue
        o = np.argsort(rng.random((4000, len(v))), 1)[:, :first]
        f = lambda a: a / first - (v.sum() - a) / (len(v) - first)
        d.append(f(v[:first].sum()))
        z.append(f(v[o].sum(1)))
        day[t[:-1]].append(d[-1])
    z = np.mean(z, 0)
    m = [np.mean(k) for k in day.values()]
    print(f"{word}: {len(d)} exchanges on {len(day)} dates, {np.mean(d):+.2f} clicks, one-sided p {(1 + (z >= np.mean(d) - 1e-12).sum()) / 4001:.4f}; mean of dates {np.mean(m):+.2f}, above zero on {sum(k > 0 for k in m)}")


E = exchanges()
test("first call against the others", E)
test("   first three", E, 3)
test("   last call", [(t, e[::-1]) for t, e in E])
test("   a silence of 30 s ends an exchange", exchanges(30))
test("   a silence of 120 s", exchanges(120))
test("   clicks above 10 counted as 10", E, change=lambda v: np.minimum(v, 10))
usual = lambda v: np.bincount(v.astype(int)).argmax()
test("   without calls one click longer than the usual call of the exchange (Sharma's ornaments)", E, change=lambda v: v[v != usual(v) + 1])
test("   calls of the first caller role alone, wearer or other", [(t, [x for x in e if x[2] == e[0][2]]) for t, e in E])
for w in ("near the surface", "going down", "going up", "level"):
    k = [(t, e) for t, e in E if way(t, e[0][0]) == w]
    if len(k) >= 5:
        test(f"begins {w}", k)
        a = collections.Counter(e[0][1] for _, e in k)
        b = collections.Counter(x[1] for _, e in k for x in e[1:])
        s = sum(b.values())
        print("      first calls " + ", ".join(f"{q} {v} (later {100 * b[q] / s:.0f}%)" for q, v in a.most_common(5)))
test("begins and stays going down: only calls made on the way down", [(t, q) for t, e in E if way(t, e[0][0]) == "going down" and len(q := [x for x in e if way(t, x[0]) == "going down"]) >= 6])
