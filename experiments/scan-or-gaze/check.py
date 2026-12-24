"""Second program, no shared code: like with like. Usage: check.py clall_dominica.txt S06_DIR S06_NEW_DIR      (NumPy, SciPy)

Stretches of 15 s below 70% of the greatest depth of a dive. Speed is the change of depth over the sine of the pitch of the file, turning is the
sideways part of the turning of the nose from the pitch and heading of the file, smoothed over 7 s. Two stretches of one dive are a pair if
pitch differs by less than 10 degrees, depth by less than 80 m, the gap of the clicks by less than 7%, and the speed by 15% or more.
"""
import csv
import os
import sys

import numpy as np
import scipy.io

clicks = {}
with open(sys.argv[1]) as f:
    next(f)
    for x in csv.reader(f, delimiter=" "):
        if x[2].startswith(("sw14", "sw15", "sw16")):
            clicks.setdefault(x[2], []).append(float(x[1]))
names = {f.split("prh")[0]: os.path.join(d, f) for d in sys.argv[2:4] for f in os.listdir(d) if f.endswith(".mat")}
out = {}
for tag, path in sorted(names.items()):
    if tag not in clicks or tag in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):
        continue
    t = np.sort(clicks[tag])
    m = scipy.io.loadmat(path, variable_names=["p", "pitch", "head", "fs"])
    fs = float(np.squeeze(m["fs"]))
    k = (np.arange(int(m["p"].size / fs)) * fs).astype(int)
    z, q, h = (np.nan_to_num(np.ravel(m[v])) for v in ("p", "pitch", "head"))
    n = np.stack([np.cos(q) * np.cos(h), np.cos(q) * np.sin(h), np.sin(q)], 1)
    w = int(7 * fs)
    c = np.cumsum(np.vstack([np.zeros(3), n]), 0)
    lo = np.clip(k - w // 2, 0, len(n)), np.clip(k + w // 2 + 1, 0, len(n))
    n = (c[lo[1]] - c[lo[0]]) / (lo[1] - lo[0])[:, None]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    z = z[k]
    bear = np.unwrap(np.arctan2(n[:, 1], n[:, 0]))
    low = np.r_[False, z > 200, False]
    e = np.flatnonzero(low[1:] != low[:-1])
    for a, b in zip(e[::2], e[1::2]):
        deep = np.flatnonzero(z[a:b] > .7 * z[a:b].max()) + a
        rows = []
        for s in range(deep[0], deep[-1] - 15, 15):
            g = np.diff(t[np.searchsorted(t, s - 15):np.searchsorted(t, s + 30)])
            up = n[s:s + 16, 2].mean()
            if len(g) < 12 or g.min() < .25 or g.max() > 4 or abs(up) < .34:
                continue
            u = (z[s] - z[s + 15]) / 15 / up
            if .4 < u < 4:
                side = np.degrees(np.abs(np.diff(bear[s:s + 16]))).mean() * np.sqrt(1 - up ** 2)
                rows.append((np.degrees(np.arcsin(up)), z[s:s + 15].mean(), np.log(np.median(g)), np.log(u), np.log(side)))
        r = np.array(rows).reshape(-1, 5)
        i, j = np.triu_indices(len(r), 1)
        d = r[i] - r[j]
        ok = (np.abs(d[:, 0]) < 10) & (np.abs(d[:, 1]) < 80) & (np.abs(d[:, 2]) < .07) & (np.abs(d[:, 3]) > .15)
        if ok.any():
            out.setdefault(tag, []).append(np.column_stack([d[ok, 3], d[ok, 4]]))
s = {}
for tag, v in out.items():
    v = np.vstack(v)
    if len(v) >= 20:
        s[tag] = (v[:, 0] @ v[:, 1]) / (v[:, 0] @ v[:, 0]), np.mean(v[:, 0] * v[:, 1] > 0), len(v)
x, y = np.array([v[0] for v in s.values()]), np.array([v[1] for v in s.values()])
rng = np.random.default_rng(3)
b = x[rng.integers(len(x), size=(5000, len(x)))].mean(1)
print(f"{len(s)} tags, {sum(v[2] for v in s.values())} pairs: slope of the turning on the speed {x.mean():+.2f} (tags drawn anew {np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f}), above zero on {(x > 0).sum()}; the faster one turns more in {100 * y.mean():.0f}% of the pairs")
