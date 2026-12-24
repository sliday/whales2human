"""Second calculation, no shared code. Usage: check.py S06_DIR S06_NEW_DIR   (NumPy, SciPy to read files)

The angle itself is followed: roll unwrapped from sample to sample. A roll over is a stretch in which it moves from the
last upright second by more than 130 degrees within 90 s. The side is the sign of the movement.
"""
import glob
import re
import sys
from math import comb

import numpy as np
import scipy.io

NAME = dict(p.split(":") for p in "14_106a:FRUIT 14_106b:SOURSOP 14_114a:SOPH 14_114b:JOCASTA 14_119a:SALLY 14_119b:TBB 15_061b:ATWOOD 15_078a:FORK 15_078b:NALGENE 15_078c:TWEAK 15_085a:FORK 15_090a:PINCHY 15_090b:FORK 15_091a:TBB 15_091b:SAM 15_097a:TBB 15_100a:LAIUS 15_100b:SOPH 16_103a:UNID 16_133a:JOCASTA 16_134a:LAIUS".split())
rng = np.random.default_rng(5)
tag_side = {}
for path in sorted(glob.glob(sys.argv[1] + "/*.mat") + glob.glob(sys.argv[2] + "/*.mat")):
    tag = re.search(r"sw(\d\d_\d+[a-d])", path)[1]
    m = scipy.io.loadmat(path, variable_names=["Aw", "p", "fs"])
    fs = float(m["fs"][0][0])
    n = int(len(m["p"]) / fs)
    at = (np.arange(n + 1) * fs).astype(int)
    a = np.add.reduceat(np.nan_to_num(m["Aw"]), at[:-1], 0)[:n]
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    p = np.nan_to_num(m["p"].ravel())[at[:-1]]
    lean = np.arctan2(a[:, 1], a[:, 2])  # from the raw axes, once a second
    good = (np.hypot(a[:, 1], a[:, 2]) > .5) & (p > 100)
    if np.median(np.abs(np.angle(np.exp(1j * lean[p < 5])))) > 1.6:  # which way is upright in this file
        lean = np.angle(np.exp(1j * (lean + np.pi)))
    side, i = [], 0
    while i < n - 1:
        if not good[i] or abs(lean[i]) > np.radians(30):
            i += 1
            continue
        total, j = 0., i
        while j < min(n - 1, i + 90) and good[j + 1]:
            total += np.angle(np.exp(1j * (lean[j + 1] - lean[j])))
            j += 1
            if abs(lean[j]) < np.radians(30) and abs(total) < np.radians(60):
                break  # upright again, start afresh from here
            if abs(total) > np.radians(130):
                side.append(np.sign(total))
                while j < n - 1 and good[j] and abs(lean[j]) > np.radians(30):
                    j += 1
                break
        i = max(j, i + 1)
    if len(side) >= 10:
        tag_side[tag] = np.array(side)
who = {}
for t, s in tag_side.items():
    who.setdefault(NAME.get(t, t), []).append(np.mean(s))
w = np.array([np.mean(v) for v in who.values()])
k, n = int((w > 0).sum()), len(w)
z = rng.choice([-1, 1], (20000, n)) @ w
print(f"tags {len(tag_side)}, whales {n}, rolls over {sum(map(len, tag_side.values()))}: {50 + 50 * w.mean():.1f}% to the positive side, whales over half {k}, two-sided p {np.mean(np.abs(z) >= abs(w.sum()) - 1e-12):.4f}")
half = np.array([[s[::2].mean(), s[1::2].mean()] for s in tag_side.values()])
print(f"every other roll of a tag against the rest: correlation over tags {np.corrcoef(half.T)[0, 1]:+.2f}")
print(", ".join(f"{t[3:]} {50 + 50 * s.mean():.0f} ({len(s)})" for t, s in tag_side.items()))
