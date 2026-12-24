"""After the score: which types are absent on more days than chance, and is there a plain reason? Usage: which.py S02.csv S01.csv"""
import contextlib
import io
import pathlib
import sys

import numpy as np
import pandas as pd

path = pathlib.Path(__file__).with_name("why.py")
space = {"__file__": str(path), "__name__": "why"}
exec(compile(path.read_text().split('for name, (a, b) in ways(r).items():')[0], str(path), "exec"), space)
s, r, d, p, near, line, rng = (space[k] for k in ("s", "r", "d", "p", "near", "line", "rng"))
r["v"] = line(r, "lack")
raw = pd.read_csv(sys.argv[1], low_memory=False)
raw = raw[raw.coda_type.notna()].assign(type=lambda x: x.coda_type.astype(str))
g = raw[[f"ICI{i}" for i in range(1, 10)]].astype(float)
raw["n"], raw["mean"] = raw.nclicks, np.log(g.where(g > 0).mean(axis=1))
info = raw.groupby("type").agg(n=("n", "first"), speed=("mean", "median"), loose=("mean", "std"))
share = raw[raw.clan_name.notna()].groupby(["clan_name", "type"]).size().unstack(fill_value=0)
share = share.div(share.sum(axis=1), axis=0)
r["own"] = [np.log((share.loc[x.group, x.type] + .001) / (share.drop(x.group)[x.type].mean() + .001)) for x in r.itertuples()]
r = r.join(info, on="type")
t = r.groupby("type").agg(groups=("v", "size"), value=("v", "mean"), lack=("lack", "mean"), n=("n", "first"), speed=("speed", "first"), loose=("loose", "first"), own=("own", "mean"))
print(t[t.groups >= 2].sort_values("value").round(2).to_string())
print("rank correlation with the value, over types:", {c: round(t.value.corr(t[c], "spearman"), 2) for c in ("n", "speed", "loose", "own")})
print("over all values:", {c: round(r.v.corr(r[c], "spearman"), 2) for c in ("n", "speed", "loose", "own", "share")})
base = p(r, r.v)
print("agreement", base)
for what in ("n", "speed", "loose", "own"):
    left = r.v.copy()
    for _, q in r.groupby("group"):
        x = np.c_[np.ones(len(q)), q[what], q[what] ** 2]
        left[q.index] = q.v - x @ np.linalg.lstsq(x, q.v, rcond=None)[0]
    print(f"   with {what} held constant inside the group", p(r, left))
for c in sorted(r.group.unique()):
    q = r[r.group != c]
    print(f"   without {c}", p(q, q.v))
# repeats of a call by one whale in a row: keep one call of a type for every run is impossible without order, so thin the days instead
thin = d.groupby(["group", "stratum", "day"], group_keys=False).sample(frac=.5, random_state=3)
