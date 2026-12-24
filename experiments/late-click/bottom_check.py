"""Second calculation for the fourth plan, no shared code. Usage: bottom_check.py clall.txt S06_DIR  (NumPy, SciPy)

Medians inside a tag. Turning is the change of the direction of gravity in the body, no compass.
"""
import glob
import random
import statistics as st
import sys
from collections import defaultdict

import numpy as np
import scipy.io

random.seed(9)
times = defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        p = line.split()
        if p[3] != "NA":
            times[p[2].strip('"')].append((float(p[1]), float(p[3])))
length, turning = [], []
for tag, rows in times.items():
    rows.sort()
    dives, cur = [], [rows[0]]
    for a, b in zip(rows, rows[1:]):
        if b[0] - a[0] > 300 or b[1] < 50:
            dives.append(cur)
            cur = []
        cur.append(b)
    dives.append(cur)
    found = {True: [], False: []}
    for dive in dives:
        top = max(z for _, z in dive) if dive else 0
        if top < 300:
            continue
        run = []
        for i in range(1, len(dive)):
            g = dive[i][0] - dive[i - 1][0]
            if .2 <= g <= 2.5:
                run.append(g)
                continue
            if g >= 3 and len(run) >= 21 and dive[i - 1][1] >= .8 * top:
                t, z = dive[i - 1]
                j = i - 1
                while j > 0 and t - dive[j][0] < 20:
                    j -= 1
                if abs(z - dive[j][1]) / (t - dive[j][0]) < .5:
                    r = run[-1] / st.median(run[-6:-1])
                    if 1.05 < r < 1.4 or .98 < r < 1.02:
                        found[r > 1.05].append((t, len(run)))
            run = []
    if min(map(len, found.values())) < 5:
        continue
    length.append(st.median(n for _, n in found[True]) / st.median(n for _, n in found[False]))
    path = glob.glob(f"{sys.argv[2]}/sw??_{tag[5:]}prh*.mat") if tag[2:4] in ("14", "15", "16") else []
    if path and tag not in ("sw16_115b", "sw16_134a"):
        m = scipy.io.loadmat(path[0], variable_names=["Aw", "fs"])
        fs, a = float(m["fs"][0][0]), np.nan_to_num(m["Aw"])
        n = int(len(a) / fs * 2)
        cut = (np.arange(n + 1) * fs / 2).astype(int)
        v = np.add.reduceat(a, cut[:-1], 0)[:n]
        v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9
        turn = np.r_[0, np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1)))]
        rise = {k: st.median(turn[int(t * 2) - 4:int(t * 2)].mean() / (turn[int(t * 2) - 24:int(t * 2) - 12].mean() + 1e-6) for t, _ in x) for k, x in found.items()}
        turning.append(rise[True] / rise[False])
for name, v in (("length of the series", length), ("turning, gravity only", turning)):
    logs = [np.log(x) for x in v]
    draws = sorted(st.fmean(random.choices(logs, k=len(logs))) for _ in range(4000))
    print(f"{name}: announced over abrupt {100 * (np.exp(st.fmean(logs)) - 1):+.1f}% ({100 * (np.exp(draws[50]) - 1):+.1f} to {100 * (np.exp(draws[3949]) - 1):+.1f}), above zero in {sum(x > 0 for x in logs)} of {len(logs)} tags")
