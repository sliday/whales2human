"""The frozen model on whales it was not fitted to, in the same sea: april.py GOC [--plan]

Kilometres apart: the four whales tagged on 2 April 2007. Far apart: 4405963 against them, over 20 km. Rules: plan.md
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

import goc
import next_move as m

APRIL = ["4400829", "4405883", "4405910", "4405922"]
SETS = {"kilometres apart": list(combinations(APRIL, 2)), "over 20 km apart": [("4405963", x) for x in APRIL]}
START = 3 * 3600                                                       # seconds after the later record of a pair begins
BASE = {}


def tables(folder):
    W = {k: m.Whale(*v) for k, v in goc.load(folder).items() if k in APRIL + ["4405963"]}
    model = json.loads(Path(__file__).with_name("model.json").read_text())["leave"]
    R, out = {k: m.rows(w, "leave") for k, w in W.items()}, {}
    for name, pairs in SETS.items():
        T = []
        for a, b in pairs:
            for x, c in ((a, b), (b, a)):
                X, y, t, n = R[x]
                ok = (m.states(W[c], t) >= 0) & (t >= max(W[a].t0, W[b].t0) + START)
                if y[ok].sum():
                    T.append({"date": a + "-" + b, "pair": (x, c), "off": (X @ np.array(model["own"]))[ok], "y": y[ok], "t": t[ok], "n": n[ok], "c": W[c]})
        out[name] = T
    return out, model["companion"]


def start(folder):
    BASE["T"], BASE["b"] = tables(folder)


def world(a):
    name, x, seed = a
    T, beta, rng = BASE["T"][name], BASE["b"], np.random.default_rng(seed)
    level = m.shift(np.concatenate([r["off"] for r in T]), np.concatenate([r["y"] for r in T]))
    U = [r | {"c": m.Shifted(r["c"], q)} for r, q in zip(T, m.moves(T, rng))]
    U = m.made_up(U, [r["off"] + level + np.log(x) * (m.states(r["c"], r["t"]) == 1) for r in U], rng)
    return m.test(U, beta, rng, 59)[2] <= .05


def main():
    if "--plan" in sys.argv:
        J = [(k, x) for k in SETS for x in (1, 1.64, 2.5)]
        with ProcessPoolExecutor(6, initializer=start, initargs=(sys.argv[1],)) as ex:
            hit = list(ex.map(world, [(*j, n) for j in J for n in range(50)], chunksize=5))
        for i, (k, x) in enumerate(J):
            print(f"{k}: chance raised x{x}: found in {np.mean(hit[50 * i:50 * i + 50]):.0%} of 50 made-up seas")
        return
    start(sys.argv[1])
    for k, T in BASE["T"].items():
        r, null, p = m.test(T, BASE["b"], np.random.default_rng(3))
        print(f"{k}: {sum(int(q['y'].sum()) for q in T)} events of ordered pairs; frozen model adds {r:+.4f} bits per event, on slid records {null.mean():+.4f} ({np.percentile(null, 2.5):+.4f} to {np.percentile(null, 97.5):+.4f}), p {p:.4f}")


if __name__ == "__main__":
    main()
