"""Second plan: do whales turn to one side while upright? Usage: circle.py S06_DIR S06_NEW_DIR   (NumPy, SciPy)"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import scipy.io
from scipy.stats import rankdata

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(4)
rows = []
for d in sys.argv[1:3]:
    for f in sorted(pathlib.Path(d).glob("sw*prh*.mat")):
        tag = re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]
        e = s.overs(f)
        if len(e) < 10:
            continue
        m = scipy.io.loadmat(f, variable_names=["pitch", "roll", "head", "p", "fs"])
        fs = float(m["fs"].squeeze())
        i = (np.arange(int(len(m["p"]) / fs)) * fs).astype(int)
        r, q, h, z = (np.nan_to_num(m[k].ravel())[i] for k in ("roll", "pitch", "head", "p"))
        t = np.degrees(np.angle(np.exp(1j * np.diff(h))))
        out = []
        for lo, hi in ((0, 45), (135, 181)):
            a = np.abs(np.degrees(r))
            ok = (a >= lo) & (a < hi) & (np.abs(np.degrees(q)) < 45) & (z > 100)
            ok = ok[1:] & ok[:-1] & (np.abs(t) < 45)
            piece = np.cumsum(np.r_[1, (np.diff(np.flatnonzero(ok)) > 1).astype(int)]) * 1000 + np.arange(ok.sum()) // 60
            sums = np.bincount(np.unique(piece, return_inverse=True)[1], t[ok])
            rate = 60 * t[ok].sum() / ok.sum()
            null = 60 * (rng.choice([-1, 1], (4000, len(sums))) @ sums) / ok.sum()
            out += [rate, np.mean(np.abs(null) >= abs(rate)), ok.sum() / 3600]
        up = (np.abs(np.degrees(r)) < 45) & (z > 100) & (np.abs(np.degrees(q)) < 45)
        rows.append((tag, *out, np.degrees(r[up]).mean(), np.mean([x[1] for x in e])))
name = [s.WHALE.get(r[0], r[0]) for r in rows]
v = np.array([r[1:] for r in rows], float)


def whales(x):
    return np.array([x[[a == b for a in name]].mean() for b in dict.fromkeys(name)])


for word, c in (("upright", 0), ("upside down", 3)):
    w = whales(v[:, c])
    z = rng.choice([-1, 1], (20000, len(w))) @ w
    boot = [w[rng.integers(len(w), size=len(w))].mean() for _ in range(5000)]
    print(f"{word}: {v[:, c + 2].sum():.0f} hours, turning {w.mean():+.1f} degrees a minute (95% {np.quantile(boot, .025):+.1f} to {np.quantile(boot, .975):+.1f}), to the right in {(w > 0).sum()} of {len(w)} whales, two-sided p {np.mean(np.abs(z) >= abs(w.sum()) - 1e-12):.3f}; single tags beyond chance (p < .05) {(v[:, c + 1] < .05).sum()} of {len(v)}")
    a, b = rankdata(v[:, c]), rankdata(v[:, 7])
    r = np.corrcoef(a, b)[0, 1]
    null = np.array([np.corrcoef(a, rng.permutation(b))[0, 1] for _ in range(5000)])
    print(f"   against the share of rolls by the left side: rank r {r:+.2f}, two-sided p {np.mean(np.abs(null) >= abs(r)):.3f}")
print("by tag, degrees a minute upright: " + ", ".join(f"{t[3:]} {x:+.0f}" for (t, *_), x in zip(rows, v[:, 0])))
w = whales(v[:, 6])
print(f"mean roll while upright {w.mean():+.1f} degrees, from {w.min():+.0f} to {w.max():+.0f}")
