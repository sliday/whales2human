"""After the second score: does the map of one clan repeat on its own other days? Usage: repeat.py S02.csv S01.csv

If it does not, two clans could not agree either and the second test says little.
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("map", pathlib.Path(__file__).with_name("map.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
rng = np.random.default_rng(5)
d, shape = m.s.read(sys.argv[1:3])["Pacific"], m.shapes(sys.argv[1])
real, null, by = [], [], {}
for _ in range(20):
    side = {}
    for key, q in d.groupby(["group", "stratum"]):
        for i, day in enumerate(rng.permutation(q.day.unique())):
            side[key + (day,)] = i % 2
    h = np.array([side[k] for k in zip(d.group, d.stratum, d.day)])
    maps = [m.company(d[h == i], shape) for i in (0, 1)]

    def halves(a, b):
        out = []
        for g in a:
            if g in b:
                shared = [t for t in a[g][0] if t in b[g][0]]
                if len(shared) >= 5:
                    ia, ib = [a[g][0].index(t) for t in shared], [b[g][0].index(t) for t in shared]
                    out.append((g, g, shared, a[g][1][np.ix_(ia, ia)], b[g][1][np.ix_(ib, ib)]))
        return out
    ps = halves(*maps)
    real.append(m.agree(ps))
    null.append([m.agree(halves(maps[0], m.renamed(maps[1], rng))) for _ in range(200)])
    for g, _, t, x, y in ps:
        i = np.triu_indices(len(t), 1)
        by.setdefault(g, []).append(np.corrcoef(x[i], y[i])[0, 1])
r, z = np.mean(real), np.mean(null, 0)
print(f"same clan, two halves of its days: agreement r {r:+.3f} (chance {z.mean():+.3f}, 95% up to {np.quantile(z, .95):+.3f}), one-sided p {(1 + np.sum(z >= r)) / 201:.3f}")
print("by clan:", ", ".join(f"{g} {np.mean(v):+.2f}" for g, v in by.items()))
print(f"whole maps would then repeat at about r {2 * r / (1 + r):+.2f} (Spearman-Brown)")
