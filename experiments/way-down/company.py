"""Who else is there when 5R1 is made? Usage: company.py S19A.csv S06_DIR S06_NEW_DIR

A. Where the wearer is when it hears the calls of others. B. The first 5 minutes of dives deeper than 300 m: own calls and calls of others.
"""
import collections
import csv
import glob
import re
import sys

import numpy as np
import scipy.io

own, other = collections.defaultdict(list), collections.defaultdict(list)
with open(sys.argv[1]) as f:
    r = csv.reader(f)
    next(r)
    for x in r:
        if x[0][2:] == "106a" and float(x[1]) > 30625:  # the tag came off there
            continue
        if x[4] not in ("1.0", "0.0"):  # sw133b has no roles
            continue
        (own if x[4] == "1.0" else other)[x[0][2:].lstrip("0")].append((float(x[1]), x[3]))
where, dives = collections.defaultdict(collections.Counter), []
stretch = collections.defaultdict(set)
for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
    t = re.search(r"sw\d\d_(\d+[a-z])", f)[1].lstrip("0")
    if t not in other and t not in own:
        continue
    m = scipy.io.loadmat(f, variable_names=["p", "fs"])
    fs = float(m["fs"].squeeze())
    z = np.nan_to_num(m["p"].ravel())
    z = z[(np.arange(int(len(z) / fs)) * fs).astype(int)]
    for who, calls in (("own", own[t]), ("other", other[t])):
        for s, k in calls:
            i = int(s)
            if 10 <= i < len(z) - 10:
                v = (z[i + 10] - z[i - 10]) / 20
                w = "above 30 m" if z[i] < 30 else "going down" if v > .5 else "going up" if v < -.5 else "level"
                g = k if k in ("5R1", "1+1+3") else "all others"
                where[who, g][w] += 1
                stretch[who, g, w].add((t, i // 300))
    d = np.diff(np.r_[0, (z > 10).astype(int), 0])
    for a, b in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        if z[a:b].max() > 300 and a > 10:
            i = [k for s, k in own[t] if a <= s < a + 300]
            j = [k for s, k in other[t] if a <= s < a + 300]
            dives.append((t, "5R1" in i, len(i) > 0, "5R1" in j, len(j) > 0))
order = ("above 30 m", "going down", "going up", "level")
print("A. calls and, in brackets, stretches of five minutes, by where the wearer is")
for who in ("own", "other"):
    for g in ("5R1", "1+1+3", "all others"):
        print(f"   {who:5} {g:10} " + ", ".join(f"{w} {where[who, g][w]} ({len(stretch[who, g, w])})" for w in order))
D = np.array([x[1:] for x in dives], bool)
print(f"B. {len(D)} dives; others heard in the first 5 minutes in {D[:, 3].sum()}, own calls in {D[:, 1].sum()}, own 5R1 in {D[:, 0].sum()}, 5R1 of others in {D[:, 2].sum()}")
print(f"   own 5R1 when others are heard {D[D[:, 3], 0].sum()} of {D[:, 3].sum()}, when none is heard {D[~D[:, 3], 0].sum()} of {(~D[:, 3]).sum()}")
print(f"   dives with own 5R1: 5R1 of others too in {D[D[:, 0], 2].sum()} of {D[:, 0].sum()}; dives with own calls but no own 5R1: 5R1 of others in {D[D[:, 1] & ~D[:, 0], 2].sum()} of {(D[:, 1] & ~D[:, 0]).sum()}")
