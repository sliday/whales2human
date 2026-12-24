"""Second calculation with another measure, no shared code. Usage: check.py S02.csv S01.csv  (pandas, SciPy)

A list of types for all clans together, then the entropy of the mean day with a correction for small samples.
"""
import itertools
import math
import random
import sys
import warnings

import numpy as np
import pandas as pd
from scipy.cluster.vq import kmeans2
from scipy.stats import spearmanr

warnings.simplefilter("ignore")
random.seed(3)
np.random.seed(3)
p = pd.read_csv(sys.argv[1], low_memory=False)
p = p[p.clan_name.notna() & (p.date.astype(str).str.len() == 10)].rename(columns={"clan_name": "Clan", "date": "Date"})
q = pd.read_csv(sys.argv[2], low_memory=False)
q["Date"] = q.Date.astype(str).str.replace("/", "-")  # four days are written both ways
d = pd.concat([p, q], ignore_index=True)
cols = [f"ICI{k}" for k in range(1, 31)]
G = d.reindex(columns=cols).fillna(0).to_numpy(float)
n = (G > 0).sum(1)
d, G, n = d[n >= 2].reset_index(drop=True), G[n >= 2], n[n >= 2]
size = d.groupby(["Clan", "Date"]).Clan.transform("size")
keep = (size >= 20).to_numpy()
d, G, n = d[keep].reset_index(drop=True), G[keep], n[keep]
for per in (3, 6, 12):
    kind = np.empty(len(d), object)
    for k in np.unique(n):
        i = np.flatnonzero(n == k)
        x = np.log(np.array([r[r > 0] for r in G[i]]))
        c = min(per, max(1, len(i) // 40))
        lab = kmeans2(x, c, minit="++", seed=3)[1] if c > 1 else np.zeros(len(i), int)
        for a, b in zip(i, lab):
            kind[a] = (k, b)
    d["kind"] = kind
    names, H, D = [], [], []
    for clan, q in d.groupby("Clan"):
        days = [(v.kind.value_counts(normalize=True).to_dict(), G[v.index].sum(1).mean()) for _, v in q.groupby("Date")]
        est = []
        for _ in range(200):  # six days for each clan, so that many days do not mean more variety
            s = random.sample(days, 6)
            mix = {}
            for f, _ in s:
                for t, x in f.items():
                    mix[t] = mix.get(t, 0) + x / 6
            est.append(-sum(x * math.log2(x) for x in mix.values()))
        names.append(clan), H.append(np.mean(est)), D.append(np.mean([x for _, x in days]))
    H, D = np.array(H), np.array(D)
    real = np.log(H / D).std()
    null = [np.log(H[list(o)] / D).std() for o in random.sample(list(itertools.permutations(range(len(H)))), 20000)]
    print(f"up to {per} types a click count: " + ", ".join(f"{a} {h:.2f}" for a, h in zip(names, H)) + f" | spread of rate {100 * real:.0f}%, of duration {100 * np.log(D).std():.0f}%, p {np.mean(np.array(null) <= real + 1e-12):.4f}, rank correlation {spearmanr(H, D)[0]:+.2f}, slope {np.polyfit(np.log(D), np.log(H), 1)[0]:.2f}")
