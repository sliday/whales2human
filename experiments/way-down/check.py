"""Second program, no shared code, depth alone: before or after the bottom of the dive. Usage: check.py S19A.csv S06_DIR S06_NEW_DIR

A dive goes from 10 m through more than 300 m back to 10 m. A call belongs to the way down before the whale first reaches 70% of the greatest
depth, to the way up after it was last there, else to the bottom. Above 10 m it is at the surface. Each dive or stay at the surface has one
voice for each type. Also: when in a dive the calls come, and what share of dives has them.
"""
import os
import sys

import numpy as np
import pandas as pd
import scipy.io

d = pd.read_csv(sys.argv[1], usecols=[0, 1, 2, 3, 4], names=["tag", "t", "len", "k", "own"], header=0, index_col=False)
d = d[(d.own == 1) & ~((d.tag == "sw106a") & (d.t > 30625))]  # the tag of 106a came off there
key = {}
for p in sys.argv[2:4]:
    for f in os.listdir(p):
        if f.endswith(".mat"):
            key[f.split("prh")[0].split("_")[1].lstrip("0")] = os.path.join(p, f)
out, dives = [], 0
begin = []
for tag, q in d.groupby("tag"):
    n = tag[2:].lstrip("0")
    if n not in key:
        continue
    m = scipy.io.loadmat(key[n], variable_names=["p", "fs"])
    fs = float(np.squeeze(m["fs"]))
    z = np.nan_to_num(np.ravel(m["p"]))
    z = z[(np.arange(int(len(z) / fs)) * fs).astype(int)]  # one value a second, also for tags at 12.5 Hz
    low = np.concatenate([[0], (z > 10).astype(int), [0]])
    a, b = np.flatnonzero(np.diff(low) == 1), np.flatnonzero(np.diff(low) == -1)
    kind, unit = np.zeros(len(z), int), np.zeros(len(z), int)
    for i, (x, y) in enumerate(zip(a, b)):
        unit[x:y] = 2 * i + 1
        unit[y:] = 2 * i + 2
        if z[x:y].max() < 300:
            kind[x:y] = 9
            continue
        dives += 1
        deep = np.flatnonzero(z[x:y] > .7 * z[x:y].max()) + x
        kind[x:deep[0]], kind[deep[0]:deep[-1] + 1], kind[deep[-1] + 1:y] = 1, 2, 3
        for s in q.t[(q.t >= x) & (q.t < deep[0]) & (q.k == "5R1")]:
            begin.append((s - x, (s - x) / (deep[0] - x), n, i))
    for s, k in zip(q.t, q.k):
        if int(s) < len(z):
            out.append((n, k, kind[int(s)], unit[int(s)], z[int(s)]))
o = pd.DataFrame(out, columns=["tag", "k", "where", "unit", "z"])
names = {0: "surface", 1: "way down", 2: "bottom", 3: "way up", 9: "shallow dive"}
print(f"{len(o)} calls of {o.tag.nunique()} tags, {dives} dives deeper than 300 m")
for k in ("5R1", "1+1+3", "5R2", "5R3", "6i", "8R", "9i", "10i"):
    v = o[o.k == k]
    c = v["where"].value_counts()
    u = v.drop_duplicates(["tag", "unit", "where"])["where"].value_counts()
    print(f"   {k:6} " + ", ".join(f"{names[w]} {c.get(w, 0)} ({u.get(w, 0)} stretches)" for w in names))
b = pd.DataFrame(begin, columns=["s", "share", "tag", "dive"])
g = b.groupby(["tag", "dive"])
print(f"5R1 on the way down in {len(g)} of {dives} dives, {g.size().median():.0f} calls a dive in the median; first one {g.s.min().median():.0f} s after leaving 10 m, last one {g.s.max().median():.0f} s, at {100 * b.share.median():.0f}% of the way down in the median")
