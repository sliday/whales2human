"""After the score: why do the two programs disagree in the Pacific? Usage: why.py S02.csv S01.csv

The same calls, the values of both programs, and values made free of frequency in more than one way.
The last lines run both measures on made-up days in which every type bunches alike, so the right answer is none.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(7)


def table(d):
    """Per group and type: calls, day correlation, and the lack of days of check.py (computed exactly)."""
    r = s.bunching(d)
    lack = []
    for x in r.itertuples():
        q = d[d.group == x.group]
        seen = want = 0
        for _, p in q.groupby("stratum"):
            n = p.groupby("day").size().values
            k = (p.type == x.type).sum()
            # chance that a day of n calls holds none of the k, all calls of the stratum dealt out
            N = n.sum()
            i = np.arange(k)
            none = np.array([np.prod(np.clip((N - m - i) / (N - i), 0, 1)) for m in n])
            want += (1 - none).sum()
            seen += p[p.type == x.type].day.nunique()
        lack.append((want - seen) / want)
    return r.assign(lack=lack)


def neighbors(y, calls, both_sides=False):
    order = np.argsort(np.argsort(calls, kind="stable"), kind="stable")
    out = np.full(len(y), np.nan)
    for i in range(len(y)):
        if both_sides:
            if order[i] < 2 or order[i] > len(y) - 3:
                continue
            near = np.flatnonzero((abs(order - order[i]) <= 2) & (order != order[i]))
        else:
            near = np.array(sorted((j for j in range(len(y)) if j != i), key=lambda j: abs(order[j] - order[i]))[:4])
        out[i] = np.mean(y[i] > y[near]) + .5 * np.mean(y[i] == y[near]) - .5
    return out


def line(r, col, degree=1):
    out = pd.Series(np.nan, r.index)
    for _, q in r.groupby("group"):
        y, x = rankdata(q[col]) / len(q), np.log(q.share.values)
        left = y - np.polyval(np.polyfit(x, y, degree), x)
        out[q.index] = left / left.std()
    return out


def near(r, col, both=False):
    out = pd.Series(np.nan, r.index)
    for _, q in r.groupby("group"):
        out[q.index] = neighbors(q[col].values, q.calls.values, both)
    return out


def p(r, v, k=3000):
    m = s.matrix(r.assign(v=v), "v")
    real = s.agree(m)
    return real, (1 + sum(s.agree(s.deal(m, rng)) >= real for _ in range(k))) / (k + 1)


def ways(r, k=3000):
    return {"day correlation, line (score.py)": p(r, line(r, "rho"), k), "day correlation, 4 neighbors": p(r, near(r, "rho"), k),
            "day correlation, 2 rarer and 2 commoner": p(r, near(r, "rho", True), k),
            "lack of days, 4 neighbors (check.py)": p(r, near(r, "lack"), k), "lack of days, 2 rarer and 2 commoner": p(r, near(r, "lack", True), k),
            "lack of days, line": p(r, line(r, "lack"), k), "lack of days, curve": p(r, line(r, "lack", 2), k)}


d = s.read(sys.argv[1:3])["Pacific"]
r = table(d)
for name, (a, b) in ways(r).items():
    print(f"{name:42} r {a:+.2f}  p {b:.4f}")
for col in ("rho", "lack"):
    v = near(r, col)
    print(f"{col}: value by 4 neighbors against frequency, rank correlation {pd.Series(v).corr(np.log(r.share), 'spearman'):+.2f}; "
          f"rarest two of a group {v[r.groupby('group').calls.rank() <= 2].mean():+.2f}, commonest two {v[r.groupby('group').calls.rank(ascending=False) <= 2].mean():+.2f}")
print("made-up days, every type bunching alike: share of 60 worlds with p < .025")
hits = {}
for _ in range(60):
    parts = []
    for (g, st), q in d.groupby(["group", "stratum"]):
        share = q.type.value_counts(normalize=True)
        for day, n in q.groupby("day").size().items():
            mix = rng.dirichlet(share.values * (1 / r.rho.mean() - 1) + 1e-9)
            parts.append(pd.DataFrame(dict(group=g, stratum=st, day=day, type=rng.choice(share.index, n, p=mix / mix.sum()))))
    for name, (_, b) in ways(table(pd.concat(parts, ignore_index=True)), 200).items():
        hits[name] = hits.get(name, 0) + (b < .025)
for name, n in hits.items():
    print(f"   {name:42} {n / 60:.2f}")
