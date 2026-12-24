"""Do series shorten with depth, and more so before announced pauses? See plan-5.md.

Usage: python3 -I experiments/late-click/air.py clall.txt ListOfTagsUsed.txt --planted | --real
"""
import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1], sep=" ", index_col=None)
place = pd.read_csv(sys.argv[2], sep=r"\s+").set_index("tag").location
rng, parts = np.random.default_rng(1), []
for tag, q in d.groupby("tag"):
    q = q.sort_values("sss")
    t, z = q.sss.values, q.z.values
    g = np.diff(t)
    n = len(g)
    ok = (g >= .2) & (g <= 2.5)
    run = np.arange(n) - np.maximum.accumulate(np.where(ok, -1, np.arange(n)))
    e = np.flatnonzero((g >= 3) & (np.r_[0, run[:-1]] >= 21))
    e = e[(e > 25) & (z[e] > 100)]
    if len(e) < 10:
        continue
    last = np.log(g[e - 1] / np.median(np.stack([g[e - k] for k in range(2, 7)]), 0))
    back = np.searchsorted(t, t[e] - 20)
    speed = (z[e] - z[back]) / np.maximum(t[e] - t[back], 1)
    pace = np.log([np.median(g[i - run[i - 1]:i]) for i in e])
    parts.append(pd.DataFrame(dict(tag=tag, block=f"{place.get(tag, tag[:2])}{tag[:4]}", length=np.log(run[e - 1] + 1), press=np.log(1 + z[e] / 10), speed=speed, fast=speed ** 2, pace=pace,
                                   late=(last > np.log(1.05)) & (last < np.log(1.4)), even=np.abs(last) < np.log(1.02))))
r = pd.concat(parts, ignore_index=True)
r = r[(r.late | r.even) & np.isfinite(r[["length", "press", "speed", "pace"]]).all(axis=1)]
code = pd.factorize(r.block)[0]
tag = pd.factorize(r.tag)[0]


def slopes(y, w):
    """Slope for announced, for abrupt. Levels for tag and kind, common terms for speed and pace. w: weights of rows."""
    k = tag * 2 + r.late.values
    x = np.c_[r.press * r.late, r.press * r.even, r.speed, r.fast, r.pace].astype(float)
    s = np.bincount(k, w)
    s[s == 0] = 1
    c = lambda v: v - (np.bincount(k, w * v) / s)[k]
    X, Y = np.stack([c(x[:, i]) for i in range(5)], 1), c(y)
    b = np.linalg.solve((X * w[:, None]).T @ X, X.T @ (w * Y))
    return b[:2]


def draws(y, n):
    out = []
    for _ in range(n):
        w = np.bincount(rng.integers(code.max() + 1, size=code.max() + 1), minlength=code.max() + 1)[code].astype(float)
        out.append(slopes(y, w))
    return np.array(out)


y, one = r.length.values, np.ones(len(r))
print(f"pauses below 100 m: announced {r.late.sum()}, abrupt {r.even.sum()}, tags {r.tag.nunique()}, place-years {code.max() + 1}, depth quartiles {np.round((np.exp(r.press) - 1).quantile([.25, .5, .75]) * 10).tolist()} m")
if "--planted" in sys.argv:
    spread = draws(rng.permutation(y), 300)
    # kinds dealt anew inside a tag, so no true difference is left; then announced series get a slope of -0.2 more
    late = r.late.values.copy()
    for t in np.unique(tag):
        i = np.flatnonzero(tag == t)
        late[i] = late[rng.permutation(i)]
    for extra in (0, -.1, -.2):
        r["late"], r["even"] = late, ~late
        fake = y + extra * (r.press - r.press.groupby(r.tag).transform("mean")).values * late
        b = draws(fake, 400)
        diff = b[:, 0] - b[:, 1]
        print(f"planted {extra:+.1f}: difference {slopes(fake, one)[0] - slopes(fake, one)[1]:+.3f}, 97.5% interval {np.quantile(diff, .0125):+.3f} to {np.quantile(diff, .9875):+.3f}")
    sys.exit()
b, s = draws(y, 3000), slopes(y, one)
for name, v, x in (("announced", b[:, 0], s[0]), ("abrupt", b[:, 1], s[1]), ("announced minus abrupt", b[:, 0] - b[:, 1], s[0] - s[1])):
    print(f"slope of ln clicks on ln pressure, {name:23} {x:+.3f} (97.5% {np.quantile(v, .0125):+.3f} to {np.quantile(v, .9875):+.3f})  = {100 * (2 ** x - 1):+.0f}% clicks at twice the pressure")
