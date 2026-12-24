"""Second calculation for the fourth plan, no shared code. Usage: rivals_check.py S02.csv  (needs SciPy)

Medians of a day, rank correlation over clans between different numbers of clicks, all orders of the names.
"""
import csv
import itertools
import statistics as st
import sys
from collections import defaultdict

import numpy as np
from scipy.stats import rankdata

calls = []
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", errors="replace", newline="")):
    n = int(float(r["nclicks"]))
    if len(r["date"]) == 10 and r["clan_name"] not in ("", "NA", "#N/A") and 4 <= n <= 10:
        g = [float(r[f"ICI{i}"] or 0) for i in range(1, n)]
        if min(g) > 0:
            calls.append((r["clan_name"], r["loc"] + r["date"], int(r["date"][:4]), n, r["coda_type"], (np.log(st.fmean(g)), np.log(g[-1] / st.fmean(g[:-1])), np.log(g[0] / st.fmean(g[1:])))))
by = defaultdict(lambda: defaultdict(list))
for clan, _, _, _, kind, v in calls:
    if kind not in ("", "NA", "#N/A"):
        by[kind][clan].append(v)
middle = {}
for kind, c in by.items():
    good = [np.median(v, 0) for v in c.values() if len(v) >= 5]
    if len(good) >= 3:
        middle[kind] = np.mean(good, 0)
inside = [(c, d, y, n, k, np.array(v) - middle[k]) for c, d, y, n, k, v in calls if k in middle]


def table(rows, side):
    days = defaultdict(list)
    for c, d, y, n, _, v in rows:
        days[c, d, y, n].append(v)
    days = {k: np.median(v, 0) for k, v in days.items() if len(v) >= 3}
    order = {c: {d: i for i, d in enumerate(sorted({(y, d) for cc, d, y, _ in days if cc == c}))} for c in {k[0] for k in days}}
    out = [defaultdict(list), defaultdict(list)]
    for (c, d, y, n), v in days.items():
        h = side(y, order[c][y, d])
        if h is not None:
            out[h][c, n].append(v)
    return [{k: np.mean(v, 0) for k, v in h.items()} for h in out]


def score(title, rows, side):
    half = table(rows, side)
    clans = sorted({c for c, _ in half[0]} & {c for c, _ in half[1]})
    arr = np.full((2, len(clans), 11, 3), np.nan)
    for h in (0, 1):
        for (c, n), v in half[h].items():
            if c in clans:
                arr[h, clans.index(c), n] = v
    print(title, clans)
    for k, what in enumerate(("speed", "last gap", "first gap")):
        def link(o):
            r = []
            for n, m in itertools.permutations(range(4, 11), 2):
                x, y = arr[0, :, n, k], arr[1, list(o), m, k]
                ok = np.isfinite(x) & np.isfinite(y)
                if ok.sum() >= 4:
                    r.append(np.corrcoef(rankdata(x[ok]), rankdata(y[ok]))[0, 1])
            return np.mean(r)
        real = link(range(len(clans)))
        fake = [link(o) for o in itertools.permutations(range(len(clans)))][:: 5 if len(clans) > 6 else 1]
        print(f"   {what:10} mean rank link {real:+.2f}, one-sided p {(1 + sum(f >= real - 1e-9 for f in fake[1:])) / len(fake):.4f}", flush=True)


score("1. inside shared types", inside, lambda y, i: i % 2)
score("2. eras, all calls", calls, lambda y, i: 0 if y <= 1995 else 1 if y >= 1999 else None)
