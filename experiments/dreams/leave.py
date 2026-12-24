"""After the score: does the early excess rest on one whale? Usage: leave.py S06_DIR"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
base = s.rests(sys.argv[1])


def show(word, q):
    r = s.late(q)
    z = np.array([s.late(s.turned(q)) for _ in range(4000)])
    a = sum((j < n / 2).sum() for *_, n, j in q)
    print(f"{word}: {sum(len(x[3]) for x in q)} jolts in {sum(len(x[3]) > 0 for x in q)} rests, place {r:.3f}, first half {a}, two-sided p {(1 + (abs(z - .5) >= abs(r - .5)).sum()) / 4001:.4f}")


for w in sorted(set(s.WHALE.values())):
    show(f"without {w}", [x for x in base if s.WHALE[x[0]] != w])
    show(f"   {w} alone", [x for x in base if s.WHALE[x[0]] == w])
v = np.array([((j + .5) / n).mean() for *_, n, j in base if len(j)])
rng = np.random.default_rng(3)
z = np.array([np.mean([((j + .5) / n).mean() for *_, n, j in s.turned(base) if len(j)]) for _ in range(4000)])
print(f"each rest the same weight: place {v.mean():.3f}, two-sided p {(1 + (abs(z - .5) >= abs(v.mean() - .5)).sum()) / 4001:.4f}")
