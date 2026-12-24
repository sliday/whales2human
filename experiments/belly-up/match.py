"""After the score: like with like. Usage: match.py clall.txt S06_DIR S06_NEW_DIR

Each window belly up is set beside windows back up of the same dive, with the nose at the same tilt, at the same depth and near in time.
No straight line is laid through anything.
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(3)
D = s.load()
for tilt, depth, place in ((10, 50, 1), (10, 50, .15), (5, 30, 1), (15, 100, .1)):
    for name, sel in (("belly up against back up", lambda r: (r < -.5, r > .5)), ("on a side against back up", lambda r: (np.abs(r) < .5, r > .5))):
        out, used = [], 0
        for w in D.values():
            r = w[:, 4] / np.maximum(np.hypot(w[:, 4], w[:, 5]), .1)
            q = np.degrees(np.arcsin(np.clip(w[:, 3], -1, 1)))
            x, y = (np.flatnonzero(k) for k in sel(r))
            v = []
            for i in x:
                j = y[(w[y, 0] == w[i, 0]) & (np.abs(q[y] - q[i]) < tilt) & (np.abs(w[y, 2] - w[i, 2]) < depth) & (np.abs(w[y, 1] - w[i, 1]) < place)]
                if len(j):
                    v.append(w[i, 6] - w[j, 6].mean())
            if len(v) >= 10:
                out.append(np.mean(v))
                used += len(v)
        b = np.array(out)
        z = (rng.choice([-1, 1], (40000, len(b))) * b).mean(1)
        k = b[rng.integers(len(b), size=(4000, len(b)))].mean(1)
        print(f"tilt within {tilt} degrees, depth within {depth} m, place within {place}: {name} {100 * b.mean():+.1f}% ({100 * np.quantile(k, .025):+.1f} to {100 * np.quantile(k, .975):+.1f}), {len(b)} tags, {used} windows, longer on {(b > 0).sum()}, two-sided p {np.mean(np.abs(z) >= abs(b.mean())):.3f}", flush=True)
