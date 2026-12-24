"""Second calculation for the third plan, no shared code. Usage: move_check.py clall.txt S06_DIR  (NumPy, SciPy)

Only the direction of gravity in the body, no compass. Is the body turning faster in the 2 s before the last click
than 6 to 12 s before? Share of yes, against the same question at random clicks inside series of the same depth.
"""
import glob
import random
import statistics as st
import sys
from collections import defaultdict

import numpy as np
import scipy.io

random.seed(8)
times = defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        p = line.split()
        if p[2][1:5] in ("sw14", "sw15", "sw16"):
            times[p[2].strip('"')].append((float(p[1]), float(p[3]) if p[3] != "NA" else 0.))
out = []
for tag, rows in sorted(times.items()):
    path = glob.glob(f"{sys.argv[2]}/sw??_{tag[5:]}prh*.mat")
    if not path or tag in ("sw16_115b", "sw16_134a"):
        continue
    m = scipy.io.loadmat(path[0], variable_names=["Aw", "fs"])
    fs, a = float(m["fs"][0][0]), np.nan_to_num(m["Aw"])
    n = int(len(a) / fs * 2)
    cut = (np.arange(n + 1) * fs / 2).astype(int)  # half seconds
    v = np.add.reduceat(a, cut[:-1], 0)[:n]
    v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-9
    turn = np.r_[0, np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1)))]
    rows.sort()
    stops, calm, run = [], defaultdict(list), 0
    for (t0, z0), (t1, z1), k in zip(rows, rows[1:], range(len(rows))):
        g = t1 - t0
        if .2 <= g <= 2.5:
            run += 1
            if run >= 41 and k + 22 < len(rows) and rows[k + 21][0] - t1 < 20 * 1.2:
                calm[int(z1 // 100)].append(t1)
        else:
            if g >= 3 and run >= 41:
                stops.append((t0, z0))
            run = 0

    def faster(t):
        b = int(t * 2)
        return turn[b - 4:b].mean() > turn[b - 24:b - 12].mean()
    use = [(t, z) for t, z in stops if len(calm[int(z // 100)]) >= 20 and int(t * 2) < n]
    if len(use) < 30:
        continue
    a1 = st.fmean(faster(t) for t, _ in use)
    b1 = st.fmean(faster(random.choice(calm[int(z // 100)])) for _, z in use for _ in range(10))
    out.append(a1 - b1)
draws = sorted(st.fmean(random.choices(out, k=len(out))) for _ in range(4000))
print(f"tags {len(out)}: turning faster before the last click more often than at other clicks by {100 * st.fmean(out):+.1f} points ({100 * draws[100]:+.1f} to {100 * draws[3899]:+.1f}), above zero in {sum(x > 0 for x in out)}")
