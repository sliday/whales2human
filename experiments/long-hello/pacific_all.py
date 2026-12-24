"""After review: the Pacific line with every numbered call. Usage: python3 -I pacific_all.py S02.csv

score.py read coda_number as a plain number, which drops rows such as "A12". Here the last run of digits is the order.
"""
import re
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
d = pd.read_csv(sys.argv[1], dtype=str)
d["n"] = d.nclicks.astype(float)
last = lambda v: float(re.findall(r"\d+", v)[-1]) if isinstance(v, str) and re.search(r"\d", v) else np.nan
for word, k in (("plain numbers only, as in score.py", pd.to_numeric(d.coda_number, errors="coerce")), ("all rows, by the last digits", d.coda_number.map(last)), ("all rows, in the order of the file", pd.Series(np.arange(len(d)), d.index))):
    q = d.assign(k=k).dropna(subset=["k", "date"]).sort_values("k", kind="stable")
    U = [(t[1], v.n.values) for t, v in q.groupby(["grpvar", "date"]) if len(v) >= 6]
    day, x, z = {}, [], []
    for t, v in U:
        f = (v - (v.sum() - v) / (len(v) - 1))
        day.setdefault(t, []).append((f[0], f[rng.integers(len(v), size=2000)]))
    m = np.array([np.mean([a for a, _ in w]) for w in day.values()])
    z = np.mean([np.mean([b for _, b in w], 0) for w in day.values()], 0)
    b = m[rng.integers(len(m), size=(4000, len(m)))].mean(1)
    print(f"{word}: {len(U)} days of groups, {sum(len(v) for _, v in U)} calls, first call {m.mean():+.2f} ({np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f}), one-sided p {np.mean(z >= m.mean()):.2f}")
