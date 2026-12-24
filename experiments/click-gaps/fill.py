"""Made-up clicks for the three dives that the click table lacks.   fill.py CLALL.TXT S06 FOLDER

The dive comes from the pressure of the tag. First and last click lie as far from the surface as in the whale's other dives (median), the clicks are even.
Good for asking when a whale hunts, useless for its rhythm."""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.signal import medfilt

import click_gaps as g

OFF = {"sw14_119b": 31580}                                                         # the tag came off the whale (#1953)
out = Path(sys.argv[3])
out.mkdir(exist_ok=True)
for tag in ("sw14_119b", "sw15_078c"):
    f = Path(sys.argv[2]) / f"{tag}prh10.mat"
    c = g.clicks(sys.argv[1], {tag: f})[tag][:, 0]
    m = loadmat(f, variable_names=["p", "fs"])
    fs, p = m["fs"].item(), m["p"].ravel()
    p = medfilt(np.interp(np.arange(0, len(p) / fs), np.arange(len(p)) / fs, p), 15)[:OFF.get(tag, 10**9)]
    first, last, step, missing = [], [], [], []
    for a, b in g.runs(p >= 20):
        if p[a:b].max() > 250 and a > 0 and b < len(p):
            q = c[(c > a) & (c < b)]
            if len(q) > 50:
                first.append(q[0] - a), last.append(b - q[-1]), step.append(np.median(np.diff(q)[np.diff(q) > .2]))
            elif a > c[0] and b < c[-1]:
                missing.append((a, b))
    for a, b in missing:
        t = np.arange(a + np.median(first), b - np.median(last), np.median(step))
        z = np.interp(t, np.arange(len(p)), p)
        (out / f"{tag}.{a:06d}.txt").write_text("".join(f'"0" {x:.4f} "{tag}" {y:.4f}\n' for x, y in zip(t, z)))
        print(f"{tag}: dive {a} to {b} s, made-up clicks {t[0]:.0f} to {t[-1]:.0f} s, {len(t)} of them, {z.min():.0f} to {z.max():.0f} m")
