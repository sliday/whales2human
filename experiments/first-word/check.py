"""Second program, no shared code: ranks within each tag. Usage: check.py S19A.csv"""
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(9)
d = pd.read_csv(sys.argv[1], low_memory=False)
d = d[d.Focal.isin([0, 1]) & ~((d.Tag == "sw106a") & (d.TsTo > 30625))].sort_values(["Tag", "TsTo"])
d["ex"] = ((d.TsTo.diff() > 60) | (d.Tag != d.Tag.shift())).cumsum()
e = d.groupby("ex").agg(tag=("Tag", "first"), first=("nClicks", "first"), calls=("nClicks", "size"), time=("TsTo", np.ptp))
e["long"] = e["first"] >= 6
for y in ("calls", "time"):
    e["r"] = e.groupby("tag")[y].rank(pct=True)
    c = e.long - e.groupby("tag").long.transform("mean")
    real = (c * e.r).sum()
    z = []
    g = list(e.reset_index(drop=True).groupby("tag").indices.values())
    r = e.r.values
    for _ in range(10000):
        s = r.copy()
        for i in g:
            s[i] = r[rng.permutation(i)]
        z.append((c.values * s).sum())
    z = np.array(z)
    a, b = e[e.long][y].median(), e[~e.long][y].median()
    print(f"{y} of the exchange: opening of 6 clicks or more {a:.0f} ({e.long.sum()}), shorter opening {b:.0f} ({(~e.long).sum()}); ranks within tags, two-sided p {(1 + (np.abs(z - z.mean()) >= abs(real - z.mean())).sum()) / 10001:.4f}, sign {'longer' if real > z.mean() else 'shorter'} after a long opening")
