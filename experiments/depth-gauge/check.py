"""Second program, no shared code: calls that follow each other. Usage: check.py S19A.csv S06_DIR S06_NEW_DIR

Two calls of one type in a row, 60 s apart at most, below 10 m, with at least 3 m of depth between them. Is the deeper one longer?
Share of such pairs by date, for whales going down and going up.
"""
import os
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.stats

d = pd.read_csv(sys.argv[1], index_col=False)
c = list(d.columns)
d = d[(d[c[4]] == 1) & ~((d.Tag == "sw106a") & (d.TsTo > 30625))].sort_values(["Tag", "TsTo"]).reset_index(drop=True)
d["long"] = d[["ICI1", "ICI2", "ICI3", "ICI4"]].sum(axis=1)
# both copies of a call with the same gaps to 2 ms on two tags of one day
d["day"] = d.Tag.str[:-1]
twin = np.zeros(len(d), bool)
for _, q in d.groupby(["day", "nClicks"]):
    v, t = q[["ICI1", "ICI2", "ICI3", "ICI4"]].fillna(0).values, q.Tag.to_numpy(object)
    same = (np.abs(v[:, None] - v[None]).max(2) < .002) & (t[:, None] != t[None])
    twin[q.index[same.any(1)]] = True
d = d[~twin]
files = {f.split("_")[1].split("prh")[0].lstrip("0"): os.path.join(p, f) for p in sys.argv[2:4] for f in os.listdir(p) if f.endswith(".mat")}
rows = []
for tag, q in d.groupby("Tag"):
    name = tag[2:].lstrip("0")
    if name not in files:
        continue
    m = scipy.io.loadmat(files[name], variable_names=["p", "fs"])
    z = np.interp(q.TsTo, np.arange(m["p"].size) / float(np.squeeze(m["fs"])), np.nan_to_num(np.ravel(m["p"])))
    t, k, y = q.TsTo.values, q[c[3]].values, q.long.values
    for i in range(len(q) - 1):
        if k[i] == k[i + 1] and k[i] in ("5R1", "1+1+3") and t[i + 1] - t[i] < 60 and min(z[i], z[i + 1]) > 10 and abs(z[i + 1] - z[i]) >= 3 and y[i] != y[i + 1]:
            rows.append((k[i], "down" if z[i + 1] > z[i] else "up", q.day.iloc[0], (y[i + 1] > y[i]) == (z[i + 1] > z[i])))
r = pd.DataFrame(rows, columns=["type", "way", "day", "deeper_longer"])
for (k, w), q in r.groupby(["type", "way"]):
    s = q.groupby("day").deeper_longer.agg(["mean", "size"])
    s = s[s["size"] >= 3]["mean"]
    print(f"{k} going {w}: {len(q)} pairs, the deeper call is the longer one in {100 * q.deeper_longer.mean():.0f}%; {len(s)} dates with 3 pairs, over half on {(s > .5).sum()}, under on {(s < .5).sum()}, Wilcoxon p {scipy.stats.wilcoxon(s - .5).pvalue if len(s) >= 5 and (s != .5).any() else float('nan'):.3f}")
