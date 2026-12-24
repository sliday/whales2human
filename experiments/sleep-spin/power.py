"""After the score: how strong a side would the vote have found? Usage: power.py S06_DIR"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(2)
T = s.turns(sys.argv[1])
r = {t: np.array([[v[v[:, 4] == k, 1].sum() * 60 / v[v[:, 4] == k, 0].sum(), v[v[:, 4] == k, 0].sum()] for k in np.unique(v[:, 4])]) for t, v in T.items()}
for add in (0, 5, 8, 10, 15):
    hit = np.mean([s.flips([np.average(v[:, 0] * rng.choice([-1, 1], len(v)) + add, weights=v[:, 1]) for v in r.values()]) < .05 for _ in range(1000)])
    print(f"a steady turn of {add} degrees a minute added to rests of random sign: found in {100 * hit:.0f}%")
