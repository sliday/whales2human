#!/usr/bin/env python3
"""After the review of #2724. Is the answer of uneven.py the same by other measures? Test 1 as it is and test 3 with the four taken out. Needs numpy. Run: python3 -I measures.py
m is the mean square distance of the whales of one day from the usual pace; the score divides by the sum of m over the days.
1. spread of log m from day to day, as in uneven.py. A tiny day counts as much as a large one
2. spread of m over its mean. 3. share of the largest day in the sum of m. In both, large days weigh most, as in the score"""
import importlib.util, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
spec = importlib.util.spec_from_file_location("taken", pathlib.Path(__file__).with_name("taken.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)


def measures(m):
    return np.stack([np.log(m).std(1), m.std(1) / m.mean(1), m.max(1) / m.sum(1)])


def one(a):
    name, out, e, s, seed = a
    x, rng = T.Set(name), np.random.default_rng([10, seed])
    k = np.exp(e * rng.normal(size=(2500, len(x.units))))
    k /= np.sqrt((k ** 2).mean(1))[:, None]
    y = x.usual + x.spread * k[:, x.u] * (np.sqrt(s) * rng.normal(size=(2500, len(x.units)))[:, x.u] + np.sqrt(1 - s) * rng.normal(size=(2500, len(x.y))))
    f = x.left if out else lambda y: y
    real, made = measures(x.parts(f(x.y[None]))[1]), measures(x.parts(f(y))[1])
    return real[:, 0], np.median(made, 1), 100 * (made >= real).mean(1)


if __name__ == "__main__":
    for name, out in (("test 1", False), ("test 3", True)):
        x = T.Set(name)
        print(f"{name}, {'four' if out else 'nothing'} taken out: {x.D.shape[1]} days, {int(((x.D > 0).sum(0) == 1).sum())} of them with a single pair")
        keys = [(e, s) for s in (0, .6) for e in (0, .5, .8)]
        with ProcessPoolExecutor(8) as ex:
            r = list(ex.map(one, [(name, out, e, s, k) for e, s in keys for k in range(4)]))
        for j, label in enumerate(("spread of log m", "spread of m over its mean", "share of the largest day")):
            print(f"    {label:27s}real {r[0][0][j]:.3f}.  " + "  ".join(f"s {s}, unevenness {e}: middle {np.mean([q[1][j] for q in r[4 * i:4 * i + 4]]):.3f}, as high {np.mean([q[2][j] for q in r[4 * i:4 * i + 4]]):.1f}%" for i, (e, s) in enumerate(keys)))
