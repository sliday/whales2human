"""After #1813: can missed clicks make the order? Usage: miscount.py S02.csv

Calls next to each other that differ by one click are cut to the first of them, in the record. In the shuffles such
neighbours are forbidden too. What is left cannot come from one missed click.
"""
import importlib.util
import pathlib
import random
import sys
from multiprocessing import Pool

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def one(job):
    name, parts, seed = job
    rng = random.Random(seed)
    near = lambda a, b: abs(ord(a) - ord(b)) <= 1  # letters are click counts here
    flat = []
    for p in parts:
        out = []
        for c in p:
            if not out or not near(out[-1], c):
                out.append(c)
        if len(out) >= 8:
            flat.append("".join(out))

    def mix(p):
        x, n = list(p), len(p)
        for _ in range(12 * n):
            i = rng.randrange(n)
            b = i // 10 * 10
            j = rng.randrange(b, min(n, b + 10))
            if x[i] == x[j]:
                continue
            x[i], x[j] = x[j], x[i]
            if any(0 <= k < n - 1 and near(x[k], x[k + 1]) for k in (i - 1, i, j - 1, j)):
                x[i], x[j] = x[j], x[i]
        return "".join(x)

    return name, sum(map(len, flat)), s.entropy(flat), [s.entropy([mix(p) for p in flat]) for _ in range(200)]


if __name__ == "__main__":
    s.types = lambda gaps: [chr(200 + len(g)) for g in gaps]
    with Pool(7) as pool:
        res = pool.map(one, [(k, v, 60 + i) for i, (k, v) in enumerate(s.pacific(sys.argv[1]).items())], 1)
    for k, n, r, null in res:
        print(f"{k}: {n} calls, order takes {np.mean(null) - r:+.3f} bits (z {(np.mean(null) - r) / np.std(null):.1f})")
    r, null = np.mean([x[2] for x in res]), np.mean([x[3] for x in res], 0)
    print(f"seven clans: {null.mean() - r:+.3f} bits, z {(null.mean() - r) / null.std():.1f}, reached by {(null <= r).sum()} of {len(null)}")
