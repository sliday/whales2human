"""Second calculation, no shared code. Usage: check.py S06_DIR S06_NEW_DIR   (NumPy, SciPy to read files)

A steep whale has a back that points somewhere on the horizon. Nose down and seen from above, a spin to the left turns the
back counterclockwise. Nose up it is clockwise. The turning of that direction is added up over each way.
"""
import glob
import re
import sys

import numpy as np
import scipy.io

NAME = dict(p.split(":") for p in "14_114a:SOPH 15_078a:FORK 15_085a:FORK 15_090b:FORK 15_091a:TBB 15_097a:TBB 15_100a:LAIUS 15_100b:SOPH 16_134a:LAIUS".split())
rng = np.random.default_rng(6)
who = {"down": {}, "up": {}}
for path in sorted(glob.glob(sys.argv[1] + "/*.mat") + glob.glob(sys.argv[2] + "/*.mat")):
    tag = re.search(r"sw(\d\d_\d+[a-d])", path)[1]
    if tag in ("14_106b", "14_114b", "14_119b", "16_133b", "16_115b"):
        continue
    m = scipy.io.loadmat(path, variable_names=["pitch", "roll", "head", "p", "fs"])
    fs = float(m["fs"][0][0])
    i = (np.arange(int(len(m["p"]) / fs / 2)) * 2 * fs).astype(int)  # every two seconds
    q, r, h, p = (np.nan_to_num(m[k].ravel())[i] for k in ("pitch", "roll", "head", "p"))
    # the back on the horizon, clockwise from north, from the angles of the file
    north = -np.sin(q) * np.cos(r) * np.cos(h) + np.sin(r) * np.sin(h)
    east = -np.sin(q) * np.cos(r) * np.sin(h) - np.sin(r) * np.cos(h)
    d = np.angle(np.exp(1j * np.diff(np.arctan2(east, north)))) / (2 * np.pi)
    under = np.flatnonzero(np.diff(np.r_[0, (p > 20).astype(int), 0]))
    for a, b in zip(under[::2], under[1::2]):
        if p[a:b].max() < 200:
            continue
        low = a + np.flatnonzero(p[a:b] > .85 * p[a:b].max())
        for word, x, y, ok, s in (("down", a, low[0], q < -np.pi / 4, -1), ("up", low[-1], b - 1, q > np.pi / 4, 1)):
            k = np.arange(x, y)
            k = k[ok[k] & ok[np.minimum(k + 1, len(ok) - 1)] & (np.abs(d[np.minimum(k, len(d) - 1)]) < .3)]
            if len(k) >= 30:
                who[word].setdefault(NAME.get(tag, tag), {}).setdefault(tag, []).append(s * d[k].sum())
for word, w in who.items():
    x = np.array([np.mean([np.mean(v) for v in t.values()]) for t in w.values()])
    z = rng.choice([-1, 1], (20000, len(x))) @ x
    print(f"way {word}: {sum(len(v) for t in w.values() for v in t.values())} ways, {len(x)} whales, net spin {x.mean():+.2f} turns to the left, left in {(x > 0).sum()}, two-sided p {np.mean(np.abs(z) >= abs(x.sum()) - 1e-12):.4f}")
