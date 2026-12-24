"""After the score, no kinds and no shared code: do neighbours sound alike? Usage: like.py S02.csv  (NumPy, pandas)

Neighbours with different click counts only. Mean difference of ln duration, against shuffles inside blocks of ten.
The same for the third call on, to see how far it reaches.
"""
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(31)
d = pd.read_csv(sys.argv[1], low_memory=False)
d = d[d.clan_name.notna() & (d.date.astype(str).str.len() == 10) & (d.duration > 0) & (d.nclicks > 2)]
d = d.assign(num=d.coda_number.astype(str).str.replace(r"\D", "", regex=True).astype(float), head=d.coda_number.astype(str).str.replace(r"\d", "", regex=True))


def gap(seqs, lag):
    s = m = 0
    for x, n in seqs:
        k = n[lag:] != n[:-lag]
        s, m = s + np.abs(x[lag:] - x[:-lag])[k].sum(), m + k.sum()
    return s / m


def stir(x, n):
    o = np.concatenate([i + rng.permutation(min(10, len(x) - i)) for i in range(0, len(x), 10)])
    return x[o], n[o]


for clan, q in d.groupby("clan_name"):
    seqs = [(np.log(u.sort_values("num").duration.to_numpy()), u.sort_values("num").nclicks.to_numpy()) for _, u in q.groupby(["date", "grpvar", "head"], dropna=False) if len(u) >= 20]
    line = []
    for lag in (1, 2, 4):
        r, null = gap(seqs, lag), np.array([gap([stir(*s) for s in seqs], lag) for _ in range(100)])
        line.append(f"{lag} on {r:.3f} against {null.mean():.3f} (z {(r - null.mean()) / null.std():+.1f})")
    print(f"{clan}: difference of ln duration between calls of different click count, " + ", ".join(line))
