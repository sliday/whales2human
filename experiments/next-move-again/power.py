"""Power of again.py, with the twelve old tags standing in for the new ones. power.py S06 retag.csv
Codas stay in place and departures are drawn from the frozen forecast, so neither the true fit nor the new tags are used."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import again as g

B = {}


def start(a, b):
    old = {k.split("/")[-1]: v for v, k in (line.split() for line in (g.HERE.parent / "next-move" / "inputs.sha256").read_text().splitlines())}
    B["T"], B["F"] = g.table({t: g.depth(a, t, old) for t in g.OLD}, g.codas(b, g.OLD)), json.loads((g.HERE / "frozen.json").read_text())


def world(a):
    kind, size, seed = a
    rng, F, T = np.random.default_rng(seed), B["F"], []
    for r in B["T"]:
        b = np.array(F[kind]["with"])
        e = r["off"] + r["Z"] @ b[:-1] + np.log(size) * g.cue(r, kind) * g.rows(r, kind)
        y = (rng.random(len(e)) < 1 / (1 + np.exp(-e))).astype(float)
        keep = np.concatenate([np.arange(len(k)) <= (np.flatnonzero(k)[0] if k.any() else len(k)) for k in np.split(y, np.flatnonzero(np.diff(r["n"])) + 1)])
        T.append(r | {"y": y[keep]} | {k: r[k][keep] for k in ("off", "Z", "t", "n")})
    p = g.test(T, F, kind, rng, 99)
    return p[2] <= .05 and p[0] > 0


def main():
    J = [(k, s) for k in ("any", "other") for s in (1, .45, .18, .1)]
    with ProcessPoolExecutor(6, initializer=start, initargs=tuple(sys.argv[1:3])) as ex:
        hit = list(ex.map(world, [(*j, n) for j in J for n in range(150)], chunksize=10))
    for i, (k, s) in enumerate(J):
        print(f"{k}: chance x{s}: found in {np.mean(hit[150 * i:150 * i + 150]):.0%} of 150 made-up seas")


if __name__ == "__main__":
    main()
