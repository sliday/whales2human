"""checks.py TABLES: looks chosen after the score. Other windows and rules, a wrong direction, and echoes."""
import importlib.util
import multiprocessing
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("coda_loudness", Path(__file__).resolve().with_name("coda_loudness.py"))
cl = importlib.util.module_from_spec(spec)
sys.modules["coda_loudness"] = cl
spec.loader.exec_module(cl)


def run(label, moves=299):
    with multiprocessing.get_context("fork").Pool() as pool:
        real, *null = pool.map(cl.world, [(k, False, None) for k in range(-1, moves)], chunksize=8)
    S = cl.Score(null)
    x, p, half, _ = S.verdict(real)
    print(f"{label}: {sum(len(np.unique(q[:, 0])) for q in real)} codas, {sum(map(len, real))} listeners; signed {x[0]:+.2f} "
          f"({x[0] - half[0]:+.2f} to {x[0] + half[0]:+.2f}) p {p[0]:.2f}; size {x[1]:+.2f} ({x[1] - half[1]:+.2f} to {x[1] + half[1]:+.2f}) p {p[1]:.2f}", flush=True)
    return S, real


def main():
    cl.load(sys.argv[1])
    S, real = run("as planned, 299 moves")
    eq = np.array([[S.per_coda(e, q).mean(0) for e, q in enumerate(w)] for w in [real]])[0]
    print("   encounters counted equally:", (eq.mean(0) - S.base).round(2).tolist())
    # how often does another direction stand in for the listener? the same follower, set 0.6 ms aside
    hit = due = 0
    for E in cl._E:
        for t0, t1, way in E.codas:
            for g, pace, now, slope in cl.listeners(E, t0, way):
                k = cl.follow(E, E.t[g[-1]], now + 0.6, slope, t0, t1)
                hit += (E.t[k] >= t1 + cl.WAIT).sum()
                due += cl.AFTER / pace
    print(f"   clicks found 0.6 ms beside the listener: {hit / due:.0%} of those due")
    keep = [E.codas for E in cl._E]
    after, apart = cl.AFTER, cl.APART
    cl.AFTER = 5.0
    run("5 s after")
    cl.AFTER = 30.0
    run("30 s after")
    cl.AFTER = after
    for E, c in zip(cl._E, keep):
        E.codas = [x for i, x in enumerate(c) if not i or x[0] - c[i - 1][0] > 30]
    run("30 s without a coda before")
    for E, c in zip(cl._E, keep):
        E.codas = c
    cl.APART = 3.0
    run("listener at least 3 ms (about 7 degrees) away")
    cl.APART = apart


if __name__ == "__main__":
    main()
