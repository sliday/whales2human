"""Second calculation for record A, no shared code. Usage: new_check.py SW17_DIR  (NumPy, SciPy to read files)

Turning points of the pitch on a running mean, gaps in the two halves of the fall and of the rise of the nose.
"""
import random
import statistics as st
import sys

import numpy as np
import scipy.io

random.seed(8)
w = scipy.io.loadmat(sys.argv[1] + "/sw17_196a_data.mat", squeeze_me=True)["whale"]
v = scipy.io.loadmat(sys.argv[1] + "/sw17_196a_dive.mat", squeeze_me=True)["diving"]
dives = []
for a, b in zip(w, v):
    t = np.atleast_1d(a["CLclean"]).astype(float) - float(b["dive_start"])
    if len(t) < 60:
        continue
    fs = float(b["depth_fs"])
    n = int(len(b["pitch_data"]) / fs * 2)
    half = (np.arange(n) * fs / 2).astype(int)
    x = np.array([np.nanmean(b["pitch_data"][h:h + int(fs / 2)]) for h in half])
    z = np.asarray(b["depth_data"])[half]
    run = lambda q, k: np.convolve(q, np.ones(k) / k, "same")
    s = run(np.nan_to_num(x), 3) - run(np.nan_to_num(x), 25)
    turn = [i for i in range(1, n - 1) if (s[i] - s[i - 1]) * (s[i + 1] - s[i]) < 0 and abs(s[i]) > 1]
    part = np.full(n, -1)
    for p, q, r in zip(turn, turn[1:], turn[2:]):
        if s[p] > 0 > s[q] and s[r] > 0 and 8 <= r - p <= 26:
            for i in range(p, r):
                part[i] = (i - p) * 2 // (q - p) if i < q else 2 + (i - q) * 2 // (r - q)
    g = np.diff(t)
    items = []
    for i in range(10, len(g) - 10):
        near = g[i - 10:i + 11]
        y = g[i] / st.median(near.tolist())
        if near.min() >= .2 and near.max() <= 2.5 and .6 < y < 1.67 and z[min(n - 1, int(t[i] * 2))] > 100:
            items.append((t[i] + g[i] / 2, y))
    if items:
        dives.append((part, np.array(items)))


def quarters(move):
    got = [[] for _ in range(4)]
    for part, it in dives:
        d = random.choice((-1, 1)) * random.uniform(40, 200) if move else 0
        q = part[((it[:, 0] + d) * 2).astype(int) % len(part)]
        for k in range(4):
            got[k].append(it[q == k, 1])
    got = [np.concatenate(x) for x in got]
    m = np.concatenate(got).mean()
    return np.array([100 * (x.mean() / m - 1) for x in got]), sum(map(len, got))


real, n = quarters(False)
null = np.array([quarters(True)[0] for _ in range(1000)])
fall = lambda q: (q[..., 0] + q[..., 1] - q[..., 2] - q[..., 3]) / 2
print(f"Norway: {n} gaps, quarters after nose highest, %: " + " ".join(f"{x:+.2f}" for x in real) + f" | nose falling against rising {fall(real):+.2f}, moved clicks 97.5% {np.quantile(fall(null), .975):.2f}, p {(1 + np.sum(fall(null) >= fall(real))) / 1001:.4f}")
