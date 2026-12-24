"""Second program, no shared code: pitch, roll and heading of the files, steps of 5 s, no smoothing but the mean of a second. Usage: check.py S06_DIR S06_NEW_DIR

The nose turns by dq up and dh cos(q) to the right between two moments 5 s apart. With the roll r (plus: right side up) the part toward the back is
dq cos(r) - dh cos(q) sin(r) and the part toward the right flank dh cos(q) cos(r) + dq sin(r): with the right side up the back points to the left.
The frozen version had both signs of sin(r) the wrong way round. That is corrected after the score.
"""
import os
import sys

import numpy as np
import scipy.io
import scipy.stats

out = []
for d in sys.argv[1:3]:
    for f in sorted(os.listdir(d)):
        tag = f.split("prh")[0]
        if not f.endswith(".mat") or not f.startswith("sw") or tag in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):
            continue
        m = scipy.io.loadmat(os.path.join(d, f), variable_names=["pitch", "roll", "head", "p", "fs"])
        fs = float(np.squeeze(m["fs"]))
        n = int(m["p"].size / fs)
        s = lambda v: np.array([np.angle(np.mean(np.exp(1j * c))) for c in np.array_split(np.nan_to_num(np.ravel(v))[:int(n * fs)], n)])
        q, r, h = (s(m[k]) for k in ("pitch", "roll", "head"))
        z = np.nan_to_num(np.ravel(m["p"]))[(np.arange(n) * fs).astype(int)]
        low = np.concatenate([[0], (z > 200).astype(int), [0]])
        ok = np.zeros(n, bool)
        for a, b in zip(np.flatnonzero(np.diff(low) > 0), np.flatnonzero(np.diff(low) < 0)):
            ok[a:b] = z[a:b] > .7 * z[a:b].max()
        turn = lambda v: np.angle(np.exp(1j * (v[5:] - v[:-5])))
        dq, dh, dr = turn(q), turn(h) * np.cos((q[5:] + q[:-5]) / 2), turn(r)
        rm = r[:-5] + dr / 2
        k = ok[:-5] & ok[5:] & (np.abs(q[:-5]) < 1) & (np.abs(q[5:]) < 1) & (np.abs(dr) < np.radians(10))
        if k.sum() < 1200:
            continue
        back, flank = dq * np.cos(rm) - dh * np.sin(rm), dh * np.cos(rm) + dq * np.sin(rm)
        side, up = k & (np.abs(np.sin(rm)) > np.sin(np.pi / 3)), k & (np.cos(rm) > np.cos(np.pi / 6))
        if min(side.sum(), up.sum()) < 100:
            continue
        g = lambda v, w: np.median(np.abs(v[w]))
        out.append((g(back, k) / (g(back, k) + g(flank, k)), g(dh, side) / g(dh, up), g(dq, side) / g(dq, up)))
o = np.array(out)
for j, (w, c) in enumerate((("share of the turning toward back or belly", .5), ("turning seen from above, on a side against upright", 1), ("turning up and down, on a side against upright", 1))):
    print(f"{w}: median tag {np.median(o[:, j]):.2f}, above {c} on {(o[:, j] > c).sum()} of {len(o)}, two-sided Wilcoxon p {scipy.stats.wilcoxon(o[:, j] - c).pvalue:.6f}")
