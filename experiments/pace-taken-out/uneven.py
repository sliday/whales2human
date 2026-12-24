#!/usr/bin/env python3
"""Chosen after the score. How uneven do the real days look beside made-up ones? Needs numpy. Run: python3 -I uneven.py
Unevenness: the spread, from day to day, of the logarithm of the mean square distance of whales from the usual pace."""
import importlib.util, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
spec = importlib.util.spec_from_file_location("taken", pathlib.Path(__file__).with_name("taken.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
U = (0, .5, .8, 1.2)


def one(a):
    name, e, s, out, seed = a
    x, rng = T.Set(name), np.random.default_rng([9, seed])
    k = np.exp(e * rng.normal(size=(1000, len(x.units))))
    k /= np.sqrt((k ** 2).mean(1))[:, None]
    y = x.usual + x.spread * k[:, x.u] * (np.sqrt(s) * rng.normal(size=(1000, len(x.units)))[:, x.u] + np.sqrt(1 - s) * rng.normal(size=(1000, len(x.y))))
    f = x.left if out else lambda y: y
    un = lambda y: np.log(x.parts(f(y))[1]).std(1)
    return un(x.y[None])[0], np.median(un(y)), np.mean(un(y) >= un(x.y[None])[0])


if __name__ == "__main__":
    keys = [(n, o, e, s) for n in T.SETS for o in (False, True) for e in U for s in (0, .6)]
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(one, [(n, e, s, o, k) for n, o, e, s in keys for k in range(4)]))
    r = {k: np.mean(res[4 * i:4 * i + 4], 0) for i, k in enumerate(keys)}
    print("Share of made-up worlds with days at least as uneven as the real ones, s = 0 and s = 0.6")
    for n in T.SETS:
        for o in (False, True):
            print(f"  {n}, {'four taken out' if o else 'nothing taken out':18s} real {r[n, o, 0, 0][0]:.2f}.  " + "  ".join(f"made-up {e:.1f}: {100 * r[n, o, e, 0][2]:5.1f}% and {100 * r[n, o, e, .6][2]:5.1f}%" for e in U))
