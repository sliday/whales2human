"""Second program, no shared code: the side from the heights of the two flanks. Usage: python3 -I check.py DIR      (NumPy, SciPy)

The second axis of Aw points to one flank. Which one follows from the frame of the file. This cannot show
a file that is mirrored as a whole. mn10_132a, left out by the plan, is given apart.
A pass over the back: the back axis goes from above +.7 to below -.7 with no return between, and the higher flank in between names the side.
"""
import glob
import re
import sys

import numpy as np
import scipy.io

over, lying, hand = {}, {}, []
for f in sorted(glob.glob(sys.argv[1] + "/mn*prh.mat")):
    m = scipy.io.loadmat(f, variable_names=["Aw", "Mw", "p", "fs", "roll", "head"])
    if "Aw" not in m:
        continue
    t, w = re.search(r"mn\d\d_\d+[a-z]", f)[0], 5
    n = len(m["p"]) // w * w
    a, b = (np.nanmean(m[k][:n].reshape(-1, w, 3), 1) for k in ("Aw", "Mw"))  # means of a second
    z = np.nanmean(m["p"].ravel()[:n].reshape(-1, w), 1)
    a = a / np.linalg.norm(a, axis=1)[:, None]
    # `head` grows clockwise. With the nose level and the body upright, the second axis has the compass course of the nose plus or minus 90 degrees
    up = a
    north = b - (b * up).sum(1)[:, None] * up
    north = north / np.linalg.norm(north, axis=1)[:, None]
    east = np.cross(up, north)
    ok = (np.abs(a[:, 0]) < .3) & (a[:, 2] > .95)
    course = lambda k: np.arctan2(east[ok, k], north[ok, k])
    head = np.angle(np.nanmean(np.exp(1j * m["head"].ravel()[:n].reshape(-1, w)), 1))[ok]
    d = np.angle(np.mean(np.exp(1j * (course(1) - course(0)))))
    sense = np.sign(np.nanmedian(np.cos(head - course(0) - np.angle(np.nanmean(np.exp(1j * (head - course(0))))))))  # both grow the same way
    right = np.sign(np.sin(d)) * sense  # +1: the second axis lies 90 degrees clockwise of the nose, that is to the right
    hand.append(right)
    if np.mean(a[z > 10, 2] < -.7) > .2:
        continue
    flank, back = a[:, 1] * right, a[:, 2]  # flank > 0: the right flank is up, the whale is on its left
    good = (z > 10) & (np.abs(a[:, 0]) < np.sin(np.radians(60)))
    v, i = [], 0
    while i < len(back):
        if good[i] and back[i] > .7:
            j = i + 1
            while j < len(back) and good[j] and abs(back[j]) <= .7:
                j += 1
            if j < len(back) and good[j] and back[j] < -.7:
                mid = flank[i + 1:j] if j > i + 1 else flank[[i, j]]
                v.append(np.sign(mid[np.argmax(np.abs(mid))]))
            i = max(j, i + 1)
        else:
            i += 1
    side = good & (np.abs(back) < .7) & (np.abs(flank) > .5)
    if len(v) >= 3:
        over[t] = np.mean(np.array(v) > 0), len(v)
    if side.sum() >= 60:
        lying[t] = np.mean(flank[side] < 0), int(side.sum())
print(f"the second axis lies to the right of the nose on {sum(h > 0 for h in hand)} of {len(hand)} tags")
for word, d in (("over by the left", over), ("time on the right side", lying)):
    for note, u in (("", d), (", without mn10_132a as in the plan", {t: v for t, v in d.items() if t != "mn10_132a"})):
        x = np.array([v for v, _ in u.values()])
        print(f"{word}{note}: {100 * x.mean():.0f}%, over half on {(x > .5).sum()} of {len(x)} whales; " + ", ".join(f"{t} {100 * v:.0f}% ({n})" for t, (v, n) in u.items()))
