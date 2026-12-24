"""After the score, asked for in review: vote 1 split by roll. Usage: python3 -I bands.py S06_DIR S06_NEW_DIR

For each band of |roll| the share of the turning that goes toward back or belly. Then both parts on their own, in degrees a second,
since the share alone does not say which of the two changes. Whales with 120 s in the band.
"""
import glob
import importlib.util
import pathlib
import re
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
D = {}
for f in sorted(glob.glob(sys.argv[1] + "/sw*prh*.mat") + glob.glob(sys.argv[2] + "/sw*prh*.mat")):
    t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
    if t in s.FAULTY:
        continue
    m = scipy.io.loadmat(f, variable_names=["Aw", "Mw", "p", "fs"])
    fs = float(m["fs"].squeeze())
    E = s.axes(m["Aw"], m["Mw"], fs)
    w = s.parts(E, np.nan_to_num(m["p"].ravel())[(np.arange(len(E)) * fs).astype(int)])
    if len(w) >= 1800:
        D[t] = w[np.abs(w[:, 5]) < 2]
n = sum(map(len, D.values()))
for lo, hi in ((0, 30), (30, 60), (60, 120), (120, 150), (150, 181)):
    share, dv, lat, time = {}, {}, {}, 0
    for t, w in D.items():
        k = w[(np.abs(w[:, 0]) >= lo) & (np.abs(w[:, 0]) < hi)]
        time += len(k)
        if len(k) >= 120:
            a, b = np.abs(k[:, 1:3]).mean(0)
            share[t], dv[t], lat[t] = a / (a + b) - .5, a, b
    v = np.array(list(share.values()))
    d = s.by_date(share)
    g = lambda x: np.exp(np.mean(np.log(list(x.values()))))
    print(f"roll {lo:3} to {min(hi, 180):3}: {100 * time / n:.0f}% of the time | toward back or belly {50 + 100 * v.mean():.1f}%, above half on {(v > 0).sum()} of {len(v)} tags, one-sided p over dates {s.flips(d):.5f} | toward back or belly {g(dv):.2f}, toward a flank {g(lat):.2f} degrees a second")
