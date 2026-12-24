"""Is the accent there inside shared types, and does it last from 1985-95 to 1999-2017? See plan-4.md.

Usage: python3 -I experiments/accent/rivals.py S02.csv --planted | --real
Needs NumPy and pandas.
"""
import hashlib
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
if hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest() != s.SHA[0]:
    sys.exit("unexpected version of S02")
a = pd.read_csv(sys.argv[1], low_memory=False)
a = a[(a.date.str.len() == 10) & a.clan_name.notna()].rename(columns={"clan_name": "group", "nclicks": "n", "coda_type": "type"})
parts = []
for n in s.LENGTHS:
    g = a[a.n == n]
    x = g[[f"ICI{i}" for i in range(1, n)]].astype(float).values
    ok = (x > 0).all(1)
    g, x = g[ok], x[ok]
    parts.append(pd.DataFrame(dict(group=g.group.values, day=(g["loc"] + g.date).values, year=g.date.str[:4].astype(int).values, n=n, type=g.type.values,
                                   speed=np.log(x.mean(1)), last=np.log(x[:, -1] / x[:, :-1].mean(1)), first=np.log(x[:, 0] / x[:, 1:].mean(1)))))
calls = pd.concat(parts, ignore_index=True)


def held(c):
    """Measures minus the mean of the type, types with 5 calls in three clans or more."""
    c = c[c.type.notna()]
    m = c.groupby(["type", "group"])[s.MEASURES].agg(["mean", "size"])
    good = m[m[(s.MEASURES[0], "size")] >= 5]
    mean = good[[(x, "mean") for x in s.MEASURES]].droplevel(1, axis=1).groupby("type").agg(["mean", "size"])
    mean = mean[mean[(s.MEASURES[0], "size")] >= 3]
    c = c[c.type.isin(mean.index)].copy()
    for x in s.MEASURES:
        c[x] -= c.type.map(mean[(x, "mean")])
    return c, len(mean)


def cells(c):
    q = c.groupby(["group", "day", "year", "n"]).agg(calls=("speed", "size"), **{m: (m, "mean") for m in s.MEASURES}).reset_index()
    return q[q.calls >= 3]


def eras(q):
    early, late = q[q.year <= 1995], q[q.year >= 1999]
    groups = sorted(set(early.group) & set(late.group))
    t = np.full((1, 3, 2, len(groups), len(s.LENGTHS)), np.nan)
    for h, p in enumerate((early, late)):
        for i, g in enumerate(groups):
            t[0, :, h, i] = p[p.group == g].groupby("n")[s.MEASURES].mean().reindex(s.LENGTHS).values.T
    return groups, t - np.nanmean(t, 3, keepdims=True)


def report(title, groups, t, rng):
    every = s.orders(len(groups), rng)
    print(f"{title}: {', '.join(groups)}")
    for m, name in enumerate(s.MEASURES):
        a, b = t[:, m, 0], t[:, m, 1]
        if "--planted" in sys.argv:
            line = []
            for part in (0, .5, 1):
                hits = 0
                for _ in range(80):
                    while True:
                        o = rng.permutation(len(groups))
                        if np.all(o != np.arange(len(groups))):
                            break
                    total, count = np.nansum(a, -1, keepdims=True), np.isfinite(a).sum(-1, keepdims=True)
                    new = b[:, o] + part * (total - np.nan_to_num(a)) / np.maximum(count - np.isfinite(a), 1)
                    null = np.array([s.link(a, new[:, every[i]]) for i in rng.integers(1, len(every), 200)])
                    hits += np.mean(null >= s.link(a, new)) < .025
                line.append(f"{part:g} found {hits / 80:.2f}")
            print(f"   {name}: moved toward the namesake by", ", ".join(line), flush=True)
            continue
        real, null = s.link(a, b), np.array([s.link(a, b[:, o]) for o in every])
        half = np.quantile(np.abs(null - null.mean()), .95)
        print(f"   {name:6} r {real:+.2f} (band {real - half:+.2f} to {real + half:+.2f}, renamed {null.mean():+.2f})  one-sided p {np.mean(null >= real - 1e-12):.4f}  | same length r {s.link(a, b, False):+.2f}", flush=True)


rng, k = np.random.default_rng(1), 10 if "--planted" in sys.argv else 40
inside, types = held(calls)
report(f"1. inside {types} shared types, {len(inside)} calls", *s.halves(cells(inside), rng, k), rng)
report("2. up to 1995 against 1999 on, all calls", *eras(cells(calls)), rng)
report("   the same inside shared types", *eras(cells(inside)), rng)
