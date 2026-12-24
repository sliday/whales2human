#!/usr/bin/env python3
"""Chosen after the score. Do the verdicts near zero hang on the chance numbers? Forty other seeds for the factor and for the runs drawn again.
Needs numpy. Run: python3 -I seeds.py"""
import importlib.util, os, pathlib
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from concurrent.futures import ProcessPoolExecutor
import numpy as np
spec = importlib.util.spec_from_file_location("runs", pathlib.Path(__file__).with_name("runs.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


def ends(a):
    top, w, seed = a
    mean, c, (lo, hi) = top.sum() / w.sum(), R.C.factor(w, 1000 + seed), R.C.drawn((top / w)[None], w, 20_000, 1000 + seed)
    return mean - c * (mean - lo[0]), mean + c * (hi[0] - mean)


if __name__ == "__main__":
    jobs, names = [], []
    for name, (_, days) in R.findings().items():
        (top, w), u = np.array(list(days.values()), float).T, R.stays(list(days))
        jobs += [(np.bincount(u, top), np.bincount(u, w), k) for k in range(40)]
        names.append(name)
    with ProcessPoolExecutor(8) as ex:
        res = np.array(list(ex.map(ends, jobs, chunksize=4))).reshape(len(names), 40, 2)
    print("Widened interval from runs with 40 other seeds: middle, lowest and highest lower end, middle upper end, seeds that leave out 0")
    for n, r in zip(names, res):
        print(f"  {n:32s}lower end {np.median(r[:, 0]):+.3f} ({r[:, 0].min():+.3f} to {r[:, 0].max():+.3f}), upper end {np.median(r[:, 1]):+.3f}, leaves out 0 in {((r[:, 0] > 0) | (r[:, 1] < 0)).sum()} of 40")
