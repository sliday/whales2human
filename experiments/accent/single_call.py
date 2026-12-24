"""How often is the clan of one single call named, from the clan's calls of other lengths on other dates? Asked in review.

Usage: python3 -I experiments/accent/single_call.py S02.csv   (NumPy, pandas)
Clan means of half the dates, each length scaled by the spread of clan means. A call of the other half is given to
the clan whose mean over the other lengths lies nearest. Clans count equally.
"""
import sys

import numpy as np
import pandas as pd

a = pd.read_csv(sys.argv[1], low_memory=False)
a = a[(a.date.str.len() == 10) & a.clan_name.notna() & a.nclicks.between(4, 10)]
parts = []
for n, q in a.groupby("nclicks"):
    g = q[[f"ICI{i}" for i in range(1, int(n))]].astype(float).values
    ok = (g > 0).all(1)
    q, g = q[ok], g[ok]
    parts.append(pd.DataFrame(dict(clan=q.clan_name.values, day=(q["loc"] + q.date).values, n=int(n), a=np.log(g.mean(1)), b=np.log(g[:, -1] / g[:, :-1].mean(1)), c=np.log(g[:, 0] / g[:, 1:].mean(1)))))
r, F = pd.concat(parts, ignore_index=True), ["a", "b", "c"]
clans, rng = sorted(r.clan.unique()), np.random.default_rng(1)
single, mean = np.zeros((2, 2, len(clans)))
for _ in range(40):
    side = {}
    for c in clans:
        for i, d in enumerate(rng.permutation(r.day[r.clan == c].unique())):
            side[c, d] = i % 2
    h = np.array([side[k] for k in zip(r.clan, r.day)])
    m = r[h == 0].groupby(["clan", "day", "n"])[F].mean().groupby(["clan", "n"]).mean()
    mid, sd = m.groupby("n").mean(), m.groupby("n").std()
    z = ((m - mid.reindex(m.index, level="n")) / sd.reindex(m.index, level="n")).dropna()
    test = r[(h == 1) & r.n.isin(mid.index)]
    v = (test[F].values - mid.loc[test.n].values) / sd.loc[test.n].values
    far = np.full((len(test), len(clans)), np.inf)
    for j, c in enumerate(clans):
        for n in range(4, 11):
            other = z.loc[c].drop(index=n, errors="ignore")
            i = np.flatnonzero(test.n.values == n)
            if len(other) and len(i):
                far[i, j] = np.linalg.norm(v[i] - other.mean().values, axis=1)
    hit = np.array(clans)[far.argmin(1)] == test.clan.values
    for j, c in enumerate(clans):
        single[:, j] += hit[test.clan.values == c].sum(), (test.clan.values == c).sum()
rate = single[0] / single[1]
print(f"one single call, clan named from other lengths and dates: {100 * rate.mean():.0f}% (clans equal), {100 * single[0].sum() / single[1].sum():.0f}% (calls equal), chance {100 / len(clans):.0f}% | " + ", ".join(f"{c} {100 * x:.0f}%" for c, x in zip(clans, rate)))
