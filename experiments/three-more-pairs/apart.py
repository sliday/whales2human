"""Can silence and climb be told apart on the paired Dominica tags? Added on 24 December, after the score. apart.py clall.txt S06
A silence starts at a listed click at 250 m or deeper. Has the whale risen by the time the silence is known?"""
import sys

import numpy as np
from scipy.io import loadmat

# seconds after which the tag was off the whale (#1953), None: worn to the end of the record
OFF = {"sw14_106a": 30625,
       "sw14_106b": 32120,
       "sw14_114a": 27988,
       "sw14_114b": 23360,
       "sw14_119a": 33440,
       "sw14_119b": 31580,
       "sw15_061b": 26800,
       "sw15_061c": 21860,
       "sw15_078a": 35570,
       "sw15_078b": None,
       "sw15_078c": None,
       "sw15_090a": None,
       "sw15_090b": 32480,
       "sw15_091a": 31520,
       "sw15_091b": 29540,
       "sw15_100a": 20510,
       "sw15_100b": 33920}


def silences(path, folder):
    clicks = {t: [] for t in OFF}
    for line in open(path):
        q = line.split()
        if len(q) == 4 and (t := q[2][1:-1]) in clicks:
            clicks[t].append(float(q[1]))
    for t, c in clicks.items():
        m = loadmat(f"{folder}/{t}prh10.mat", variable_names=["p", "fs"])
        p, fs = np.ravel(m["p"]).astype(float), float(np.ravel(m["fs"])[0])
        off = min(OFF[t] or np.inf, len(p) / fs)
        c = np.unique(c)
        c = c[c <= off]
        for a, b in zip(c, np.r_[c[1:], off]):
            if b - a >= 30 and p[int(a * fs)] >= 250:
                yield t, b - a, p[int(a * fs):int(b * fs)], fs


S = list(silences(*sys.argv[1:3]))
print(f"{len(OFF)} tags on eight dates. Silent for at least, from 250 m or deeper, of them not risen by more than 10, 30 and 100 m when that is known (tags)")
for lo in (30, 60, 120, 240, 480):
    s = [(t, p[0] - p[:int(lo * fs) + 1].min()) for t, d, p, fs in S if d >= lo]
    print(f"  {lo:3d} s: {len(s):3d}, " + ", ".join(f"{sum(r <= up for _, r in s)} ({len({t for t, r in s if r <= up})})" for up in (10, 30, 100)))
