"""After the second score: how does a hunting series end, and what could fake it? Usage: series_after.py clall.txt"""
import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1], sep=" ", index_col=None).sort_values(["tag", "sss"])
rng = np.random.default_rng(3)


def collect(pause, longest=2.5):
    """Last 16 gaps of every series before a pause, as ratios to the median of gaps 16 to 11 before the end."""
    out = []
    for tag, q in d.groupby("tag"):
        t, z = q.sss.values, q.z.values
        g = np.diff(t)
        ok = (g >= .2) & (g <= longest)
        for end in np.flatnonzero((g >= pause[0]) & (g < pause[1])):
            if end >= 40 and ok[end - 40:end].all():
                s = g[end - 40:end]
                r = s[-16:] / np.median(s[-16:-10])
                if (r > .5).all() and (r < 1.9).all():
                    out.append((tag, z[end], g[end], np.median(s), *r))
    r = pd.DataFrame(out, columns=["tag", "depth", "pause", "gap", *range(-16, 0)])
    return r[r.groupby("tag").tag.transform("size") >= 5]


def line(r, name):
    t = np.log(r[list(range(-16, 0))]).groupby(r.tag).mean()
    print(f"{name:44} series {len(r):5}, tags {len(t):3} | gap before the end, % over the start: " + " ".join(f"{k}:{100 * (np.exp(t[k].mean()) - 1):+.1f}" for k in (-10, -8, -6, -5, -4, -3, -2, -1)))
    return t


base = collect((3, 1e9))
t = line(base, "all pauses of 3 s or more")
for lo, hi in ((3, 5), (5, 10), (10, 30), (30, 1e9)):
    line(collect((lo, hi)), f"pause of {lo} to {hi:.0f} s")
for lo, hi in ((0, 200), (200, 500), (500, 5000)):
    line(base[base.depth.between(lo, hi)], f"depth {lo} to {hi} m")
line(collect((3, 1e9), 1.5), "gaps up to 1.5 s only")
# steps after an equally long unbroken run that does not end: one random place of each series, no pause
rows = []
for tag, q in d.groupby("tag"):
    g = np.diff(q.sss.values)
    ok = (g >= .2) & (g <= 2.5)
    run = np.convolve(ok, np.ones(80), "valid") == 80
    at = np.flatnonzero(run)
    for i in rng.choice(at, min(len(at), 60), replace=False) if len(at) else []:
        s = g[i:i + 40]
        r = s[-16:] / np.median(s[-16:-10])
        if (r > .5).all() and (r < 1.9).all():
            rows.append((tag, 0, 0, 0, *r))
line(pd.DataFrame(rows, columns=base.columns), "no pause for 40 gaps more, random places")
