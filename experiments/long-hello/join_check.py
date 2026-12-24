"""Second program for plan-3.md, no shared code: is a first call of 7 clicks or more answered by another role within 10 s more often? Usage: join_check.py S19A.csv"""
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(4)
d = pd.read_csv(sys.argv[1], low_memory=False)
d = d[d.Focal.isin([0, 1]) & ~((d.Tag == "sw106a") & (d.TsTo > 30625))].sort_values(["Tag", "TsTo"]).reset_index(drop=True)
rows = []
for tag, q in d.groupby("Tag"):
    t, e, w, n = q.TsTo.values, (q.TsTo + q.Duration).values, q.Whale.astype(str).values, q.nClicks.values
    for i in range(len(q)):
        if t[i] >= 60 and (i == 0 or t[i] - t[i - 1] > 60):
            j = np.flatnonzero((np.arange(len(q)) > i) & (w != w[i]) & (t <= e[i] + 10))
            rows.append((tag, n[i] >= 7, len(j) > 0))
r = pd.DataFrame(rows, columns=["tag", "long", "joined"])
c = r.long - r.groupby("tag").long.transform("mean")
real = (c * r.joined).sum()
g, y = list(r.groupby("tag").indices.values()), r.joined.values.astype(float)
z = []
for _ in range(10000):
    s = y.copy()
    for i in g:
        s[i] = y[rng.permutation(i)]
    z.append((c.values * s).sum())
print(f"joined within 10 s: {100 * r[r.long].joined.mean():.0f}% of {r.long.sum()} long first calls, {100 * r[~r.long].joined.mean():.0f}% of {(~r.long).sum()} shorter ones; within tags, one-sided p for more {(1 + np.sum(np.array(z) >= real - 1e-9)) / 10001:.4f}")
