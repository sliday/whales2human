"""Does a call keep the same company in different clans? See plan.md.

Usage: python3 -I experiments/same-company/score.py S02.csv --count | --planted | --real
Needs NumPy, pandas and SciPy. Runs on up to eight processes.
"""
import itertools
import random
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.cluster.vq import kmeans2

BLOCK, LEAST, EXPECT = 10, 20, 1.
PER = next((int(a[6:]) for a in sys.argv if a.startswith("--per=")), 2)  # groups of rhythm for each click count
SHUFFLES = 40 if "--planted" in sys.argv else 300


def load(path, per=PER):
    """clan -> collapsed day sequences of type numbers, and the mean gaps of each type"""
    d = pd.read_csv(path, low_memory=False)
    d = d[(d.date.astype(str).str.len() == 10) & d.clan_name.notna()].reset_index(drop=True)
    g = np.nan_to_num(d[[c for c in d if c.startswith("ICI") and c[3:].isdigit()]].to_numpy(float))
    n = (g > 0).sum(1)
    d, g, n = d[n >= 2].reset_index(drop=True), g[n >= 2], n[n >= 2]
    kind, centers = np.zeros(len(d), int), []
    for k in np.unique(n):
        i = np.flatnonzero(n == k)
        x = np.log(np.array([r[r > 0] for r in g[i]]))
        c = min(per, max(1, len(i) // 40))
        lab = kmeans2(x, c, minit="++", seed=1)[1] if c > 1 else np.zeros(len(i), int)
        for u in np.unique(lab):
            kind[i[lab == u]] = len(centers)
            centers.append(np.exp(x[lab == u].mean(0)))
    text = d.coda_number.astype(str)
    d["t"], d["k"], d["pre"] = kind, pd.to_numeric(text.str.extract(r"(\d+)$")[0]), text.str.replace(r"\d+$", "", regex=True)
    out = {}
    for (clan, *_), q in d.sort_values("k", kind="stable").groupby(["clan_name", "date", "grpvar", "pre"], dropna=False):
        s = q.t.to_list()
        s = [a for a, b in zip(s, [None] + s) if a != b]
        if len(q) >= LEAST and len(s) >= 8:
            out.setdefault(clan, []).append(s)
    return out, centers


def mix(p, rng):
    """Swaps inside blocks of ten that never put two like calls side by side."""
    s, n = list(p), len(p)
    for _ in range(10 * n):
        i = rng.randrange(n)
        b = i // BLOCK * BLOCK
        j = rng.randrange(b, min(n, b + BLOCK))
        if s[i] == s[j]:
            continue
        s[i], s[j] = s[j], s[i]
        if any(0 <= k < n - 1 and s[k] == s[k + 1] for k in (i - 1, i, j - 1, j)):
            s[i], s[j] = s[j], s[i]
    return s


def pairs(parts, size):
    """How often two types stand side by side, in either order"""
    m = np.zeros((size, size))
    for p in parts:
        np.add.at(m, (p[:-1], p[1:]), 1)
    return (m + m.T)[np.triu_indices(size, 1)]


def clan(job):
    """(true counts, counts of each shuffle)"""
    parts, size, seed = job
    rng = random.Random(seed)
    return pairs(parts, size), np.array([pairs([mix(p, rng) for p in parts], size) for _ in range(SHUFFLES)])


def features(centers):
    """How far apart two types sound: clicks, length, and the shape of the rhythm"""
    grid = np.linspace(0, 1, 21)
    curve = np.array([np.interp(grid, np.linspace(0, 1, len(c) + 1), np.r_[0, np.cumsum(c)] / c.sum()) for c in centers])
    n, dur, pace = np.array([len(c) for c in centers]), np.log([c.sum() for c in centers]), np.log([c.mean() for c in centers])
    i, j = np.triu_indices(len(centers), 1)
    dn, dd, dp, dc = np.abs(n[i] - n[j]), np.abs(dur[i] - dur[j]), np.abs(pace[i] - pace[j]), np.abs(curve[i] - curve[j]).mean(1)
    return np.c_[np.ones(len(i)), dn == 0, dn == 1, np.minimum(dn, 5), dd, dp, dc, dd ** 2, dc ** 2]


def scores(obs, shuf):
    e, sd = shuf.mean(0), shuf.std(0)
    ok = e >= EXPECT
    return np.where(ok, (obs - e) / np.maximum(sd, .5), np.nan)


def agree(w, x=None):
    """Mean over types pairs and pairs of clans of the product of two companion scores; x takes out likeness of sound"""
    w = np.array(w)
    if x is not None:
        for v in w:
            k = np.isfinite(v)
            v[k] -= x[k] @ np.linalg.lstsq(x[k], v[k], rcond=None)[0]
    k = np.isfinite(w)
    v = np.where(k, w, 0)
    top = ((v.sum(0) ** 2 - (v ** 2).sum(0)) / 2).sum()
    n = (k.sum(0) * (k.sum(0) - 1) / 2).sum()
    return top / n, int(n), v @ v.T / np.maximum(k.astype(float) @ k.T, 1)


def plant(job):
    """A shuffled record in which some calls are moved next to a companion that all clans share"""
    parts, size, seed, share, taste = job
    rng = random.Random(seed)
    got = []
    for p in parts:
        s = mix(p, rng)
        for _ in range(int(share * len(s))):
            i = rng.randrange(len(s) - 1)
            b = i // BLOCK * BLOCK
            friends = [j for j in range(b, min(len(s), b + BLOCK)) if s[j] in taste.get(s[i], ()) and j not in (i, i + 1)]
            if friends:
                j = rng.choice(friends)
                s[i + 1], s[j] = s[j], s[i + 1]
        got.append([a for a, b in zip(s, [None] + s) if a != b])
    return clan((got, size, seed + 1))


if __name__ == "__main__":
    data, centers = load(sys.argv[1])
    names, size, x = sorted(data), len(centers), features(centers)
    with Pool(8) as pool:
        got = pool.map(clan, [(data[k], size, i) for i, k in enumerate(names)], 1)
        if "--count" in sys.argv:
            z = [scores(s[0], s) for _, s in got]  # a shuffle in place of the record
            m = agree(z)[1]
            print(f"types {size}; calls after repeats are taken out: " + ", ".join(f"{k} {sum(map(len, data[k]))}" for k in names))
            print(f"pairs of types expected {EXPECT:.0f} time or more: " + ", ".join(f"{k} {np.isfinite(v).sum()}" for k, v in zip(names, z)) + f"; comparisons {m}")
        if "--planted" in sys.argv:
            for share in (0, .05, .1, .2):
                jobs, r = [], np.random.default_rng(3)
                for rep in range(8):
                    taste = {t: set(r.choice(size, max(2, size // 6), replace=False)) for t in range(size)}
                    jobs += [(data[k], size, 1000 * rep + i, share, taste) for i, k in enumerate(names)]
                res = pool.map(plant, jobs, 1)
                hits, val = 0, []
                for rep in range(8):
                    q = res[7 * rep:7 * rep + 7]
                    v = agree([scores(*c) for c in q], x)[0]
                    null = [agree([scores(c[1][j], c[1]) for c in q], x)[0] for j in range(SHUFFLES)]
                    hits += v > np.mean(null) + 1.96 * np.std(null)
                    val.append(v)
                print(f"companions shared by all clans in {100 * share:.0f}% of places: agreement {np.mean(val):+.3f}, found {hits} of 8", flush=True)
        half = pool.map(clan, [(data[k][h::2], size, 50 + 2 * i + h) for i, k in enumerate(names) for h in (0, 1)], 1) if "--real" in sys.argv else []
    if "--real" in sys.argv:
        own = lambda f, j=None: np.mean([agree([scores(c[0] if j is None else c[1][j], c[1]) for c in half[2 * i:2 * i + 2]], f)[0] for i in range(len(names))])
        for word, f in (("as heard", None), ("likeness of sound taken out", x)):
            v, null = own(f), np.array([own(f, j) for j in range(SHUFFLES)])
            print(f"ceiling, one clan against itself on other days, {word}: {v:+.3f}, shuffled 97.5% {np.quantile(null, .975):+.3f}, z {(v - null.mean()) / null.std():.1f}")
        w = [scores(*c) for c in got]
        for word, f in (("1. as heard", None), ("2. likeness of sound taken out", x)):
            v, n, m = agree(w, f)
            null = np.array([agree([scores(c[1][j], c[1]) for c in got], f)[0] for j in range(SHUFFLES)])
            print(f"{word}: agreement of companions between clans {v:+.3f} over {n} comparisons, shuffled 97.5% {np.quantile(null, .975):+.3f}, p {(1 + (null >= v).sum()) / (1 + SHUFFLES):.4f}, z {(v - null.mean()) / null.std():.1f}")
            print("   " + ", ".join(f"{names[a]}-{names[b]} {m[a, b]:+.2f}" for a, b in itertools.combinations(range(len(names)), 2)))
