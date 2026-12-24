"""Looks in every record for a stretch below 10 m in which the posture stands still, as on a tag that floats up alone.

Usage: python3 -I experiments/tag-off/find.py S06_DIR [S06_NEW_DIR]
In steps of 60 s: the mean direction of gravity in the tag turns by less than 3 degrees from one minute to the next,
spreads by less than 5 degrees within the minute, and the depth falls by 6 to 30 m. At least 4 such minutes in a row.
"""
import pathlib
import re
import sys

import numpy as np
import scipy.io

for d in sys.argv[1:]:
    for f in sorted(pathlib.Path(d).glob("sw*prh*.mat")):
        m = scipy.io.loadmat(f, variable_names=["p", "Aw", "fs"])
        fs, z, a = float(m["fs"].squeeze()), m["p"].ravel(), m["Aw"]
        k = int(60 * fs)
        n = len(z) // k
        a, z = a[:n * k].reshape(n, k, 3), z[:n * k].reshape(n, k)
        c = np.nanmean(a, 1)
        c /= np.linalg.norm(c, axis=1)[:, None]
        u = a / np.linalg.norm(a, axis=2)[:, :, None]
        spread = np.degrees(np.arccos(np.clip(np.nanmedian((u * c[:, None]).sum(2), 1), -1, 1)))
        step = np.r_[0, np.degrees(np.arccos(np.clip((c[1:] * c[:-1]).sum(1), -1, 1)))]
        up = z[:, 0] - z[:, -1]
        ok = (step < 3) & (spread < 5) & (up > 6) & (up < 30) & (np.nanmin(z, 1) > 10)
        runs, i = [], 0
        while i < n:
            j = i
            while j < n and ok[j]:
                j += 1
            if j - i >= 4:
                after = np.nanmax(z[j + 1:]) if j + 1 < n else np.nan
                runs.append(f"{60 * i} to {60 * j} s, {z[i, 0]:.0f} to {z[j - 1, -1]:.0f} m, {np.mean(up[i:j]) / 60:.2f} m/s, deepest after it {after:.0f} m")
            i = max(j, i + 1)
        print(re.match(r"(sw\d\d_\d+[a-d])", f.name)[1], "|", "; ".join(runs) or "none", "| record ends at", 60 * n, "s")
