"""First calls after a silence that is on record, 8 July 2023 (S05). See plan-5.md.

Usage: python3 -I july.py S05_Haifa.csv --planted | --real      (NumPy, pandas)
"""
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
d = pd.read_csv(sys.argv[1], low_memory=False)
g = d.filter(regex=r"^ICI\d+$").apply(pd.to_numeric, errors="coerce").fillna(0).values
d["n"] = np.minimum((g > 0).sum(1) + 1, 10)


def exchanges(quiet):
    out = []
    for r, q in d.groupby("Recording"):
        q = q.sort_values("TfS", kind="stable")
        t, v = q.TfS.values, q.n.values.astype(float)
        k = [0, *(np.flatnonzero(np.diff(t) > quiet) + 1), len(t)]
        out += [v[a:b] for a, b in list(zip(k, k[1:]))[1:] if b - a >= 6]  # the first one of a recording has no silence on record
    return out


def test(E, n=5000):
    x = np.array([v[0] - (v.sum() - v[0]) / (len(v) - 1) for v in E])
    z = []
    for v in E:
        s = rng.choice(v, n)
        z.append(s - (v.sum() - s) / (len(v) - 1))
    z = np.mean(z, 0)
    return x, z, (1 + (z >= x.mean() - 1e-12).sum()) / (n + 1)


for quiet in (60, 30, 15):
    E = exchanges(quiet)
    if len(E) < 3:
        print(f"silence of {quiet} s: {len(E)} exchanges, too few")
        continue
    x, z, p = test(E)
    print(f"silence of {quiet} s: {len(E)} exchanges, {sum(map(len, E))} calls, {np.mean(np.concatenate(E)):.2f} clicks a call")
    if "--planted" in sys.argv:
        for add in (0, .5, 1, 1.5):
            hit = 0
            for _ in range(300):
                F = []
                for v in E:
                    v = rng.permutation(v)
                    v[0] += int(add) + (rng.random() < add % 1)
                    F.append(v)
                hit += test(F, 500)[2] < .025
            print(f"   first call {add} clicks longer: found in {hit / 3:.0f}%")
    if "--real" in sys.argv:
        print(f"   first call {x.mean():+.2f} clicks against the others, chance reaches {np.quantile(z, .975):+.2f}, above zero in {(x > 0).sum()} of {len(x)}, one-sided p {p:.4f}")
