"""Do the dives without listed clicks look like the other dives of the same whale? silent_dives.py CLALL.TXT S06"""
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

import click_gaps as g

files = {t: next(Path(sys.argv[2]).glob(t + "prh*.mat")) for t in ("sw14_119b", "sw15_078c")}
C = g.clicks(sys.argv[1], files)
for tag, f in files.items():
    m, t = loadmat(f, variable_names=["p", "fs", "pitch"]), C[tag][:, 0]
    fs, p = m["fs"].item(), m["p"].ravel()
    s = np.round(np.arange(int((len(p) - 1) / fs)) * fs).astype(int)
    z, tilt = p[s], np.degrees(m["pitch"].ravel()[s])
    print(tag)
    for a, b in g.runs(z >= g.SHALLOW):
        x = z[a:b]
        if x.max() > g.DEEP and a > t[0] and b < t[-1]:
            turns = (np.diff(np.sign(np.diff(x[::10]))) != 0).sum() / ((b - a) / 600)
            print(f"  {(b - a) / 60:3.0f} min, {x.max():4.0f} m, {((t > a) & (t < b)).sum():5d} clicks listed, {turns:.1f} turns up or down in ten minutes, "
                  f"pitch near the bottom varies by {np.std(tilt[a:b][x > .8 * x.max()]):.0f} degrees")
