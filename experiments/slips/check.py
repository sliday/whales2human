"""Second calculation, no shared code. Usage: check.py S19A.csv  (NumPy, pandas, SciPy)"""
import sys

import numpy as np
import pandas as pd
from scipy.stats import binom, binomtest

d = pd.read_csv(sys.argv[1], low_memory=False)
d = d[d.Tag != "sw133b"]
hebrew = {"מרץ": "3", "אפר": "4", "מאי": "5"}  # the table spells some dates twice
parts = d.Date.astype(str).str.replace("/", "-").str.split("-", expand=True)
d["Date"] = pd.to_datetime(dict(year=parts[2].astype(int), month=[int(next((v for k, v in hebrew.items() if m.startswith(k)), m)) for m in parts[1]], day=parts[0].astype(int)))
n = d.groupby(["Date", "Tag"], sort=False).size().reset_index(name="n")
d = d.merge(n.loc[n.groupby("Date").n.idxmax(), ["Date", "Tag"]]).sort_values(["Date", "Whale", "TsTo"], kind="stable")
G = np.nan_to_num(d[[f"ICI{k}" for k in range(1, 41)]].to_numpy(float))
L = (G > 0).sum(1)
d, G, L = d[L >= 2], G[L >= 2], L[L >= 2]
logs = [np.log(g[g > 0]) for g in G]
who = pd.factorize(d.Date.astype(str) + "/" + d.Whale.astype(str))[0]
start, stop = d.TsTo.to_numpy(float), d.TsTo.to_numpy(float) + G.sum(1)
near = lambda a, b, lim: np.abs(a - b).mean() < lim


def score(limit):
    twins = lambda i: sum(near(logs[i], logs[j], .10) for j in np.flatnonzero((who == who[i]) & (L == L[i])))
    out = {"broken": [], "ornament": [], "back": []}
    for i in range(len(L) - 1):
        j = i + 1
        if who[i] != who[j] or L[i] == L[j] or not 0 < start[j] - stop[i] < 10:
            continue
        s, f = (i, j) if L[i] < L[j] else (j, i)
        k = L[s]
        front, back = near(logs[s], logs[f][:k], limit), near(logs[s], logs[f][-k:], limit)
        if front == back:
            continue
        a, b = twins(s), twins(f)
        item = (s < f, d.Date.iloc[i], start[j] - stop[i])
        if back and b >= 2 * a:
            out["back"].append(item)
        if front and b >= 2 * a:
            out["broken"].append(item)
        elif front and a >= 2 * b:
            out["ornament"].append(item)
    return out


for limit in (.07, .10, .15):
    for name, q in score(limit).items():
        k, m = sum(x[0] for x in q), len(q)
        if m:
            print(f"limit {limit:.2f} {name:8s}: short first {k} of {m}, one-sided p {binom.sf(k - 1, m, .5):.4f}, two-sided {binomtest(k, m).pvalue:.4f}, days {len({x[1] for x in q})}, median pause short first {np.median([x[2] for x in q if x[0]] or [np.nan]):.1f} s, full first {np.median([x[2] for x in q if not x[0]] or [np.nan]):.1f} s")
        if name == "broken" and limit == .10:
            print(f"   upper 95% limit {100 * binomtest(k, len(L)).proportion_ci().high:.2f} short-first broken pairs in 100 calls ({k} in {len(L)})")
