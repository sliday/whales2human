"""After the score: a late click, any break of the beat, or a lost click? Exploration.

Usage: python3 -I experiments/late-click/curve.py clall.txt ListOfTagsUsed.txt
Chance of a pause next, by the latest gap against the median of the five before, over that of the same tag at
the same length of series and depth. A lost click makes a gap twice as long, so it gathers near +100%.
"""
import sys

import numpy as np
import pandas as pd

EDGES = np.array([0, .8, .9, .95, .98, 1.02, 1.05, 1.1, 1.2, 1.4, 1.7, 2.3, 99])
d = pd.read_csv(sys.argv[1], sep=" ", index_col=None)
place = pd.read_csv(sys.argv[2], sep=r"\s+").set_index("tag").location
seen, want, sea, turned = {}, {}, {}, {}
for tag, q in d.groupby("tag"):
    q = q.sort_values("sss")
    g, z = np.diff(q.sss.values), q.z.values
    ok, n = (g >= .2) & (g <= 2.5), len(g)
    run = np.arange(n) - np.maximum.accumulate(np.where(ok, -1, np.arange(n)))
    at = np.flatnonzero((run >= 21) & ok)
    at = at[at + 1 < n]
    after = g[at + 1]
    keep = (after >= 3) | ((after >= .2) & (after <= 2.5))
    at, stop = at[keep], (after >= 3)[keep]
    if stop.sum() < 10:
        continue
    w = np.lib.stride_tricks.sliding_window_view(g, 6)[at - 5]
    ratio = w[:, 5] / np.median(w[:, :5], 1)
    b = np.searchsorted(EDGES, ratio, side="right") - 1
    cell = pd.factorize(np.floor(np.log(run[at]) * 4).astype(int) * 1000 + np.floor(z[at + 1] / 200).astype(int))[0]
    risk = (np.bincount(cell, stop) / np.bincount(cell))[cell]
    k = len(EDGES) - 1
    seen[tag], want[tag] = np.bincount(b, stop, k), np.bincount(b, risk, k)
    turned[tag] = np.bincount(b, minlength=k) / len(b)
    sea[tag] = place.get(tag, "not listed")
S, W, T = (pd.DataFrame(x).T for x in (seen, want, turned))
names = [f"{100 * (a - 1):+.0f} to {100 * (b - 1):+.0f}%" if b < 99 else f"over {100 * (a - 1):+.0f}%" for a, b in zip(EDGES, EDGES[1:])]
names[0] = "under -20%"
rng = np.random.default_rng(2)
print("latest gap against the five before | share of gaps | chance of a pause next, times the usual (95% over tags) | share of all pauses")
for k, name in enumerate(names):
    boot = []
    for _ in range(1000):
        i = rng.integers(len(S), size=len(S))
        boot.append(S[k].values[i].sum() / W[k].values[i].sum())
    lo, hi = np.quantile(boot, [.025, .975])
    print(f"   {name:14} {100 * T[k].mean():5.1f}%   {S[k].sum() / W[k].sum():5.2f} ({lo:.2f} to {hi:.2f})   {100 * S[k].sum() / S.values.sum():4.1f}%")
print("by sea, times the usual chance:   20% or more early | within 2% | +5 to +40% late | +40 to +70% | near a lost click (+70 to +130%)")
for x in sorted(set(sea.values())):
    t = [k for k in S.index if sea[k] == x]
    f = lambda *ks: S.loc[t, list(ks)].values.sum() / W.loc[t, list(ks)].values.sum()
    print(f"   {x:14} {f(0):5.2f} | {f(4):5.2f} | {f(6, 7, 8):5.2f} | {f(9):5.2f} | {f(10):5.2f}")
mild = S[[6, 7, 8]].sum(axis=1) / W[[6, 7, 8]].sum(axis=1)
beat = S[4] / W[4]
print(f"+5 to +40% late against within 2%, per tag: median {np.nanmedian(mild / beat.replace(0, np.nan)):.1f} times, above 1 in {int((mild > beat).sum())} of {len(S)}")
