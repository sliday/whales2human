"""After the scores: the side of the roll with dates as units, since whales tagged on one day shared the sea and perhaps the prey.

Usage: python3 -I experiments/right-handed/dates.py S06_DIR S06_NEW_DIR
"""
import importlib.util
import itertools
import pathlib

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(1)
D = s.load()
for word, keep in (("all tags", D), ("without the three tags with a turned axis", {t: e for t, e in D.items() if t not in ("14_106b", "14_114b", "14_119b")})):
    d = {}
    for t, e in keep.items():
        d.setdefault(t[:-1], []).append(e[:, 1].mean())
    m = np.array([np.mean(v) for v in d.values()])
    f = np.array(list(itertools.product((1, -1), repeat=len(m)))) @ m
    b = 50 + 50 * m[rng.integers(len(m), size=(10000, len(m)))].mean(1)
    print(f"{word}: {len(keep)} tags on {len(m)} dates, by the left side {50 + 50 * m.mean():.1f}% (95% over dates {np.quantile(b, .025):.1f} to {np.quantile(b, .975):.1f}), over half on {(m > 0).sum()}, exact two-sided p {np.mean(np.abs(f) >= abs(m.sum()) - 1e-12):.5f}; by date " + ", ".join(f"{t[3:]} {50 + 50 * v:.0f}" for t, v in zip(d, m)))
