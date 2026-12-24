"""Second calculation, no shared code. Usage: check.py S19A.csv S06_DIR

One regression for each tag: ln of the IPI of every single click on depth, on having been deeper than
300 m less than 15 minutes before, and on vertical speed. Codas are drawn again in blocks of one exchange.
"""
import csv
import glob
import math
import os
import random
import statistics as st
import sys
from collections import defaultdict

import numpy as np
import scipy.io

random.seed(7)
tags = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1], newline="")):
    if r["Focal"][:1] == "1" and r["Tag"] != "sw133b":
        v = [float(r[f"IPI{i}"]) for i in range(1, 41) if r[f"IPI{i}"] not in ("", "nan") and float(r[f"IPI{i}"]) > 0]
        if v:
            tags[r["Tag"]].append((float(r["TsTo"]), v))
effect = {"depth, per 100 m": defaultdict(list), "after a deep dive": defaultdict(list), "going up at 1 m/s": defaultdict(list)}
error = defaultdict(list)
for tag, codas in tags.items():
    m = scipy.io.loadmat(glob.glob(os.path.join(sys.argv[2], f"sw??_{tag[2:]}prh*.mat"))[0], variable_names=["p", "fs"])
    p, fs = m["p"][:, 0], float(m["fs"][0][0])
    middle = st.median(x for _, v in codas for x in v)
    rows, block, before = [], 0, None
    for t, v in sorted(codas):
        i = int(t * fs)
        if i + 5 * fs >= len(p):
            continue
        past = p[max(0, i - int(1800 * fs)):i:max(1, int(fs))]
        deep = np.flatnonzero(past > 300)
        minutes = (len(past) - deep[-1]) / 60 if len(deep) else math.inf
        if before is not None and t - before > 60:
            block += 1
        before = t
        if minutes < 15 or (minutes == math.inf and t >= 1800):
            speed = (p[max(i - int(5 * fs), 0)] - p[i + int(5 * fs)]) / 10
            y = [math.log(x / middle) for x in v if abs(x / middle - 1) < .05]
            if y:
                rows.append((block, p[i] / 100, float(minutes < 15), speed, st.fmean(y), len(y)))
    a = np.array(rows)
    if len(a) < 15 or min(a[:, 2].sum(), (1 - a[:, 2]).sum()) < 5:
        continue

    def fit(q):
        x = np.c_[np.ones(len(q)), q[:, 1:4]]
        w = np.sqrt(q[:, 5])[:, None]
        return np.linalg.lstsq(x * w, q[:, 4] * w[:, 0], rcond=None)[0][1:]

    now = fit(a)
    blocks = [a[a[:, 0] == b] for b in sorted(set(a[:, 0]))]
    again = np.array([fit(np.concatenate(random.choices(blocks, k=len(blocks)))) for _ in range(400)])
    print(f"{tag}: codas {len(a)}, exchanges {len(blocks)}, depth {100 * now[0]:+.2f}% per 100 m, after a deep dive {100 * now[1]:+.2f}% (spread {100 * again[:, 1].std():.2f}), up {100 * now[2]:+.2f}%")
    for name, x in zip(effect, now):
        effect[name][tag[:-1]].append(x)
for name, days in effect.items():
    v = [st.fmean(x) for x in days.values()]
    half = {3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365}.get(len(v), 2.3) * st.stdev(v) / math.sqrt(len(v))
    print(f"{name:20} dates {len(v)}: {100 * st.fmean(v):+.2f}% ({100 * (st.fmean(v) - half):+.2f} to {100 * (st.fmean(v) + half):+.2f}), below zero on {sum(x < 0 for x in v)}")

# promised in the plan and first forgotten: ranks inside the tag, and time since the dive
import scipy.stats
print("ranks inside the tag")
for tag, codas in tags.items():
    m = scipy.io.loadmat(glob.glob(os.path.join(sys.argv[2], f"sw??_{tag[2:]}prh*.mat"))[0], variable_names=["p", "fs"])
    p, fs = m["p"][:, 0], float(m["fs"][0][0])
    rows = []
    for t, v in sorted(codas):
        i = int(t * fs)
        if i < len(p):
            past = np.flatnonzero(p[max(0, i - int(1800 * fs)):i:max(1, int(fs))] > 300)
            n = len(p[max(0, i - int(1800 * fs)):i:max(1, int(fs))])
            rows.append((st.median(v), p[i], (n - past[-1]) / 60 if len(past) else math.inf))
    a = np.array(rows)
    after, rested = a[:, 2] < 15, np.isinf(a[:, 2])
    line = f"  {tag}: "
    if rested.sum() >= 10:
        line += f"IPI and depth, rested {scipy.stats.spearmanr(a[rested, 0], a[rested, 1])[0]:+.2f} (n {rested.sum()}); "
    if after.sum() >= 10:
        line += f"IPI and minutes since the dive {scipy.stats.spearmanr(a[after, 0], a[after, 2])[0]:+.2f} (n {after.sum()})"
    if len(line) > 12:
        print(line)
