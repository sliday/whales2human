"""Separate recount, shares no code with sonar_wait.py. recount.py DATA

Counts the dives again from the files and fits the delay with plain dummy variables and numpy's least squares."""
import collections
import csv
import pathlib
import random
import sys

import numpy as np
from scipy.io import loadmat

root = pathlib.Path(sys.argv[1])
calls, sonar = collections.defaultdict(list), collections.defaultdict(list)
for row in csv.DictReader(open(root / "retag.csv", encoding="utf-8-sig", newline="")):
    calls[row["Tag"][2:]].append((float(row["TsTo"]), row["Focal"][:1]))
for text in open(root / "clall.txt"):
    if '"sw14_' in text or '"sw15_' in text or '"sw16_' in text:
        part = text.split()
        sonar[part[2][6:10]].append(float(part[1]))
table = []
for path in sorted((root / "S06").glob("*.mat")):
    tag = path.name[5:9]
    if tag in ("061c", "078c", "115b", "134a"):
        continue
    mat = loadmat(path)
    rate, p = float(mat["fs"].squeeze()), mat["p"].squeeze()
    z = [float(p[int(round(i * rate))]) for i in range(int((len(p) - 1) / rate))]
    times = sorted(t - 11.23 if tag == "091a" and t > 6432 else t for t in sonar[tag])
    i = 1
    while i < len(z):
        if z[i] >= 10 > z[i - 1]:
            j = i
            while j < len(z) and z[j] >= 10:
                j += 1
            if j < len(z) and max(z[i:j]) >= 200:
                start = next((a for a, b in zip(times, times[4:]) if i <= a < j and b - a <= 10), None)
                wait = 600 if start is None else min(start - i, 600)
                if wait > 60:
                    who = {f for t, f in calls[tag] if i <= t < i + 60}
                    table.append((tag, wait, "0" in who, "1" in who, z[i + 60]))
            i = j
        else:
            i += 1
print(len(table), "dives;", sum(r[2] for r in table), "after another whale's coda,", sum(r[3] for r in table), "after the wearer's own")


def fit(rows, cue, group):
    names = sorted(set(group))
    X = np.array([[c, r[4], *(g == n for n in names)] for c, r, g in zip(cue, rows, group)], float)
    return np.linalg.lstsq(X, np.array([r[1] for r in rows]), rcond=None)[0][0]


random.seed(8)
for name, key in (("same tag", lambda r: r[0]), ("same tag, same calling of the wearer", lambda r: (r[0], r[3]))):
    mixed = [k for k in {key(r) for r in table} if len({r[2] for r in table if key(r) == k}) == 2]
    rows = [r for r in table if key(r) in mixed]
    group, cue = [str(key(r)) for r in rows], [r[2] for r in rows]
    real, more = fit(rows, cue, group), 0
    where = collections.defaultdict(list)
    for n, g in enumerate(group):
        where[g].append(n)
    for _ in range(1999):
        new = cue[:]
        for n in where.values():
            for a, b in zip(n, random.sample(n, len(n))):
                new[a] = cue[b]
        more += fit(rows, new, group) >= real - 1e-9
    print(f"{name}: {len(rows)} dives, {sum(cue)} after a call, delay {real:+.1f} s, p later {(1 + more) / 2000:.3f}")
