"""Second calculation for the third plan, no shared code. Usage: greece_check.py S782M.csv  (needs SciPy)

Even against odd dates of every unit, rank correlation over units between different numbers of clicks.
"""
import csv
import datetime as dt
import random
import statistics as st
import sys
from collections import defaultdict

import scipy.stats

random.seed(6)
data = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", newline="")):
    n = int(float(r["nclicks"]))
    if r["codacontam"] == "clean" and r["dialectname"] == "fast" and r["loc"] == "HEL" and r["socunit"] not in ("", "NA") and "UNK" not in r["socunit"] and 4 <= n <= 10:
        g = [float(r[f"ICI{i}"] or 0) for i in range(1, n)]
        if min(g) > 0:
            data[r["socunit"]][dt.datetime.strptime(r["date"], "%m/%d/%Y")][n].append((st.fmean(g), g[-1] / st.fmean(g[:-1]), g[0] / st.fmean(g[1:])))
half = [defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))]
for unit, days in data.items():
    good = sorted(d for d in days if any(len(c) >= 3 for c in days[d].values()))
    if len(good) >= 2 and len({n for d in good for n, c in days[d].items() if len(c) >= 3}) >= 3:
        for i, d in enumerate(good):
            for n, c in days[d].items():
                if len(c) >= 3:
                    half[i % 2][n][unit].append([st.median(x) for x in zip(*c)])
value = [{n: {u: [st.fmean(x) for x in zip(*v)] for u, v in us.items()} for n, us in h.items()} for h in half]
units = sorted({u for h in value for us in h.values() for u in us})


def score(k, name):
    out = []
    for n in value[0]:
        for m in value[1]:
            both = [u for u in units if n != m and u in value[0][n] and name[u] in value[1][m]]
            if len(both) >= 4:
                out.append(scipy.stats.spearmanr([value[0][n][u][k] for u in both], [value[1][m][name[u]][k] for u in both])[0])
    return st.fmean(out)


print("units", units)
for k, what in enumerate(("speed", "last gap", "first gap")):
    real, fake = score(k, {u: u for u in units}), [score(k, dict(zip(units, random.sample(units, len(units))))) for _ in range(1500)]
    print(f"{what:10} mean rank link {real:+.2f}, renamed {st.fmean(fake):+.2f}, one-sided p {(1 + sum(f >= real for f in fake)) / 1501:.4f}")
