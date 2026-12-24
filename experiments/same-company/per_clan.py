"""After review: do near-equal calls stand side by side in every clan? Usage: per_clan.py S02.csv --per=1|2|3"""
import importlib.util
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def job(a):
    return s.clan(a)


if __name__ == "__main__":
    data, centers = s.load(sys.argv[1])
    names, size = sorted(data), len(centers)
    i, j = np.triu_indices(size, 1)
    n = np.array([len(c) + 1 for c in centers])
    near = np.abs(n[i] - n[j]) <= 1
    with Pool(3) as pool:
        got = pool.map(job, [(data[k], size, 70 + a) for a, k in enumerate(names)], 1)
    for k, (true, shuffled) in zip(names, got):
        r, z = true[near].sum(), shuffled[:, near].sum(1)
        print(f"{s.PER} groups, {k}: neighbours at most one click apart {r:.0f}, shuffled {z.mean():.0f}, z {(r - z.mean()) / z.std():+.1f}")
