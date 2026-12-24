"""context.py FILE.hdf5 DominicaCodas.csv  Second count, the notebook's own table, and real and random clicks. Added after the result: exploratory."""
import csv, sys
import numpy as np
from pathlib import Path
exec((Path(__file__).parent / "check.py").read_text().split("ti = np.where")[0])   # the same safe reader
rng = np.random.default_rng(1); j0 = int(np.where(T > -1)[0][0]); at = lambda bit, i, k: [np.diff(np.asarray(p, float)) / 32000 for p in V[bits.index(bit)][i] if len(p) == k]
rel = lambda L: np.array([g.std(ddof=1) / g.mean() for g in L])
for k in (4, 5):
    for i in (j0, 39): L = at(1, i, k); print(f"unit 1, {k} clicks, t {T[i]:.2f}: {len(L)} sounds, mean gap {1000 * np.mean([g.mean() for g in L]):.0f} ms, deviation {1000 * np.mean([g.std(ddof=1) for g in L]):.0f} ms, relative {rel(L).mean():.3f}")
S = np.array([[[np.std(np.concatenate(at(b, i, k) or [[np.nan]])) for i in range(j0, 40)] for k in range(2, 9)] for b in range(5)])
print("the notebook's effect on pooled deviation, 2 to 8 clicks (its cell ICESDf.round(3)):"); print(np.round(np.nanmean(np.diff(S, axis=2), axis=2) / (T[1] - T[0]), 3))
R = {}
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    g = [float(r[f"ICI{i}"]) for i in range(1, 10) if r.get(f"ICI{i}") and float(r[f"ICI{i}"]) > 0]; n = int(float(r["nClicks"]))
    if n > 2 and len(g) == n - 1: R.setdefault(n, []).append(np.array(g))
print("relative irregularity, median: clicks | recorded codas (n) | generated, unit 1 between -1 and 1 (n) | clicks placed at random in 2.048 s, 40 ms apart or more")
for k in range(3, 9):
    G = [g for i in range(40) if -1 <= T[i] <= 1 for g in at(1, i, k)]; U = []
    while len(U) < 2000:
        x = np.diff(np.sort(rng.uniform(0, 2.048, k)))
        if x.min() > .04: U.append(x)
    print(f"{k} | {np.median(rel(R[k])):.2f} ({len(R[k])}) | {np.median(rel(G)):.2f} ({len(G)}) | {np.median(rel(U)):.2f}")
