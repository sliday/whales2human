#!/usr/bin/env python3
"""Chosen after the score. Needs numpy. Run: python3 -I after.py
1. Do whales of other days score far below 0 in made-up worlds as well, and is that the score of unrelated whales?
2. How uneven must days be before tests 2 and 3 allow s = 0?"""
import csv, importlib.util, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
spec = importlib.util.spec_from_file_location("days", pathlib.Path(__file__).with_name("days.py"))
Q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(Q)
TESTS = list(Q.SETS)[1:4]


def others(a):
    """As strangers() of pace.py, with days in place of hours: one whale of a pair gives way to one of the same season at least 3 dates away"""
    name, s = a
    x, rng = Q.Set(name), np.random.default_rng(3)
    y = x.y[None] if s is None else x.world(s, "bell", 4, 1000)
    z = np.clip(y - ((y @ x.U) @ x.S)[:, x.s[x.u]], -.5, .5)
    when = np.array([np.datetime64(f"{u[-8:-4]}-{u[-4:-2]}-{u[-2:]}") for u in x.units])[x.u]
    season = x.s[x.u]
    give = [np.flatnonzero((season == season[i]) & (abs(when - when[i]) >= np.timedelta64(3, "D"))) for i, _ in x.p]
    keep = [k for k, g in enumerate(give) if len(g)]
    day = np.unique(x.d[keep], return_inverse=True)[1]
    D, out = np.eye(day.max() + 1)[day] / np.bincount(day), []
    for r in range(1000):
        w = z[0 if s is None else r]
        a = w[[x.p[k][rng.integers(2)] for k in keep]]
        b = w[[give[k][rng.integers(len(give[k]))] for k in keep]]
        out.append(((a * b) @ D).sum() / (((a * a + b * b) / 2) @ D).sum())
    return np.mean(out)


def uneven(a):
    """Share of worlds with s = 0 that score at least the real value, and share with a drawn range as wide as the real one"""
    name, e = a
    x, rng = Q.Set(name), np.random.default_rng(9)
    n, m = x.parts(x.y[None])
    lo, hi = x.drawn(n, m, 4000)
    k = np.exp(e * rng.normal(size=(10_000, len(x.units))))
    k /= np.sqrt((k ** 2).mean(1))[:, None]
    N, M = x.parts(x.y.std() * rng.normal(size=(10_000, len(x.y))) * k[:, x.u])
    return e, 100 * np.mean(N.sum(1) / M.sum(1) >= n.sum() / m.sum())


if __name__ == "__main__":
    with ProcessPoolExecutor(8) as ex:
        a = list(ex.map(others, [(n, s) for n in TESTS for s in (None, 0, .3, .6, .7)]))
        b = list(ex.map(uneven, [(n, e) for n in TESTS[1:] for e in (0, .4, .8, 1.2, 1.6, 2)]))
    print("Score of whales of other days: the real ones, then made-up ones by true s")
    for i, n in enumerate(TESTS):
        r = a[5 * i:5 * i + 5]
        print(f"  {n:36s}real {r[0]:+.2f}   " + "  ".join(f"s {s}: {v:+.2f}" for s, v in zip((0, .3, .6, .7), r[1:])))
    print("Unrelated whales (s = 0) that score at least as high as the real ones, %, by how uneven the days are (0.8 is 'very uneven')")
    for i, n in enumerate(TESTS[1:]):
        print(f"  {n:36s}" + "  ".join(f"{e}: {v:.2f}" for e, v in b[6 * i:6 * i + 6]))
