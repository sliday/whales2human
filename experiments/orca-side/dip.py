"""Are the axes of the killer whale files sound? Usage: dip.py DIR   (files made by reduce.py)

Gravity and the field of the earth meet at one angle at one place, however the whale lies (discoveries/compass-repair.md).
"""
import glob
import re
import sys

import numpy as np

for f in sorted(glob.glob(sys.argv[1] + "/oo*.npz")):
    m = np.load(f)
    a, b, p, r, q = (m[k].astype(float) for k in ("Aw", "Mw", "p", "roll", "pitch"))
    k = (p > 2) & (np.abs(np.linalg.norm(a, axis=1) / np.median(np.linalg.norm(a, axis=1)) - 1) < .1)
    a, b, r, q = a[k], b[k], r[k], q[k]
    n = np.linalg.norm(b, axis=1)
    dip = np.degrees(np.arcsin(np.clip((a * b).sum(1) / np.linalg.norm(a, axis=1) / n, -1, 1)))
    over = np.abs(r) > np.radians(100)
    err = np.median(np.abs(np.angle(np.exp(1j * (np.arctan2(a[:, 1], a[:, 2]) - r)))[np.abs(q) < 1]))
    print(f"{re.search(r'oo(..._?[0-9]+[a-z])', f)[1]}: dip {np.median(dip):+.0f}, middle half {np.subtract(*np.quantile(dip, [.75, .25])):.1f}, on the back {np.median(dip[over]) if over.sum() > 20 else np.nan:+.0f}; field varies {100 * np.std(n) / n.mean():.0f}%; roll of the file against the axes {np.degrees(err):.1f} degrees")
