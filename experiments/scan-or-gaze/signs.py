"""After the score, asked for in review: what becomes of the windows of T-1894 on the way to a speed, tag by tag.

Usage: python3 -I signs.py clall_dominica.txt S06_DIR S06_NEW_DIR
Up is plus for both: the tilt is the mean sine of the smoothed nose axis (the x of Aw over its length), the climb is depth at the start
minus depth at the end over the seconds between. Speed = climb / sine. No offset is taken out for any tag. A negative speed means that the
whale sinks with the nose up or rises with the nose down. Such windows are left out, not turned round.
"""
import glob
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd
import scipy.io

spec = importlib.util.spec_from_file_location("g", pathlib.Path(__file__).with_name("score.py"))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
s = g.s
C = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
tot = np.zeros(6, int)
print("tag | windows of T-1894 | tilted 20 degrees or more in the window and both halves | of these against the nose | speed outside 0.3 to 5 m/s, otherwise | left | in dives with 4 | rank correlation of our tilt with the pitch of the file")
for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
    t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
    if t not in C or t in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):
        continue
    p, n = s.nose(f)
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    w = s.windows(p, n, C[t])
    if len(w) < 20:
        continue
    m = scipy.io.loadmat(f, variable_names=["pitch", "fs"])
    q = np.nan_to_num(m["pitch"].ravel())[(np.arange(len(p)) * float(m["fs"].squeeze())).astype(int)]
    d = np.diff(np.r_[0, (p > 200).astype(int), 0])
    c, keep = np.zeros(4, int), []
    for k, (x, y) in enumerate(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))):
        deep = np.flatnonzero(p[x:y] > .7 * p[x:y].max()) + x
        for r in w[w[:, 0] == k]:
            b = int(round(r[1] * (deep[-1] - deep[0]) + deep[0]))
            v = []
            for i, j in ((b, b + 20), (b, b + 10), (b + 10, b + 20)):
                up = n[i:j + 1, 2].mean()
                v.append((p[i] - p[j]) / (j - i) / up if abs(up) > g.STEEP else np.nan)
            if np.isfinite(v).all():
                c[0] += 1
                against, good = min(v) < 0, min(v) > .3 and max(v) < 5
                c[1] += against
                c[2] += not against and not good
                if good:
                    keep.append(k)
    c[3] = len(keep)
    four = sum(x for x in np.bincount(keep) if x >= 4) if keep else 0
    row = np.r_[len(w), c, four]
    tot += row
    print(t, "|", " | ".join(map(str, row)), f"| {np.corrcoef(np.argsort(np.argsort(n[:, 2])), np.argsort(np.argsort(q)))[0, 1]:+.2f}")
print("all |", " | ".join(map(str, tot)))
