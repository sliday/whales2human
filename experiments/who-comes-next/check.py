"""Second program, no shared code. usage: check.py TABLE"""
import sys
import numpy as np, pandas as pd
from scipy.stats import binom

t = pd.read_csv(sys.argv[1], parse_dates=["Date"]).set_index("Date")
rare = ["UNK", "C", "G", "I", "K", "KK", "P", "QQ", "X", "Y"]
M = t[["A", "D", "F", "F&U", "J", "L", "N", "Q", "R", "S", "T", "U", "V", "Z", "Male"]].copy()
M["UNK"] = t[rare].max(axis=1)
M = M[sorted(M.columns)]                       # alphabetical, for the last tie rule
V, year = M.to_numpy(int), M.index.year.to_numpy()
new = np.r_[True, np.diff(M.index.values).astype("timedelta64[D]").astype(int) != 1]
pos = np.arange(len(V)) - np.maximum.accumulate(np.where(new, np.arange(len(V)), 0))
second = np.flatnonzero(~new)                  # rows whose day before is also a row
for name, use in (("block", second[pos[second] % 2 == 1]), ("all", second)):
    hit = {m: [] for m in ("LAST", "ZERO", "LAST_k", "MARKOV_k")}; busy = []
    for b in use:
        x, y, k = V[b - 1], V[b], V[b].sum()
        days = V[year != year[b]].sum(0)
        tr = second[year[second] != year[b]]
        same = V[tr - 1] == x                  # per state: training day in the same status
        mk = ((same & (V[tr] == 1)).sum(0) + 1) / (same.sum(0) + 2)
        for m, s in (("LAST_k", x), ("MARKOV_k", mk)):
            p = np.zeros_like(x); p[np.lexsort((np.arange(16), -days, -s))[:k]] = 1
            hit[m].append((p == y).all())
        hit["LAST"].append((x == y).all()); hit["ZERO"].append(k == 0)
        busy.append(x.any() and y.any() and (x != y).any())
    p0 = max(np.mean(hit["LAST_k"]), np.mean(hit["MARKOV_k"])); q = binom.sf(48, 72, p0)
    print(name, {m: f"{sum(v)}/{len(v)}" for m, v in hit.items()}, f"p0 {p0:.4f} q1 {q:.4f} q10 {1-(1-q)**10:.4f}")
    busy = np.array(busy)
    print("   both days with whales, not the same:", busy.sum(), {m: int(np.array(v)[busy].sum()) for m, v in hit.items()})
