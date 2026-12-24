"""Chosen after the score: what size is excluded, and A1's two dates and the three new ones together.

python -I after.py D"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import more_dates as md  # noqa: E402

folder, a1 = sys.argv[1], md.a1

OLD = [("sw18_140a", "sw18_140b"), ("sw19_241a", "sw19_241b")]
R, loud = md.load(Path(folder))
want = {k for p in OLD for k in p}
rows = {k: [] for k in want}
with open(Path(folder) / "clall.txt") as f:
    next(f)
    for line in f:
        _, t, tag, _ = line.split()
        if tag[1:-1] in want:
            rows[tag[1:-1]].append(float(t))
R |= {k: np.unique(v) for k, v in rows.items()}
old = [(a, b, a1.c.PAIRS[a, b]) for a, b in OLD]
ws = np.r_[0., a1.c.WRONG]
a1.bad_times = lambda R, pairs: {k: np.unique(np.r_[v, loud.get(k, [])]) for k, v in md.PLAIN(R, pairs).items()}
for name, pairs in (("three new dates", md.PAIRS), ("two dates of T-429", old), ("all five", old + md.PAIRS)):
    lists = {k: R[k] for p in pairs for k in p[:2]}
    _, _, dates, S, D = a1.evaluate(lists, pairs, a1, ws)
    q = S["N"][:, 0] >= 20
    near, later = a1.fill(D["near"][q]).mean(0), a1.fill(D["contrast"][q]).mean(0)
    x = near[0] - near[1:]
    print(f"   {name:20s} {S['N'][q, 0].sum():5.0f} events on {q.sum()} dates  {near[0]:+.4f}, less wrong clocks {x.mean():+.4f} (95% {np.quantile(x, .025):+.4f} to {np.quantile(x, .975):+.4f})"
          f" p {a1.c.p_upper(near[1:], near[0]):.4f}   less the later window {later[0]:+.4f} p {a1.c.p_upper(later[1:], later[0]):.4f}")
