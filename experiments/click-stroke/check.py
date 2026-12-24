"""Second calculation, no shared code. Usage: check.py clall.txt S06_DIR  (NumPy, SciPy to read files)

Turning points of the swing of the pitch, found on a running mean. Mean gap in the four quarters of a stroke,
against the same with the clicks moved by 40 to 200 s.
"""
import glob
import random
import statistics as st
import sys
from collections import defaultdict

import numpy as np
import scipy.io

random.seed(6)
times = defaultdict(list)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        p = line.split()
        if p[2][1:5] in ("sw14", "sw15", "sw16") and p[3] != "NA" and float(p[3]) > 100:
            times[p[2].strip('"')].append(float(p[1]))
tags = []
for tag, t in sorted(times.items()):
    path = glob.glob(f"{sys.argv[2]}/sw??_{tag[5:]}prh*.mat")
    if not path or tag in ("sw16_115b", "sw16_134a"):
        continue
    m = scipy.io.loadmat(path[0], variable_names=["pitch", "fs"])
    fs = float(m["fs"][0][0])
    x = np.degrees(np.nan_to_num(m["pitch"].ravel()))
    n = int(len(x) / fs * 2)
    x = np.add.reduceat(x, (np.arange(n) * fs / 2).astype(int)) / np.diff(np.r_[(np.arange(n) * fs / 2).astype(int), len(x)])
    mean = lambda v, w: np.convolve(v, np.ones(w) / w, "same")
    s = mean(x, 3) - mean(x, 25)  # half seconds: short waves out, slow turns out
    turn = [i for i in range(1, n - 1) if (s[i] - s[i - 1]) * (s[i + 1] - s[i]) < 0 and abs(s[i]) > 1]
    part = np.full(n, -1)
    for a, b, c in zip(turn, turn[1:], turn[2:]):
        if s[a] > 0 > s[b] and s[c] > 0 and 8 <= c - a <= 26:  # high, low, high within 4 to 13 s
            q = np.arange(a, c)
            part[a:c] = np.where(q < b, (q - a) * 2 // (b - a), 2 + (q - b) * 2 // (c - b))
    t.sort()
    g = np.diff(t)
    ok = (g >= .2) & (g <= 2.5)
    item = []
    for i in range(10, len(g) - 10):
        if ok[i - 10:i + 11].all():
            y = g[i] / st.median(g[i - 10:i + 11].tolist())
            if .6 < y < 1.67:
                item.append((t[i] + g[i] / 2, y))
    if len(item) > 200:
        tags.append((tag, part, np.array(item)))


def quarters(part, item, shift=0.):
    q = part[((item[:, 0] + shift) * 2).astype(int) % len(part)]
    u = item[:, 1][q >= 0].mean()
    return np.array([item[:, 1][q == k].mean() / u - 1 if (q == k).any() else 0 for k in range(4)])


real = np.array([quarters(p, i) for _, p, i in tags])
null = np.array([[quarters(p, i, random.choice((-1, 1)) * random.uniform(40, 200)) for _, p, i in tags] for _ in range(1000)])
size = lambda v: np.abs(v.mean(-2) - v.mean(-2).mean(-1, keepdims=True)).max(-1)
print(f"tags {len(tags)}: gap in the quarters after nose highest, %: " + " ".join(f"{100 * v:+.2f}" for v in real.mean(0)) + f" | largest {100 * size(real):.2f}, moved clicks 97.5% {100 * np.quantile(size(null), .975):.2f}, p {(1 + np.sum(size(null) >= size(real))) / 1001:.4f}")
