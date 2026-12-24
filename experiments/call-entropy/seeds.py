"""After review: does the test of direction hang on the start of k-means and on the unit that is turned round?

Usage: seeds.py S02.csv S19A.csv --part=0..3   (ten seeds in each part)
"""
import importlib.util
import itertools
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
part = next(int(a[7:]) for a in sys.argv if a.startswith("--part="))


def by_day(path):
    d = pd.read_csv(path, low_memory=False)
    d = d[d.Tag != "sw133b"].copy()
    d["Date"] = d.Date.map(s.day_of)
    n = d.groupby(["Date", "Tag"]).size()
    d = d[[n[a, b] == n[a].max() for a, b in zip(d.Date, d.Tag)]].reset_index(drop=True)
    g = s.gaps_of(d)
    keep = [len(x) >= 2 for x in g]
    d, g = d[keep].copy(), [x for x in g if len(x) >= 2]
    d["t"] = s.types(g)
    return [(day, "".join(q.t)) for (day, _), q in d.sort_values("TsTo").groupby(["Date", "Whale"]) if len(q) >= s.LEAST]


def whole_days(rows):
    """All sequences of one day are read backward together, every choice of days once"""
    days = sorted({a for a, _ in rows})
    pair = {}
    for a, p in rows:
        c = s.collapse(p)
        for x, y in zip(c, c[1:]):
            v = pair.setdefault((min(x, y), max(x, y)), [np.zeros(len(days)), 0])
            v[0][days.index(a)] += 1 if x < y else -1
            v[1] += 1
    m, w = np.array([v[0] for v in pair.values()]), np.array([v[1] for v in pair.values()])
    turn = np.array([(1, *q) for q in itertools.product((1, -1), repeat=len(days) - 1)]).T
    z = ((m @ turn) ** 2 / w[:, None]).sum(0)
    return (z >= z[0] - 1e-9).mean(), len(days)


for seed in range(10 * part + 1, 10 * part + 11):
    s.SEED = seed
    rows = by_day(sys.argv[2])
    sea = [p for v in s.pacific(sys.argv[1]).values() for p in v]
    q, n = whole_days(rows)
    print(f"seed {seed}: Dominica {len(rows)} sequences, each turned alone p {s.direction([p for _, p in rows])[2]:.4f}, whole days turned p {q:.4f} ({n} days); Pacific p {s.direction(sea, 2000)[2]:.4f}", flush=True)
