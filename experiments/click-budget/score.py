"""Does a sperm whale end a hunt by the time or by the number of its clicks? See plan.md.

Usage: python3 -I score.py clall.txt ListOfTagsUsed.txt --count | --planted | --real      (NumPy, pandas)
"""
import re
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)


def table():
    place = pd.read_csv(sys.argv[2], sep=None, engine="python").set_index("tag").location
    out = []
    for tag, q in pd.read_csv(sys.argv[1], sep=" ").dropna().groupby("tag"):
        q = q.sort_values("sss")
        t, z = q.sss.values, q.z.values
        g = np.diff(t)
        cut = np.r_[0, np.flatnonzero(g > 300) + 1, len(t)]
        # the first and the last hunt may be cut by the ends of the record
        for n, (a, b) in list(enumerate(zip(cut, cut[1:])))[1:-1]:
            if b - a < 600 or z[a:b].max() < 200:
                continue
            h = g[a:b - 1]
            pace = np.median(h[(h > .25) & (h < 4)])
            out.append((tag, re.sub(r"[a-z]+$", "", tag), place.get(tag, "not named"), n, np.log(t[b - 1] - t[a]), np.log(b - a), np.log(pace), z[a:b].max() / 1000))
    d = pd.DataFrame(out, columns=["tag", "date", "place", "n", "time", "count", "gap", "deep"])
    return d[d.groupby("tag").tag.transform("size") >= 4].reset_index(drop=True)


def inside(d, v):
    w = lambda x: x - x.groupby(d.tag).transform("mean")
    C = np.column_stack([w(d.deep), w(d.n)])
    y = w(v).values
    return y - C @ np.linalg.lstsq(C, y, rcond=None)[0]


def slope(x, y):
    return x @ y / (x @ x)


def ci(d, x, y, n=4000):
    k = list(d.groupby("date").indices.values())
    b = []
    for _ in range(n):
        i = np.concatenate([k[j] for j in rng.integers(len(k), size=len(k))])
        b.append(slope(x[i], y[i]))
    return slope(x, y), *np.quantile(b, [.025, .975])


if __name__ == "__main__":
    d = table()
    x = inside(d, d.gap)
    print(f"{len(d)} hunts of {d.tag.nunique()} tags, {d.date.nunique()} dates; hunt {np.exp(d.time.median()) / 60:.0f} min, {np.exp(d['count'].median()):.0f} clicks; spread within a tag: time {100 * inside(d, d.time).std():.0f}%, count {100 * inside(d, d['count']).std():.0f}%, gap {100 * x.std():.1f}%")
    if "--planted" in sys.argv:
        y = inside(d, d.time)
        tags = list(d.groupby("tag").indices.values())
        for b in (0, .5, 1):
            v = []
            for _ in range(200):
                o = np.arange(len(d))
                for k in tags:
                    o[k] = rng.permutation(k)
                v.append(ci(d, x, y[o] + b * x, 200))
            v = np.array(v)
            print(f"true slope {b}: interval leaves out 0 in {100 * np.mean((v[:, 1] > 0) | (v[:, 2] < 0)):.0f}%, leaves out 1 in {100 * np.mean((v[:, 1] > 1) | (v[:, 2] < 1)):.0f}%, width {np.median(v[:, 2] - v[:, 1]):.2f}")
    if "--real" in sys.argv:
        for word, k in [("THE VOTE, all tags", d)] + [("   " + p, q.reset_index(drop=True)) for p, q in d.groupby("place") if q.tag.nunique() >= 5]:
            e = inside(k, k.gap)
            b, lo, hi = ci(k, e, inside(k, k.time))
            print(f"{word}: {len(k)} hunts, {k.tag.nunique()} tags, slope of time on gap {b:+.2f} (95% {lo:+.2f} to {hi:+.2f}); 0 = ends by time, 1 = ends by count")
