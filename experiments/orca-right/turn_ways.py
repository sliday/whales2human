"""After review: does the left turn on the right side hang on how it is measured? Usage: turn_ways.py DIR

Same tags, right side only (roll 45 to 135 degrees to the right, below 30 m). Heading of the file or from the smoothed axes, steps of 1/5, 1
or 2 s, limits on pitch and on fast turns on or off, 11_224b in or out, least time on the side.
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


T = {}
for f in sorted(glob.glob(sys.argv[1] + "/oo*.npz")):
    m = np.load(f)
    lo = lambda x: sg.sosfiltfilt(sg.butter(2, .2, fs=5, output="sos"), np.nan_to_num(x.astype(float)), axis=0)
    a, b = lo(m["Aw"]), lo(m["Mw"])
    up = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    n = b - (b * up).sum(1, keepdims=True) * up
    T[f.split("/oo")[1][:7]] = m["p"].astype(float), np.degrees(m["roll"].astype(float)), np.degrees(m["pitch"].astype(float)), np.arctan2(n[:, 2] * up[:, 1] - n[:, 1] * up[:, 2], n[:, 0]), m["head"].astype(float)
for name, file, step, pitch, fast, least, odd in (
        ("as on the page", False, 1, 50, 60, 30, False), ("the same with 11_224b", False, 1, 50, 60, 30, True), ("heading of the file", True, 1, 50, 60, 30, False), ("heading of the file, no limit on fast turns", True, 1, 50, 1e9, 30, False),
        ("heading of the file, no limits at all", True, 1, 90, 1e9, 30, True), ("heading of the file, steps of 1 s", True, 5, 50, 1e9, 30, False), ("smoothed axes, no limit on fast turns", False, 1, 50, 1e9, 30, False),
        ("smoothed axes, no limits at all", False, 1, 90, 1e9, 30, True), ("as on the page, median in place of mean", False, 1, 50, 60, 30, False), ("as on the page, 5 s on the side enough", False, 1, 50, 60, 5, False), ("as on the page, 2 min needed", False, 1, 50, 60, 120, False)):
    v = {}
    for t, (z, r, q, h1, h2) in T.items():
        if t == "11_224b" and not odd:
            continue
        h = h2 if file else h1
        w = np.degrees(np.angle(np.exp(1j * (h[step:] - h[:-step])))) * 5 / step
        k = (z > 30) & (r < -45) & (r > -135) & (np.abs(q) < pitch)
        k = k[step:] & k[:-step] & (np.abs(w) < fast)
        if k.sum() >= least * 5:
            v[t] = np.median(w[k]) if "median" in name else w[k].mean()
    x = list(v.values())
    print(f"{name}: {np.mean(x):+.1f} degrees a second, to the left on {sum(e < 0 for e in x)} of {len(x)} tags, two-sided p {flips(x):.4f}" + ("; to the right: " + ", ".join(f"{t} {e:+.1f}" for t, e in v.items() if e > 0) if any(e > 0 for e in x) else ""))
