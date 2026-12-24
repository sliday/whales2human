"""The trial on Dominica that set the band of plan.md, as it was run before the plan. Put into the repository after the score.

Usage: python3 -I coarse.py clall_dominica.txt S06_DIR S06_NEW_DIR      (NumPy, pandas, SciPy)
Stretches of T seconds, one after the other, deeper than 200 m and than half the greatest depth of the dive. The turn is the net change of
bearing from the first to the last second, not reduced by the tilt. Clicks: 8 or more, no gap below 0.25 or above 4 s that starts within.
"""
import glob
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("s", pathlib.Path(__file__).parents[1] / "scan-step" / "score.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
O = {}
for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
    t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
    if t in clicks and t not in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):
        O[t] = (*s.nose(f), clicks[t])
rng = np.random.default_rng(1)
for T in (20, 40, 60):
    B, n = [], 0
    for p, f, c in O.values():
        f = f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)
        h, tilt = np.arctan2(f[:, 1], f[:, 0]), np.arcsin(np.clip(f[:, 2], -1, 1))
        g = np.diff(c)
        odd = c[:-1][(g < .25) | (g > 4)]
        rows, d = [], np.diff(np.r_[0, (p > 200).astype(int), 0])
        for k, (x, y) in enumerate(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))):
            deep = np.flatnonzero(p[x:y] > .5 * p[x:y].max()) + x
            for b in range(deep[0], deep[-1] - T, T):
                i = slice(np.searchsorted(c, b), np.searchsorted(c, b + T))
                if np.searchsorted(odd, b) == np.searchsorted(odd, b + T) and i.stop - i.start >= 8:
                    turn = abs(np.degrees(np.angle(np.exp(1j * (h[b + T] - h[b])))))
                    rows.append((k, p[b], (b - deep[0]) / (deep[-1] - deep[0]), np.log(np.median(np.diff(c[i]))), turn, abs(tilt[b]), tilt[b]))
        r = np.array(rows)
        if len(r) < 40:
            continue
        n += len(r)
        dive = pd.get_dummies(r[:, 0].astype(int)).values.astype(float)
        X = np.column_stack([r[:, 3], r[:, 1] / 1000, r[:, 2], r[:, 2] ** 2, r[:, 5], r[:, 6], dive])
        B.append(np.linalg.lstsq(X, np.log(r[:, 4] + 3), rcond=None)[0][0])
    B = np.array(B)
    b = B[rng.integers(len(B), size=(4000, len(B)))].mean(1)
    print(f"{T} s apart: {len(B)} tags, {n} stretches, slope of log(turn + 3 degrees) on the log gap {B.mean():+.2f} (95% over tags {np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f}), below zero on {(B < 0).sum()}", flush=True)
