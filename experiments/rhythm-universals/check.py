"""Second calculation, no shared code. Usage: check.py S02.csv S28V.xlsx S782M.csv  (openpyxl, NumPy)

Which gap of an uneven call is the longest and which the shortest? Tables of the seas side by side.
"""
import csv
import itertools
import sys
from collections import defaultdict

import numpy as np
import openpyxl

rng = np.random.default_rng(3)
raw = []
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", errors="replace", newline="")):
    if len(r["date"]) == 10 and r["clan_name"] not in ("", "NA", "#N/A"):
        raw.append(("Pacific", r["clan_name"], r["loc"] + r["date"], r["nclicks"], r))
for r in csv.DictReader(open(sys.argv[3], encoding="utf-8-sig", errors="replace", newline="")):
    if r["codacontam"] == "clean" and r["dialectname"] not in ("", "NA", "#N/A"):
        raw.append(("Mediterranean", r["dialectname"], r["loc"] + r["date"], r["nclicks"], r))
rows = openpyxl.load_workbook(sys.argv[2], read_only=True)["FULL"].iter_rows(values_only=True)
head = next(rows)
for r in rows:
    r = dict(zip(head, r))
    unit = str(r["FVUnit"] or "")
    if unit and not any(x in unit for x in ("UNK", "-", "/")):
        clan = "EC1" if unit in set("ADFJNRSTUV") else "EC2" if unit in ("K", "P") else unit
        raw.append(("Caribbean", clan, f"{r['Year']}-{r['Month']}-{r['Day']}", r["NumClicks"], r))
calls = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
for sea, group, day, n, r in raw:
    n = int(float(n or 0))
    if 5 <= n <= 8:
        g = np.array([float(r[f"ICI{i}"] or 0) for i in range(1, n)])
        if g.min() > 0:
            calls[n, sea][group][day].append(g)


def table(n, sea, drop):
    t = np.zeros((n - 1, n - 1))
    for days in calls[n, sea].values():
        if sum(map(len, days.values())) < 20:
            continue
        own = np.zeros_like(t)
        for v in days.values():
            one = np.zeros_like(t)
            for g in v:
                rest = np.delete(g, g.argmax())
                lost = rest.max() / rest.min() < 1.3 and 1.5 < g.max() / rest.mean() < 2.5
                if g.max() / g.min() > 1.25 and not (drop and lost):
                    one[g.argmax(), g.argmin()] += 1
            if one.sum():
                own += one / one.sum()
        if own.sum():
            t += own / own.sum()
    return t / t.sum()


def close(tables, mix):
    out = []
    for n in range(5, 9):
        now = []
        for sea in ("Pacific", "Caribbean", "Mediterranean"):
            t = tables[n, sea]
            if mix:
                o = rng.permutation(n - 1)
                t = t[np.ix_(o, o)]
            now.append(t)
        out += [np.sqrt(a * b).sum() for a, b in itertools.combinations(now, 2)]
    return np.mean(out)


for label, drop in (("all uneven calls", False), ("without calls like an even one with a lost click", True)):
    tables = {k: table(*k, drop) for k in calls}
    real, null = close(tables, False), np.array([close(tables, True) for _ in range(20000)])
    print(f"{label}: tables overlap by {real:.3f}, places renamed {null.mean():.3f} (best {null.max():.3f}), one-sided p {(1 + np.sum(null >= real)) / 20001:.5f}")
    for n in range(5, 9):
        print(f"   {n} clicks, longest and shortest gap most often:", "; ".join(f"{sea} " + ", ".join(f"{i // (n - 1) + 1}>{i % (n - 1) + 1} {100 * tables[n, sea].ravel()[i]:.0f}%" for i in np.argsort(-tables[n, sea].ravel())[:3]) for sea in ("Pacific", "Caribbean", "Mediterranean")))
