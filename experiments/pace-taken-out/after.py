#!/usr/bin/env python3
"""Chosen after the score. Needs numpy. Run: python3 -I after.py
1. How often do unrelated whales (s = 0) reach the score left of test 3, by how uneven the days are, and how wide is their range beside the real one?
2. Which of the four makes the scores fall?"""
import importlib.util, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
spec = importlib.util.spec_from_file_location("taken", pathlib.Path(__file__).with_name("taken.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)


def edge(a):
    e, seed = a
    x, rng = T.Set("test 3"), np.random.default_rng([8, seed])
    k = np.exp(e * rng.normal(size=(5000, len(x.units))))
    k /= np.sqrt((k ** 2).mean(1))[:, None]
    y = x.left(x.usual + x.spread * rng.normal(size=(5000, len(x.y))) * k[:, x.u])
    real = x.left(x.y[None])
    return (x.score(y) >= x.score(real)[0]).mean(), (x.width(y[:1000]) <= x.width(real, 4000)[0]).mean()


def one(name):
    """The numbers of pace.py one by one, from the table again"""
    import csv
    r = list(csv.DictReader(open(T.ADEON / f"{T.SETS[name]}.csv")))
    c = lambda k: np.array([float(q[k]) for q in r])
    share = c("steady") / (c("end") - c("start") + 60)
    clock = np.c_[np.sin(np.pi * c("hour") / 12), np.cos(np.pi * c("hour") / 12)]
    sets = {"noise": c("noise"), "loudness": c("snr"), "gaps": share * c("pace"), "clock": clock, "noise, loudness and clock": np.c_[c("noise"), c("snr"), clock]}
    x, out = T.Set(name), []
    for k, v in sets.items():
        X = np.c_[np.ones(len(r)), v]
        y = x.y - X @ np.linalg.lstsq(X, x.y, rcond=None)[0]
        out.append(f"{k} {x.score(y[None])[0]:+.2f}")
    return f"  {name}: nothing {x.score(x.y[None])[0]:+.2f}, " + ", ".join(out) + f", all four {x.score(x.left(x.y[None]))[0]:+.2f}"


if __name__ == "__main__":
    U = (0, .5, .8, 1, 1.2)
    with ProcessPoolExecutor(8) as ex:
        a = list(ex.map(edge, [(u, k) for u in U for k in range(8)]))
        b = list(ex.map(one, T.SETS))
    print("Test 3, four taken out: unrelated whales that score at least as high as the real ones, 40,000 worlds, and worlds with a range as narrow as the real one")
    for i, u in enumerate(U):
        v = np.mean(a[8 * i:8 * i + 8], 0) * 100
        print(f"  unevenness {u:.1f}: {v[0]:5.2f}%   as narrow {v[1]:4.1f}%")
    print("Score with one of them taken out")
    print("\n".join(b))
