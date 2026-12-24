"""After the score: is the shared company more than sound? Usage: attack.py S02.csv --per=1|2|3"""
import importlib.util
import itertools
import pathlib
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def job(a):
    return s.clan(a)


if __name__ == "__main__":
    data, centers = s.load(sys.argv[1])
    names, size, x = sorted(data), len(centers), s.features(centers)
    with Pool(3) as pool:
        got = pool.map(job, [(data[k], size, 900 + i) for i, k in enumerate(names)], 1)
    i, j = np.triu_indices(size, 1)
    n = np.array([len(c) + 1 for c in centers])
    dn = np.abs(n[i] - n[j])
    grid = np.linspace(0, 1, 21)
    curve = np.array([np.interp(grid, np.linspace(0, 1, len(c) + 1), np.r_[0, np.cumsum(c)] / c.sum()) for c in centers])
    dur = np.log([c.sum() for c in centers])
    # a freer model of likeness: cells of click distance, length distance and shape distance, and the two lengths themselves
    q = lambda v, k: np.searchsorted(np.quantile(v, np.linspace(0, 1, k + 1)[1:-1]), v)
    dd, dc = np.abs(dur[i] - dur[j]), np.abs(curve[i] - curve[j]).mean(1)
    cells = np.minimum(dn, 3) * 9 + q(dd, 3) * 3 + q(dc, 3)
    free = np.c_[x, (cells[:, None] == np.unique(cells)[None])[:, 1:], n[i] + n[j], (n[i] - n.mean()) * (n[j] - n.mean()), dur[i] + dur[j]]
    w = [s.scores(*c) for c in got]
    fake = [[s.scores(c[1][k], c[1]) for c in got] for k in range(s.SHUFFLES)]

    def show(word, f, mask=None, only=None):
        def cut(v):
            v = [np.where(mask, u, np.nan) if mask is not None else u for u in v]
            return [v[k] for k in only] if only else v
        r, m, _ = s.agree(cut(w), f)
        null = np.array([s.agree(cut(v), f)[0] for v in fake])
        print(f"{s.PER} groups, {word}: {r:+.3f} over {m}, z {(r - null.mean()) / null.std():.1f}, p {(1 + (null >= r).sum()) / (1 + len(null)):.4f}")

    show("as planned", x)
    show("freer model of likeness", free)
    show("two clicks or more apart, planned model", x, dn >= 2)
    show("two clicks or more apart, as heard", None, dn >= 2)
    show("three clicks or more apart, planned model", x, dn >= 3)
    if s.PER == 2:
        for k, a in enumerate(names):
            show(f"without {a}", x, only=[b for b in range(len(names)) if b != k])
        d = pd.read_csv(sys.argv[1], low_memory=False)
        d = d[(d.date.astype(str).str.len() == 10) & d.clan_name.notna()]
        days = d.groupby("clan_name").date.agg(set)
        print("days on which two clans were heard: " + ", ".join(f"{a}-{b} {len(days[a] & days[b])}" for a, b in itertools.combinations(names, 2) if days[a] & days[b]))
        r = [u.copy() for u in w]
        for v in r:
            k = np.isfinite(v)
            v[k] -= x[k] @ np.linalg.lstsq(x[k], v[k], rcond=None)[0]
        r = np.array(r)
        k = np.isfinite(r)
        v = np.where(k, r, 0)
        top = (v.sum(0) ** 2 - (v ** 2).sum(0)) / 2
        name = lambda t: f"{len(centers[t]) + 1} clicks {centers[t].sum():.2f} s"
        print("largest shares of the sum %.0f: " % top.sum() + "; ".join(f"{name(i[o])} with {name(j[o])} {top[o]:+.0f} in {k[:, o].sum()} clans, scores {np.nanmean(r[:, o]):+.1f}" for o in np.argsort(-np.abs(top))[:8]))
