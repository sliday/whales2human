"""Which side is the positive one? Usage: side.py S06_DIR

From the raw vectors. 1. Is `Aw` the direction up? Whales that sink go nose down. 2. Is `Mw` the field of the earth? North of
the equator it points down. 3. Which way does the second axis point when the whale is level, by the heading in the file?
4. With a positive roll, is that axis up or down? 5. Do whales lean into fast turns, or out of them?
"""
import glob
import re
import sys

import numpy as np
import scipy.io

rows = []
for f in sorted(glob.glob(sys.argv[1] + "/*.mat")):
    m = scipy.io.loadmat(f, variable_names=["Aw", "Mw", "pitch", "roll", "head", "p", "fs"])
    fs = float(m["fs"][0][0])
    n = int(len(m["p"]) / fs)
    i = (np.arange(n) * fs).astype(int)
    a, b = np.nan_to_num(m["Aw"])[i], np.nan_to_num(m["Mw"])[i]
    r, q, h, p = (np.nan_to_num(m[k].ravel())[i] for k in ("roll", "pitch", "head", "p"))
    a, b = np.where(np.abs(a).sum(1, keepdims=True) > 0, a, np.nan), np.where(np.abs(b).sum(1, keepdims=True) > 0, b, np.nan)
    up = a / np.linalg.norm(a, axis=1, keepdims=True)
    fall = np.r_[p[10:] - p[:-10], np.zeros(10)]
    nose = np.nanmean(up[fall > 10, 0])  # the first axis on the way down
    dip = np.degrees(np.arcsin(np.clip((b * up).sum(1) / np.linalg.norm(b, axis=1), -1, 1)))
    north = b - (b * up).sum(1, keepdims=True) * up
    north /= np.linalg.norm(north, axis=1, keepdims=True)
    # compass direction of the first and the second axis, east taken so that the first one fits the heading of the file
    for sign in (1, -1):
        east = sign * np.cross(up, north)
        x = np.arctan2(east[:, 0], north[:, 0])
        if np.nanmedian(np.abs(np.angle(np.exp(1j * (x - h)))[np.abs(q) < 1])) < .2:
            break
    level = (np.abs(q) < .5) & (np.abs(r) < .3)
    y = np.angle(np.exp(1j * (np.arctan2(east[:, 1], north[:, 1]) - x)))[level]
    lean = np.nanmean(up[(r > .5) & (r < 2.6) & (np.abs(q) < 1), 1])
    turn = np.angle(np.exp(1j * (np.r_[h[8:], h[-8:]] - h)))
    fast = (np.abs(turn) > 1) & (np.abs(q) < .5) & (np.abs(np.r_[r[4:], r[-4:]]) < 1.2) & (p > 5)
    rows.append((nose, np.nanmedian(dip), np.degrees(np.nanmedian(y)), lean, np.mean(np.sign(np.r_[r[4:], r[-4:]][fast]) == np.sign(turn[fast])), fast.sum(), np.nanmean(up[level, 2])))
v = np.array(rows)
print(f"files {len(v)}, left out for missing axes {np.isnan(v).any(1).sum()}")
v = v[~np.isnan(v).any(1)]
print(f"1. first axis on the way down: {v[:, 0].max():+.2f} at most, in {(v[:, 0] < 0).sum()} of {len(v)} files it points down, so Aw is the direction up and the first axis is the nose; third axis of a level whale {v[:, 6].mean():+.2f}")
print(f"2. dip of Mw against up: {np.median(v[:, 1]):+.0f} degrees, below the horizon in {(v[:, 1] < 0).sum()} files")
print(f"3. second axis of a level whale lies {np.median(v[:, 2]):+.0f} degrees from the nose by the compass of the file (+90 is right), in {(v[:, 2] > 0).sum()} files to the right")
print(f"4. with a positive roll the second axis points {'up' if np.median(v[:, 3]) > 0 else 'down'} ({np.median(v[:, 3]):+.2f}), so the {'RIGHT side is up and the whale lies on its LEFT' if np.median(v[:, 3]) * np.median(v[:, 2]) > 0 else 'RIGHT side is down'}")
print(f"5. fast turns (over 57 degrees in 8 s): positive roll goes with a turn to the right in {100 * np.average(v[:, 4], weights=v[:, 5]):.0f}% of {int(v[:, 5].sum())} s")
