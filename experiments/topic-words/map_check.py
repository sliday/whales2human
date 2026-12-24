"""Second calculation for the second plan, no shared code. Usage: map_check.py S02.csv  (NumPy, SciPy)"""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
from scipy.stats import rankdata

if len(sys.argv) != 2:
    sys.exit("usage: map_check.py S02.csv")
for name, path, want in zip(("S02", "S01"), sys.argv[1:], (
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",)):
    with open(path, "rb") as f:
        got = hashlib.file_digest(f, "sha256").hexdigest()
    if got != want:
        sys.exit(f"{name}: SHA-256 {got}, expected {want}")
    print(f"{name} verified, SHA-256 {got}")

rng = np.random.default_rng(11)
days, clicks = defaultdict(Counter), {}
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", errors="replace", newline="")):
    if len(r["date"]) == 10 and r["clan_name"] not in ("", "NA", "#N/A") and r["coda_type"] not in ("", "NA", "#N/A"):
        days[r["clan_name"], r["loc"] + r["date"][:4], r["date"]][r["coda_type"]] += 1
        clicks[r["coda_type"]] = int(float(r["nclicks"]))
days = {k: v for k, v in days.items() if v.total() >= 20}
per = Counter(k[:2] for k in days)
days = {k: v for k, v in days.items() if per[k[:2]] >= 3}
maps = {}
for clan in sorted({k[0] for k in days}):
    keys = [k for k in days if k[0] == clan]
    total = sum((days[k] for k in keys), Counter())
    types = sorted(t for t in total if total[t] >= 15)
    share = np.array([[days[k][t] / days[k].total() for t in types] for k in keys])
    for place in {k[1] for k in keys}:
        m = [i for i, k in enumerate(keys) if k[1] == place]
        share[m] = np.apply_along_axis(rankdata, 0, share[m]) / len(m)
        share[m] -= share[m].mean(0)
    c = np.nan_to_num(np.corrcoef(share, rowvar=False))
    maps[clan] = types, c


def score(mix):
    now = {}
    for clan, (types, c) in maps.items():
        o = rng.permutation(len(types)) if mix else np.arange(len(types))
        now[clan] = {t: i for t, i in zip(types, o)}
    got = []
    for a, b in combinations(maps, 2):
        shared = [t for t in maps[a][0] if t in now[b]]
        pairs = [(t, u) for t, u in combinations(shared, 2) if clicks[t] != clicks[u]]
        if len(shared) >= 5:
            x = [maps[a][1][now[a][t], now[a][u]] for t, u in pairs]
            y = [maps[b][1][now[b][t], now[b][u]] for t, u in pairs]
            got.append((np.corrcoef(rankdata(x), rankdata(y))[0, 1], len(pairs)))
    return np.average([g[0] for g in got], weights=[g[1] for g in got])


real, fake = score(False), np.array([score(True) for _ in range(2000)])
print(f"types of different numbers of clicks: mean rank link of two maps {real:+.3f} (chance {fake.mean():+.3f}), one-sided p {(1 + np.sum(fake >= real)) / 2001:.4f}")
