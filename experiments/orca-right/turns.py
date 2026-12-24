"""After the score: which way do the whales of 2009 to 2014 turn while they lie on a side? Usage: turns.py DIR

A. Heading from the raw axes smoothed at 0.2 Hz, rate of turn second by second. B. Another way: the heading of the file, from the
third second to the last but two of single spells of 10 s or more, net change by length. Plus is to the right, seen from above.
On the right side the belly points to the left, on the left side to the right.
"""
import glob
import itertools
import sys

import numpy as np
import scipy.signal as sg

rng = np.random.default_rng(1)


def flips(u):
    u = np.array(u)
    z = (np.array(list(itertools.product((1, -1), repeat=len(u)))) if len(u) < 18 else rng.choice([-1, 1], (40000, len(u)))) @ u
    return np.mean(np.abs(z) >= abs(u.sum()) - 1e-12)


A, B, size = {}, {}, {}
for f in sorted(glob.glob(sys.argv[1] + "/oo*.npz")):
    t, m, fs = f.split("/oo")[1][:7], np.load(f), 5
    if t == "11_224b":  # turned front to back
        continue
    z, r, q = m["p"].astype(float), np.degrees(m["roll"].astype(float)), np.degrees(m["pitch"].astype(float))
    lo = lambda x: sg.sosfiltfilt(sg.butter(2, .2, fs=fs, output="sos"), np.nan_to_num(x.astype(float)), axis=0)
    a, b = lo(m["Aw"]), lo(m["Mw"])
    up = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    n = b - (b * up).sum(1, keepdims=True) * up
    w = np.degrees(np.gradient(np.unwrap(np.arctan2(n[:, 2] * up[:, 1] - n[:, 1] * up[:, 2], n[:, 0])))) * fs
    ok = (z > 30) & (np.abs(q) < 50)
    head = m["head"].astype(float)
    for name, k in (("on the right side", ok & (r < -45) & (r > -135)), ("on the left side", ok & (r > 45) & (r < 135)), ("upright", ok & (np.abs(r) < 30))):
        j = k & (np.abs(w) < 60)
        if j.sum() >= 150:
            A.setdefault(name, {})[t] = w[j].mean()
            size.setdefault(name, []).append(np.abs(w[j]).mean())
        d = np.diff(np.r_[0, k.astype(int), 0])
        v = []
        for x, y in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
            if y - x >= 10 * fs:
                h = np.unwrap(head[x + 2 * fs:y - 2 * fs][::fs])
                v.append((np.degrees(h[-1] - h[0]), (len(h) - 1)))
        if len(v) >= 3:
            v = np.array(v)
            B.setdefault(name, {})[t] = v[:, 0].sum() / v[:, 1].sum()
for word, o in (("A. second by second", A), ("B. single spells of 10 s or more, heading of the file", B)):
    print(word)
    for name, v in o.items():
        x = list(v.values())
        print(f"   {name}: {np.mean(x):+.1f} degrees a second, to the right on {sum(e > 0 for e in x)} of {len(x)} tags, two-sided p {flips(x):.4f}; " + ", ".join(f"{t} {e:+.1f}" for t, e in v.items()))
print("size of the turn without its sign: " + ", ".join(f"{k} {np.mean(v):.1f}" for k, v in size.items()))
