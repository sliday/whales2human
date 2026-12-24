"""Do calls that keep company on the same days in one clan do so in another? See plan-2.md.

Usage: python3 -I experiments/topic-words/map.py S02.csv S01.csv --planted | --real
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def shapes(path):
    """Median log gaps of every type, for the likeness of two types."""
    a = pd.read_csv(path, low_memory=False)
    a = a[a.coda_type.notna() & (a.date.str.len() == 10)].assign(type=lambda x: x.coda_type.astype(str))
    out = {}
    for t, q in a.groupby("type"):
        n = int(q.nclicks.iloc[0])
        x = q[[f"ICI{i}" for i in range(1, n)]].astype(float).median().values
        out[t] = n, np.log(x.mean()), np.log(x.sum())
    return out


def company(d, shape):
    """For each clan: types, and for each pair how much their shares rise and fall together over days."""
    out = {}
    for g, q in d.groupby("group"):
        types = [t for t, k in q.type.value_counts().items() if k >= 15]
        rows = []
        for _, p in q.groupby("stratum"):
            x = pd.crosstab(p.day, p.type).reindex(columns=types, fill_value=0).values.astype(float)
            n = p.groupby("day").size().values[:, None]
            mean = x.sum(0) / n.sum()
            rows.append(np.where((mean > 0) & (mean < 1), (x - n * mean) / np.sqrt(np.maximum(n * mean * (1 - mean), 1e-9)), 0))
        z = np.vstack(rows)
        types, z = [t for t, live in zip(types, z.std(0) > 0) if live], z[:, z.std(0) > 0]  # only matters for repeat.py
        c = np.corrcoef(np.sign(z) * np.sqrt(np.abs(z)), rowvar=False)
        i, j = np.triu_indices(len(types), 1)
        f = np.array([shape[t] for t in types])
        gap = np.abs(f[i] - f[j])
        like = np.c_[np.ones(len(i)), gap, gap ** 2, gap[:, 0] == 0]
        total = np.log([(q.type == t).sum() for t in types])
        like = np.c_[like, total[i] + total[j], np.abs(total[i] - total[j])]
        y = c[i, j]
        left = y - like @ np.linalg.lstsq(like, y, rcond=None)[0]
        m, raw = np.full((2, len(types), len(types)), np.nan)
        m[i, j] = m[j, i] = left / left.std()
        raw[i, j] = raw[j, i] = (y - y.mean()) / y.std()
        out[g] = types, m, raw
    return out


def pairs(maps, which=1):
    """Every two clans: the parts of their maps for the types they share."""
    out, names = [], sorted(maps)
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            ta, tb = maps[names[a]][0], maps[names[b]][0]
            shared = [t for t in ta if t in tb]
            if len(shared) >= 5:
                ia, ib = [ta.index(t) for t in shared], [tb.index(t) for t in shared]
                out.append((names[a], names[b], shared, maps[names[a]][which][np.ix_(ia, ia)], maps[names[b]][which][np.ix_(ib, ib)]))
    return out


def agree(ps):
    x = np.concatenate([p[3][np.triu_indices(len(p[2]), 1)] for p in ps])
    y = np.concatenate([p[4][np.triu_indices(len(p[2]), 1)] for p in ps])
    return (x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum())


def renamed(maps, rng):
    """The types of every clan get each other's names; the map itself stays whole."""
    out = {}
    for g, (t, m, raw) in maps.items():
        o = rng.permutation(len(t))
        out[g] = t, m[np.ix_(o, o)], raw[np.ix_(o, o)]
    return out


def main():
    rng = np.random.default_rng(1)
    maps = company(s.read(sys.argv[1:3])["Pacific"], shapes(sys.argv[1]))
    ps = pairs(maps)
    print("clans", {g: len(v[0]) for g, v in maps.items()}, "pairs of clans", len(ps), "pairs of types compared", sum(len(p[2]) * (len(p[2]) - 1) // 2 for p in ps))
    if "--planted" in sys.argv:
        names = sorted({t for v in maps.values() for t in v[0]})
        for part in (0, .05, .1, .2, .3):
            hits = 0
            for _ in range(120):
                e = rng.normal(size=(len(names), len(names)))
                e = (e + e.T) / np.sqrt(2)
                now = {}
                for g, (t, m, raw) in renamed(maps, rng).items():
                    i = [names.index(x) for x in t]
                    now[g] = t, np.sqrt(1 - part) * m + np.sqrt(part) * e[np.ix_(i, i)], raw
                real = agree(pairs(now))
                hits += np.mean([agree(pairs(renamed(now, rng))) >= real for _ in range(100)]) < .05
            print(f"   shared part {100 * part:.0f}% found {hits / 120:.2f}", flush=True)
        return
    for label, which in (("likeness and frequency held", 1), ("as it is", 2)):
        real = agree(pairs(maps, which))
        null = np.array([agree(pairs(renamed(maps, rng), which)) for _ in range(5000)])
        print(f"{label:28} agreement r {real:+.3f} (chance {null.mean():+.3f}, 95% up to {np.quantile(null, .95):+.3f}), one-sided p {(1 + np.sum(null >= real)) / 5001:.4f}")
    for a, b, shared, x, y in ps:
        i = np.triu_indices(len(shared), 1)
        print(f"   {a}-{b}: {len(shared)} types, r {np.corrcoef(x[i], y[i])[0, 1]:+.2f}")


if __name__ == "__main__":
    main()
