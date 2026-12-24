"""After review: is the trace from the click before the last one made by the method? Usage: shuffle.py clall.txt"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(3)
R, L, W = [], [], []
for k, q in pd.read_csv(sys.argv[1], sep=" ").groupby("tag"):
    if len(q) >= 60:
        r, late, _ = s.pauses(q.sss.values)
        m = late > s.LATE
        R.append(r[m]), L.append(late[m]), W.append(np.full(m.sum(), k))
R, L, W = map(np.concatenate, (R, L, W))
order = np.argsort(W, kind="stable")
R, L, W = R[order], L[order], W[order]
start = np.flatnonzero(np.r_[True, W[1:] != W[:-1]])
for word, f in (("pauses of 3.5 to 10.5 gaps from the click before the last", lambda r, l: (r + l >= 3.5) & (r + l < 10.5)), ("the short ones, 2.5 to 3.5 gaps", lambda r, l: (r >= 2.5) & (r < 3.5))):
    get = lambda l: np.cos(2 * np.pi * (R + l))[f(R, l)].mean()
    null = np.array([get(np.concatenate([rng.permutation(x) for x in np.split(L, start[1:])])) for _ in range(500)])
    print(f"{word}: mean cosine {get(L):+.3f}, lateness shuffled within each tag {null.mean():+.3f} (97.5% {np.quantile(null, .975):+.3f}), one-sided p {np.mean(null >= get(L)):.2f}")
a, who = s.gather([(k, R[W == k], L[W == k], None) for k in np.unique(W)], lambda b: b > s.LATE, s.LO, s.HI)
c = np.cos(2 * np.pi * a) - s.smooth(a, s.LO, s.HI)
g = pd.Series(c).groupby(who).sum().values
m, se = c.mean(), np.sqrt((g ** 2).sum()) / len(c)
se2 = np.sqrt(((g - pd.Series(c).groupby(who).size().values * m) ** 2).sum() * len(g) / (len(g) - 1)) / len(c)
print(f"upper end of the vote: {m + 1.96 * se:.4f} as planned, {m + 1.96 * se2:.4f} with the centred error of clusters; limit in the plan 0.0250")
