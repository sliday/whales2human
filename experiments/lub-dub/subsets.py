"""After the review: the three votes on fewer tags, as the plan promised, and without a date that had been scored before.

Usage: python3 -I experiments/lub-dub/subsets.py S06_DIR      (NumPy, SciPy)
"""
import contextlib
import importlib.util
import io
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("v", pathlib.Path(__file__).with_name("score.py"))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
rows = {}
with contextlib.redirect_stdout(io.StringIO()):
    dev = [w for _, r in v.rests(sys.argv[1], v.s.SEEN) for w in r]
    model = np.mean([np.median(W, 0)[:, 0] for _, W, _ in dev], 0)
    for tag, r in v.rests(sys.argv[1], v.s.HELD):
        w = v.way(np.mean([np.median(W, 0)[:, 0] for _, W, _ in r], 0), model)
        rows[tag] = (*np.mean([v.say(tag, *x) for x in r], 0), w[0] - w[1])
FORK, SPENT = ("sw15_085a", "sw15_090b"), ("sw15_100a", "sw15_100b")
for word, out in (("all seven tags", ()), ("without the tags of FORK", FORK), ("without 10 April 2015", SPENT)):
    t = np.array([x for k, x in rows.items() if k not in out])
    p = [v.flips(t[:, i]) for i in (1, 0, 2)]
    print(f"{word}, {len(t)} tags: main vote x{np.exp(t[:, 1].mean()):.2f}, above x1.20 on {(t[:, 1] > np.log(1.2)).sum()}, p {p[0]:.4f}; second p {p[1]:.2f}; third p {p[2]:.2f}; least p possible {.5 ** len(t):.3f}")
