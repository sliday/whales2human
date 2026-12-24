"""After the vote: the same with other bands, shares of beats and windows. Usage: python3 -I killer_more.py corky_400hz.rda corky_ecg.rda"""
import contextlib
import io
import pathlib
import runpy
import sys

import numpy as np
import scipy.signal as sg

with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(pathlib.Path(__file__).with_name("killer.py")))
X, at, gap, T, LEN, FS = (g[k] for k in ("X", "at", "gap", "T", "LEN", "FS"))
beat, n, t0 = g["beat"], g["n"], g["t0"]
every = np.r_[np.nan, np.diff(beat)]
i = ((beat - t0) * FS).astype(int)
ok = (i > FS) & (i < n - 3 * FS) & (every > .6) & (every < 2.2)
i, every = i[ok], every[ok]
for lo, hi in ((1.5, 8), (2, 12), (3, 20), (5, 30)):
    Y = sg.sosfiltfilt(sg.butter(3, [lo, hi], "band", fs=FS, output="sos"), X, axis=0)
    W = np.array([Y[j:j + LEN] for j in i])
    q = np.sqrt((W ** 2).sum(2).mean(1))
    for share in (.5, .7, .9):
        k = q < np.quantile(q, share)
        w, r = W[k], every[k]
        c = np.quantile(r, [1 / 3, 2 / 3])
        A, B = w[r <= c[0]], w[r >= c[1]]
        ratio = np.log(np.median(r[r >= c[1]]) / np.median(r[r <= c[0]]))
        g["draw"].__globals__["RATIO"] = ratio
        v = g["stretch"](np.median(A, 0), np.median(B, 0))
        b = g["draw"](A, B, 40)
        print(f"{lo} to {hi} Hz, quietest {100 * share:.0f}%, {len(A)} and {len(B)} beats: likeness {v[0]:.2f}, exponent {np.log(v[1]) / ratio:+.2f} (95% {np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f})", flush=True)
