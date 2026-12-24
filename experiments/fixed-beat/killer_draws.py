"""After the review: the vote with many more draws and a wider search. The program of the vote, killer.py, is unchanged.

Usage: python3 -I killer_draws.py corky_400hz.rda corky_ecg.rda [vote | LOW HIGH]      (NumPy, SciPy)
vote: band and share of the vote, 2,000 draws. LOW HIGH: that band at three shares of beats, 400 draws each.
Stretch searched from .5 to 1.9 (exponents about -1.9 to +1.8) in place of .76 to 1.32.
"""
import contextlib
import io
import pathlib
import runpy
import sys

import numpy as np
import scipy.signal as sg

ask = sys.argv[3:]
sys.argv = sys.argv[:3]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(pathlib.Path(__file__).with_name("killer.py")))
X, T, LEN, FS, START, LO, HI, beat, n, t0 = (g[k] for k in ("X", "T", "LEN", "FS", "START", "LO", "HI", "beat", "n", "t0"))
rng, w = np.random.default_rng(7), (T >= LO) & (T <= HI)
grid = [(k, s) for k in np.exp(np.arange(np.log(.5), np.log(1.9), .01 if ask == ["vote"] else .02)) for s in np.arange(-.08, .081, .02)]
pos = np.array([(T[w] - START - s) / k + START for k, s in grid])  # where to read the first curve
ex = np.array([np.log(k) for k, _ in grid])


def stretch(m1, m2):
    c = m2[w].T.ravel()
    c = (c - c.mean()) / np.linalg.norm(c - c.mean())
    v = np.concatenate([np.interp(pos, T, m1[:, j]) for j in range(3)], 1)
    v = v - v.mean(1, keepdims=True)
    r = (v @ c) / np.linalg.norm(v, axis=1)
    return ex[r.argmax()], r.max()


every = np.r_[np.nan, np.diff(beat)]
i = ((beat - t0) * FS).astype(int)
ok = (i > FS) & (i < n - 3 * FS) & (every > .6) & (every < 2.2)
i, every = i[ok], every[ok]
todo = [(2, 12, .7, 2000)] if ask == ["vote"] else [(float(ask[0]), float(ask[1]), q, 400) for q in (.5, .7, .9)]
for lo, hi, share, times in todo:
    Y = sg.sosfiltfilt(sg.butter(3, [lo, hi], "band", fs=FS, output="sos"), X, axis=0)
    W = np.array([Y[j:j + LEN] for j in i])
    q = np.sqrt((W ** 2).sum(2).mean(1))
    k = q < np.quantile(q, share)
    W, r = W[k], every[k]
    c = np.quantile(r, [1 / 3, 2 / 3])
    A, B = W[r <= c[0]], W[r >= c[1]]
    ratio = np.log(np.median(r[r >= c[1]]) / np.median(r[r <= c[0]]))
    e, like = stretch(np.median(A, 0), np.median(B, 0))
    b = np.array([stretch(np.median(A[rng.integers(len(A), size=len(A))], 0), np.median(B[rng.integers(len(B), size=len(B))], 0))[0] for _ in range(times)]) / ratio
    print(f"{lo:g} to {hi:g} Hz, quietest {100 * share:.0f}%: exponent {e / ratio:+.2f}, likeness {like:.2f}, 95% of {times} draws {np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f}, half of them {np.quantile(b, .25):+.2f} to {np.quantile(b, .75):+.2f}, below .15 in {100 * np.mean(b < .15):.0f}%", flush=True)
