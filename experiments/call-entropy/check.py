"""Second calculation, no shared code. Usage: check.py S02.csv  (NumPy, pandas)

Letters are the call types printed in the table. Information between neighbours after repeats are taken out,
against shuffles inside blocks of ten (redrawn until no like calls touch), and the test of direction.
"""
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(11)
d = pd.read_csv(sys.argv[1], low_memory=False)
d = d[d.clan_name.notna() & (d.date.astype(str).str.len() == 10)]
d = d.assign(letter=d.coda_type.fillna("none").astype(str) + "/" + d.nclicks.astype(str), num=d.coda_number.astype(str).str.replace(r"\D", "", regex=True).astype(float), head=d.coda_number.astype(str).str.replace(r"\d", "", regex=True))
d["code"] = pd.factorize(d.letter)[0]
K = d.code.max() + 1
days = {}
for (clan, *_), q in d.groupby(["clan_name", "date", "grpvar", "head"], dropna=False):
    c = q.sort_values("num").code.to_numpy()
    c = c[np.r_[True, c[1:] != c[:-1]]]
    if len(q) >= 20 and len(c) >= 8:
        days.setdefault(clan, []).append(c)


def info(seqs):
    m = np.zeros((K, K))
    for c in seqs:
        np.add.at(m, (c[:-1], c[1:]), 1)
    p = m / m.sum()
    a, b = p.sum(1, keepdims=True), p.sum(0, keepdims=True)
    k = p > 0
    return (p[k] * np.log2(p[k] / (a * b)[k])).sum()


def stir(c):
    out = c.copy()
    for i in range(0, len(c), 10):
        left = out[i - 1] if i else -1
        right = c[i + 10] if i + 10 < len(c) else -1
        for _ in range(60):
            x = rng.permutation(c[i:i + 10])
            if x[0] != left and x[-1] != right and (x[1:] != x[:-1]).all():
                out[i:i + 10] = x
                break
    return out


real, null = [], []
for clan, s in days.items():
    r, n = info(s), [info([stir(c) for c in s]) for _ in range(60)]
    real.append(r), null.append(n)
    print(f"{clan}: {sum(map(len, s))} calls, information between neighbours {r:.3f} bits, shuffled {np.mean(n):.3f}, z {(r - np.mean(n)) / np.std(n):.1f}")
null = np.mean(null, 0)
print(f"seven clans: {np.mean(real) - null.mean():+.3f} bits beyond repeats, z {(np.mean(real) - null.mean()) / null.std():.1f}, reached by {np.sum(null >= np.mean(real))} of {len(null)} shuffles")
every = [c for s in days.values() for c in s]
skew = np.zeros((len(every), K, K), np.float32)
for j, c in enumerate(every):
    np.add.at(skew[j], (c[:-1], c[1:]), 1)
total = skew.sum(0)
total = (total + total.T)[np.triu_indices(K, 1)]
skew = (skew - skew.transpose(0, 2, 1))[:, *np.triu_indices(K, 1)][:, total > 0]
total = total[total > 0]
stat = lambda s: ((s @ skew) ** 2 / total).sum(-1)
turned = stat(rng.choice([-1., 1.], (3000, len(every))))
print(f"forward against backward: {stat(np.ones(len(every))):.0f}, by chance {turned.mean():.0f}, p {np.mean(turned >= stat(np.ones(len(every)))):.4f}")
