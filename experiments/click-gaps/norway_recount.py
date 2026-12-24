"""The Norway counts once more, minute by minute and without the code of norway.py. norway_recount.py CLALL.TXT Supplementary_data.Rdata"""
import sys
import warnings

import numpy as np
import pandas as pd
import rdata

warnings.filterwarnings("ignore")
m = rdata.read_rda(sys.argv[2])["mtab"].rename(columns=str)[["datetime", "ind", "depth_first"]].astype({"ind": str})
c = pd.read_csv(sys.argv[1], sep=r"\s+", header=0, names=["row", "s", "ind", "z"], quotechar='"')
c = c[c.ind.isin(m.ind.unique()) & c.z.notna()]
rows, rest = [], {480: [0, 0], 360: [0, 0]}
for tag, k in c.groupby("ind"):
    d = m[m.ind == tag].sort_values("datetime")
    s, z = np.sort(k.s.values), k.sort_values("s").z.values
    u, p = d.datetime.values - d.datetime.values[0], d.depth_first.values
    # the clock: least mean difference of depth, capped at 50 m, between the table and the clicks drawn as a line
    fit = lambda x: np.minimum(np.abs(np.interp(u + x, s, z) - p), 50)[p > 100].mean()
    x = min(np.arange(-600, 4200, 10.), key=fit)
    x = min(np.arange(x - 12, x + 12.5, .5), key=fit)
    u = u + x
    n = np.searchsorted(s, u)                                                      # the gap each minute falls into
    ok = (n > 0) & (n < len(s))
    wait = np.where(ok, s[np.clip(n, 1, len(s) - 1)] - s[np.clip(n - 1, 0, len(s) - 1)], 0)
    whole = ok & (s[np.clip(n - 1, 0, None)] >= u[0]) & (s[np.clip(n, None, len(s) - 1)] <= u[-1])
    g = pd.DataFrame({"n": n, "wait": wait, "p": p})[whole & (wait > 120)].groupby("n").agg(wait=("wait", "first"), top=("p", "min"))
    rows.append(g.assign(who=tag[:8] if tag[:8] == "sw19_248" else tag))
    side, top, last = None, [], None                                               # rests between two dives below 250 m
    for i, v in enumerate(p):
        if v > 250:
            if side == "up" and last:
                top.append((min(last), i))
            side, last = "down", []
        elif v < 20 and side:
            side, last = "up", (last or []) + [i]
    for a, b in top:
        if ok[a] and u[b] < s[-1]:
            for limit, r in rest.items():
                r[0] += 1
                r[1] += not (wait[a:b] >= limit).any()
g = pd.concat(rows)
g["up"] = g.top < 20
for name, q in (("480 s or more", g[g.wait >= 480]), ("120 to 480 s", g[g.wait < 480]), ("360 s or more", g[g.wait >= 360]), ("120 to 360 s", g[g.wait < 360])):
    w = q.groupby("who").up.agg(["mean", "size"])
    print(f"gaps of {name}: {q.up.sum()} of {len(q)}, mean of whales {w[w['size'] >= 3]['mean'].mean():.3f}")
print("rests, and those without a gap of that length:", rest)
