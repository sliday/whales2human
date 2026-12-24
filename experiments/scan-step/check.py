"""Second program, no shared code: from click to click, ranks, one dive one value. Usage: check.py clall.txt S06_DIR S06_NEW_DIR

The nose is read at every click from the heading and pitch of the file, smoothed over 12 s. For runs of 25 clicks the angle covered
is set beside the time they took. The slope of ranks is not a step, so only its sign and p count here: with no tie the angle grows with
time, r = the rank correlation of turning a second with the mean gap, runs of one dive only, neighbours in depth compared.
"""
import csv
import os
import sys

import numpy as np
import scipy.io
from scipy.stats import rankdata

rng = np.random.default_rng(8)
BAD = {"sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"}
clicks = {}
with open(sys.argv[1]) as f:
    next(f)
    for r in csv.reader(f, delimiter=" "):
        clicks.setdefault(r[2], []).append(float(r[1]))
res = {}
for folder in sys.argv[2:4]:
    for name in sorted(os.listdir(folder)):
        tag = name.split("prh")[0]
        if not name.endswith(".mat") or tag in BAD or tag not in clicks:
            continue
        m = scipy.io.loadmat(os.path.join(folder, name), variable_names=["head", "pitch", "p", "fs"])
        fs = float(np.squeeze(m["fs"]))
        h, q, z = (np.nan_to_num(np.ravel(m[k]).astype(float)) for k in ("head", "pitch", "p"))
        v = np.stack([np.cos(h) * np.cos(q), np.sin(h) * np.cos(q), np.sin(q)], 1)
        n = int(12 * fs)
        c = np.cumsum(np.concatenate([np.zeros((n, 3)), v]), 0)
        v = np.roll((c[n:] - c[:-n]) / n, -(n // 2), 0)
        v /= np.maximum(np.sqrt((v ** 2).sum(1, keepdims=True)), 1e-9)
        t = np.sort(np.array(clicks[tag]))
        t = t[(t * fs).astype(int) < len(z) - 1]
        at = (t * fs).astype(int)
        gap = np.diff(t)
        # dives by silence and depth
        deep = z[at] > 200
        cut = np.flatnonzero((gap > 120) | (deep[1:] != deep[:-1]))
        for a, b in zip(np.concatenate([[0], cut + 1]), np.concatenate([cut + 1, [len(t)]])):
            if b - a < 300 or not deep[a]:
                continue
            top = z[at[a:b]].max()
            G, W, Z = [], [], []
            for i in range(a, b - 26, 25):
                g = gap[i:i + 25]
                if g.min() < .25 or g.max() > 4 or z[at[i]] < .7 * top or gap[max(a, i - 30):i + 55].min() < .25:
                    continue
                e = v[at[i:i + 26]]
                step = np.degrees(np.arccos(np.clip((e[1:] * e[:-1]).sum(1), -1, 1)))
                G.append(g.mean()), W.append(step.sum() / g.sum()), Z.append(z[at[i]])
            if len(G) >= 12:
                M = np.column_stack([np.ones(len(G)), rankdata(Z), np.arange(len(G)), np.arange(len(G)) ** 2])
                o = lambda y: rankdata(y) - M @ np.linalg.lstsq(M, rankdata(y), rcond=None)[0]
                x, y = o(G), o(W)
                res.setdefault(tag, []).append((x @ y / np.sqrt((x @ x) * (y @ y)), len(G)))
r = np.array([np.average([a for a, _ in v], weights=[b for _, b in v]) for v in res.values()])
flip = np.array([(r * rng.choice([-1, 1], len(r))).mean() for _ in range(40000)])
print(f"{len(r)} tags, {sum(map(len, res.values()))} dives, {sum(b for v in res.values() for _, b in v)} runs of 25 clicks: rank correlation of turning a second with the gap {r.mean():+.3f}, below zero on {(r < 0).sum()}, one-sided p {np.mean(flip <= r.mean()):.4f}")
print("   " + ", ".join(f"{t[2:]} {v:+.2f}" for t, v in zip(res, r)))
