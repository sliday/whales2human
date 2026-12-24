"""Second calculation for the second plan, no shared code. Usage: caribbean_check.py S28V.xlsx

Even dates against odd dates of every group, in the order of time. Rank correlation over groups for each
pair of different numbers of clicks, then the mean of these. Groups are renamed. Needs openpyxl and SciPy.
"""
import random
import statistics as st
import sys
from collections import defaultdict

import openpyxl
import scipy.stats

random.seed(4)
rows = openpyxl.load_workbook(sys.argv[1], read_only=True)["FULL"].iter_rows(values_only=True)
head = {name: i for i, name in enumerate(next(rows))}
ec1, others = set("ADFJNRSTUV"), {"K", "P", "4", "5", "12", "15", "16", "18", "X"}
data = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
for r in rows:
    unit, n = str(r[head["FVUnit"]]), r[head["NumClicks"]]
    if (unit in ec1 or unit in others) and n and 4 <= n <= 10:
        g = [float(r[head[f"ICI{i}"]] or 0) for i in range(1, int(n))]
        if min(g) > 0:
            data["EC1" if unit in ec1 else unit][r[head["Year"]], r[head["Month"]], r[head["Day"]]][int(n)].append((st.fmean(g), g[-1] / st.fmean(g[:-1]), g[0] / st.fmean(g[1:])))
half = [defaultdict(dict), defaultdict(dict)]
for g, days in data.items():
    good = sorted(d for d in days if any(len(c) >= 3 for c in days[d].values()))
    if len(good) >= 2 and len({n for d in good for n, c in days[d].items() if len(c) >= 3}) >= 3:
        for i, d in enumerate(good):
            for n, c in days[d].items():
                if len(c) >= 3:
                    half[i % 2][n].setdefault(g, []).append([st.median(x) for x in zip(*c)])
groups = sorted({g for h in half for n in h for g in h[n]})
value = [{n: {g: [st.fmean(x) for x in zip(*v)] for g, v in h[n].items()} for n in h} for h in half]


def score(k, name):
    out = []
    for n in value[0]:
        for m in value[1]:
            if n != m:
                both = [g for g in groups if g in value[0][n] and name[g] in value[1][m]]
                if len(both) >= 4:
                    out.append(scipy.stats.spearmanr([value[0][n][g][k] for g in both], [value[1][m][name[g]][k] for g in both])[0])
    return st.fmean(out)


print("groups", groups)
for k, what in enumerate(("speed (slow is high)", "last gap", "first gap")):
    real = score(k, {g: g for g in groups})
    fake = [score(k, dict(zip(groups, random.sample(groups, len(groups))))) for _ in range(1500)]
    print(f"{what:22} mean rank link {real:+.2f}, renamed {st.fmean(fake):+.2f}, one-sided p {(1 + sum(f >= real for f in fake)) / 1501:.4f}")
