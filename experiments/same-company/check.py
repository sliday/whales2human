"""Second calculation, no shared code. Usage: check.py S02.csv  (NumPy, pandas)

Kinds are the call types printed in the table. For each pair of kinds: more or less often side by side than in shuffles?
Share of pairs in which two clans deviate the same way. Pairs of kinds that sound alike (same click count, or one apart) are left out in the second line.
"""
import sys
from itertools import combinations

import numpy as np
import pandas as pd

rng = np.random.default_rng(21)
d = pd.read_csv(sys.argv[1], low_memory=False)
d = d[d.clan_name.notna() & (d.date.astype(str).str.len() == 10) & d.coda_type.notna()]
d = d.assign(num=d.coda_number.astype(str).str.replace(r"\D", "", regex=True).astype(float), head=d.coda_number.astype(str).str.replace(r"\d", "", regex=True))
d["c"], names = pd.factorize(d.coda_type.astype(str))
clicks = d.groupby("c").nclicks.median().to_numpy()
K = len(names)


def stir(c):
    out = c.copy()
    for i in range(0, len(c), 10):
        for _ in range(40):
            x = rng.permutation(c[i:i + 10])
            if (i == 0 or x[0] != out[i - 1]) and (i + 10 >= len(c) or x[-1] != c[i + 10]) and (x[1:] != x[:-1]).all():
                out[i:i + 10] = x
                break
    return out


def count(seqs):
    m = np.zeros((K, K))
    for c in seqs:
        np.add.at(m, (c[:-1], c[1:]), 1)
    return m + m.T


N = 60
obs, fake = {}, {}
for clan, q in d.groupby("clan_name"):
    s = []
    for _, u in q.groupby(["date", "grpvar", "head"], dropna=False):
        c = u.sort_values("num").c.to_numpy()
        e = c[np.r_[True, c[1:] != c[:-1]]]
        if len(c) >= 20 and len(e) >= 8:
            s.append(e)
    obs[clan], fake[clan] = count(s), np.array([count([stir(c) for c in s]) for _ in range(N)])
near = np.abs(clicks[:, None] - clicks[None]) <= 1
upper = np.triu(np.ones((K, K), bool), 1)


def same(get, mask):
    hit = n = 0
    for a, b in combinations(obs, 2):
        ea, eb = fake[a].mean(0), fake[b].mean(0)
        k = mask & (ea >= 3) & (eb >= 3)
        x, y = get(a)[k] - ea[k], get(b)[k] - eb[k]
        hit, n = hit + (x * y > 0).sum(), n + k.sum()
    return hit / n, n


print(f"kinds {K}")
for word, mask in (("all pairs of kinds", upper), ("two or more clicks apart", upper & ~near)):
    r, n = same(obs.get, mask)
    null = np.array([same(lambda k: fake[k][j], mask)[0] for j in range(N)])
    print(f"{word}: two clans deviate the same way in {100 * r:.1f}% of {n} comparisons, shuffled {100 * null.mean():.1f}%, z {(r - null.mean()) / null.std():.1f}, reached by {(null >= r).sum()} of {N}")
