"""Second program, no shared code: neighbouring stretches. Usage: check.py clall.txt S06_DIR S06_NEW_DIR

The roll of the file cuts a dive into stretches: back up (roll within 60 degrees), belly up (beyond 120), left and right side between.
Each stretch of 6 clicks or more is set against the next one of the opposite kind that begins within 90 s. Mean of log gaps, one value a dive.
"""
import csv
import os
import sys

import numpy as np
import scipy.io

rng = np.random.default_rng(9)
clicks = {}
with open(sys.argv[1]) as f:
    next(f)
    for r in csv.reader(f, delimiter=" "):
        clicks.setdefault(r[2], []).append(float(r[1]))
res = {"back up against belly up": {}, "right side up against left side up": {}}
for folder in sys.argv[2:4]:
    for name in sorted(os.listdir(folder)):
        tag = name.split("prh")[0]
        if not name.endswith(".mat") or tag not in clicks or tag in ("sw14_106b", "sw14_114b", "sw14_119b"):
            continue
        m = scipy.io.loadmat(os.path.join(folder, name), variable_names=["roll", "pitch", "p", "fs"])
        fs = float(np.squeeze(m["fs"]))
        roll, pitch, z = (np.nan_to_num(np.ravel(m[k])) for k in ("roll", "pitch", "p"))
        t = np.sort(np.array(clicks[tag]))
        t = t[(t * fs).astype(int) < len(z)]
        i = (t * fs).astype(int)
        r, q, z = np.degrees(roll[i]), np.degrees(pitch[i]), z[i]
        kind = np.where(np.abs(r) < 60, 1, np.where(np.abs(r) > 120, 2, np.where(r > 0, 3, 4)))  # plus is right side up
        kind[np.abs(q) > 60] = 0
        gap = np.append(np.diff(t), 99)
        bad = np.flatnonzero((gap < .25) | (gap > 4))
        near = np.searchsorted(bad, np.searchsorted(t, t - 20)) != np.searchsorted(bad, np.searchsorted(t, t + 20))
        dive = np.cumsum(np.append(0, (np.diff(t) > 180)))
        for d in np.unique(dive):
            k = np.flatnonzero(dive == d)
            if len(k) < 300 or z[k].max() < 200:
                continue
            k = k[z[k] > .7 * z[k].max()]
            cut = np.flatnonzero((np.diff(kind[k]) != 0) | (np.diff(k) > 1)) + 1
            runs = [(kind[j[0]], t[j[0]], t[j[-1]], np.log(gap[j[:-1]]).mean()) for j in np.split(k, cut) if len(j) >= 7 and kind[j[0]] and not near[j].any()]
            for word, a, b in (("back up against belly up", 1, 2), ("right side up against left side up", 3, 4)):
                own = [x for x in runs if x[0] in (a, b)]
                v = [(y[3] - x[3]) * (1 if y[0] == a else -1) for x, y in zip(own, own[1:]) if x[0] != y[0] and y[1] - x[2] < 90]
                # both orders of change must be there, so that a drift of the gap through the dive falls out
                up, down = [e for e, (x, y) in zip(v, [(x, y) for x, y in zip(own, own[1:]) if x[0] != y[0] and y[1] - x[2] < 90]) if y[0] == a], [e for e, (x, y) in zip(v, [(x, y) for x, y in zip(own, own[1:]) if x[0] != y[0] and y[1] - x[2] < 90]) if y[0] == b]
                if up and down:
                    res[word].setdefault(tag, []).append((np.mean(up) + np.mean(down)) / 2)
for word, o in res.items():
    x = np.array([np.mean(v) for v in o.values()])
    z = (rng.choice([-1, 1], (40000, len(x))) * x).mean(1)
    print(f"{word}: gap {100 * x.mean():+.1f}%, plus on {(x > 0).sum()} of {len(x)} tags, {sum(map(len, o.values()))} dives, two-sided p {np.mean(np.abs(z) >= abs(x.mean())):.4f}")
