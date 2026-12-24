"""foreign.py TABLES: power again, after the score, if 30% of the clicks followed after the coda belong to other whales
and so do not change with the listener."""
import importlib.util
import multiprocessing
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("coda_loudness", Path(__file__).resolve().with_name("coda_loudness.py"))
cl = importlib.util.module_from_spec(spec)
sys.modules["coda_loudness"] = cl
spec.loader.exec_module(cl)
FOREIGN = 0.3


def world(job):
    k, share, size = job
    rng, out = np.random.default_rng((cl.SEED, 2, k)), []
    for E in cl._E:
        move, rows = rng.uniform(*cl.MOVE) * rng.choice((-1, 1)), []
        for n, (t0, t1, way) in enumerate(E.codas):
            a, b = t0 + move, t1 + move
            if a - cl.BEFORE < E.t[0] or b + cl.WAIT + cl.AFTER > E.t[-1]:
                continue
            for g, pace, now, slope in cl.listeners(E, a, way):
                k = cl.follow(E, E.t[g[-1]], now, slope, a, b)
                v = E.v[k[E.t[k] >= b + cl.WAIT]]
                if rng.random() < share:
                    v = np.maximum(v - size * (rng.random(len(v)) >= FOREIGN), 0)
                    v = v[v > 0]
                rows.append((n, E.v[g].sum() / max(cl.BEFORE / pace, len(g)), v.sum() / max(cl.AFTER / pace, len(v))))
        out.append(np.array(rows).reshape(-1, 3))
    return out


def main():
    cl.load(sys.argv[1])
    with multiprocessing.get_context("fork").Pool() as pool:
        S = cl.Score(pool.map(cl.world, [(k, False, None) for k in range(299)], chunksize=8))
        for share, size in ((0.1, 10), (0.2, 10), (0.3, 10), (0.2, 99)):
            v = [S.verdict(w) for w in pool.map(world, [(k, share, size) for k in range(160)], chunksize=8)]
            found = np.mean([p[0] <= cl.ALPHA and (np.sign(left[:, 0]) == np.sign(x[0])).all() for x, p, _, left in v])
            print(f"{share:.0%} of listeners {'silent' if size == 99 else f'{size} dB fainter'}: mean {np.mean([x[0] for x, *_ in v]):+.2f} dB, found {found:.0%}", flush=True)


if __name__ == "__main__":
    main()
