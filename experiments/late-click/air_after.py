"""After the fifth score: which series, which phase, which sea? Exploration.

Usage: python3 -I experiments/late-click/air_after.py clall.txt ListOfTagsUsed.txt
"""
import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1], sep=" ", index_col=None)
place = pd.read_csv(sys.argv[2], sep=r"\s+").set_index("tag").location
rng, parts = np.random.default_rng(2), []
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
    start = e - run[e - 1] - 1  # the gap that broke off before the series
    last = np.log(g[e - 1] / np.median(np.stack([g[e - k] for k in range(2, 7)]), 0))
    back = np.searchsorted(t, t[e] - 20)
    dive = np.cumsum(np.r_[0, (g > 300) | (z[1:] < 50)])
    top = pd.Series(z).groupby(dive).transform("max").values
    parts.append(pd.DataFrame(dict(tag=tag, sea=place.get(tag, "not listed"), block=f"{place.get(tag, tag[:2])}{tag[:4]}", length=np.log(run[e - 1] + 1), time=np.log(t[e] - t[start + 1]), press=np.log(1 + z[e] / 10),
                                   speed=(z[e] - z[back]) / np.maximum(t[e] - t[back], 1), clean=(start >= 0) & (g[np.maximum(start, 0)] >= 3), bottom=z[e] > .8 * top[e],
                                   late=(last > np.log(1.05)) & (last < np.log(1.4)), even=np.abs(last) < np.log(1.02))))
a = pd.concat(parts, ignore_index=True)
a = a[(a.late | a.even) & np.isfinite(a[["length", "press", "speed", "time"]]).all(axis=1)]


def go(r, name, cover=True, y="length"):
    code, k = pd.factorize(r.block)[0], pd.factorize(r.tag)[0] * 2 + r.late.values
    X = np.c_[r.press * r.late, r.press * r.even, r.speed, r.speed ** 2].astype(float)[:, : 4 if cover else 2]
    Y, out = r[y].values, []
    for i in range(1001):
        w = np.ones(len(r)) if i == 0 else np.bincount(rng.integers(code.max() + 1, size=code.max() + 1), minlength=code.max() + 1)[code].astype(float)
        s = np.bincount(k, w)
        s[s == 0] = 1
        c = lambda v: v - (np.bincount(k, w * v) / s)[k]
        x = np.stack([c(X[:, j]) for j in range(X.shape[1])], 1)
        try:
            out.append(np.linalg.solve((x * w[:, None]).T @ x, x.T @ (w * c(Y)))[:2])
        except np.linalg.LinAlgError:
            continue
    b = np.array(out)
    q = lambda v: f"{v[0]:+.2f} ({np.quantile(v[1:], .025):+.2f} to {np.quantile(v[1:], .975):+.2f})"
    print(f"{name:52} n {r.late.sum():5}/{r.even.sum():4} | announced {q(b[:, 0])} | abrupt {q(b[:, 1])} | difference {q(b[:, 0] - b[:, 1])}", flush=True)


go(a, "all")
go(a, "no speed held", False)
go(a[a.clean], "series that began after a pause, not a buzz")
go(a[~a.clean], "series that began after a buzz or a short break")
go(a[a.clean & a.bottom], "the same after a pause, bottom of the dive")
go(a[a.clean & (a.speed.abs() < .5)], "after a pause, hardly rising or sinking")
go(a[a.clean], "after a pause, seconds in place of clicks", y="time")
for sea, q in a[a.clean].groupby("sea"):
    if q.block.nunique() >= 2 and q.even.sum() >= 100:
        go(q, f"after a pause, {sea}")
for lo, hi in ((100, 300), (300, 500), (500, 700), (700, 900), (900, 1500)):
    q = a[a.clean & (np.exp(a.press) * 10 - 10).between(lo, hi)]
    print(f"   {lo} to {hi} m: median clicks before announced {np.exp(q[q.late].groupby('tag').length.median().mean()):.0f}, before abrupt {np.exp(q[q.even].groupby('tag').length.median().mean()):.0f} pauses (mean of tags; {q.late.sum()} and {q.even.sum()})")
