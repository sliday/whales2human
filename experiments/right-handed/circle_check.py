"""Second calculation for the second plan, no shared code. Usage: circle_check.py S06_DIR S06_NEW_DIR

Heading from the raw axes: the compass in the horizontal plane. Net angle over upright stretches of 20 s and more.
"""
import glob
import re
import sys

import numpy as np
import scipy.io

NAME = dict(p.split(":") for p in "14_114a:SOPH 14_114b:JOCASTA 14_119b:TBB 15_078a:FORK 15_085a:FORK 15_090b:FORK 15_091a:TBB 15_097a:TBB 15_100a:LAIUS 15_100b:SOPH 16_133a:JOCASTA 16_134a:LAIUS".split())
who = {}
for path in sorted(glob.glob(sys.argv[1] + "/*.mat") + glob.glob(sys.argv[2] + "/*.mat")):
    tag = re.search(r"sw(\d\d_\d+[a-d])", path)[1]
    if tag in ("16_115b", "16_133b"):
        continue
    m = scipy.io.loadmat(path, variable_names=["Aw", "Mw", "p", "fs"])
    fs = float(m["fs"][0][0])
    n = int(len(m["p"]) / fs / 2)
    cut = (np.arange(n + 1) * fs * 2).astype(int)  # means of two seconds
    a, b = (np.add.reduceat(np.nan_to_num(m[k]), cut[:-1], 0)[:n] for k in ("Aw", "Mw"))
    p = np.nan_to_num(m["p"].ravel())[cut[:-1]]
    up = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    east = np.cross(up, b)  # the frame of these files is left-handed, so this is east and not west
    north = b - (b * up).sum(1, keepdims=True) * up
    east /= np.maximum(np.linalg.norm(east, axis=1, keepdims=True), 1e-9)
    north /= np.maximum(np.linalg.norm(north, axis=1, keepdims=True), 1e-9)
    head = np.unwrap(np.arctan2(east[:, 0], north[:, 0]))
    ok = (up[:, 2] > .6) & (p > 100) & (np.abs(up[:, 0]) < .7)
    e = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
    total = time = 0
    for i, j in zip(e[::2], e[1::2]):
        if j - i >= 10:
            total, time = total + np.degrees(head[j - 1] - head[i]), time + 2 * (j - 1 - i)
    who.setdefault(NAME.get(tag, tag), []).append(60 * total / max(time, 1))
w = np.array([np.mean(v) for v in who.values()])
z = np.random.default_rng(1).choice([-1, 1], (20000, len(w))) @ w
print(f"{len(w)} whales, turning upright {w.mean():+.1f} degrees a minute (error {w.std(ddof=1) / np.sqrt(len(w)):.1f}), to the right in {(w > 0).sum()}, two-sided p {np.mean(np.abs(z) >= abs(w.sum()) - 1e-12):.3f}")
