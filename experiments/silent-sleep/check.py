"""Second program, no shared code: rests from the raw axes, chance from whole talks dealt anew. Usage: python3 -I check.py S19A.csv S06_DIR

Rest: for each minute the nose axis steeper than 45 degrees in the mean, the depth between 2 and 40 m all along, and little stroking (spread of
the back axis between .08 and .6 Hz under 40 thousandths of g). Runs of 5 minutes or more. A talk is a run of calls without a silence of 60 s.
Each talk is put at a random minute of the shallow time of its tag, with its own length and all of it in shallow time, 5,000 times.
"""
import collections
import csv
import glob
import sys

import numpy as np
import scipy.io
import scipy.signal as sg
from scipy.stats import chi2

rng = np.random.default_rng(7)
calls = collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    calls[r["Tag"][2:]].append(float(r["TsTo"]))
OFF = {"106a": 30598, "106b": 32117, "114a": 27988, "114b": 23339, "119a": 33363, "119b": 31572, "061b": 26738, "078a": 35538, "078c": 36143, "085a": 34153, "090a": 36851, "090b": 32423, "091a": 31504, "091b": 29500, "097a": 23060, "100a": 20510, "100b": 33917, "103a": 22118, "115b": 2908, "133a": 22222, "133b": 16260, "134a": 13194}
logs = []
for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat")):
    k = f.split("_")[-1][:4]
    if k not in calls:
        continue
    m = scipy.io.loadmat(f, variable_names=["p", "Aw", "fs"])
    fs, z, A = float(m["fs"].squeeze()), np.nan_to_num(m["p"].ravel()), np.nan_to_num(m["Aw"])
    n = int(min(len(z) / fs, OFF.get(k, 1e9)) // 60)
    w = int(60 * fs)
    sway = sg.sosfiltfilt(sg.butter(2, [.08, .6], "band", fs=fs, output="sos"), A[:, 2])
    row = [(z[i * w:(i + 1) * w], A[i * w:(i + 1) * w], sway[i * w:(i + 1) * w]) for i in range(n)]
    wet = np.array([(d.min() > 0) and np.median(d) > 2 and d.max() < 40 for d, _, _ in row])
    calm = np.array([w0 and abs(np.median(a[:, 0]) / np.linalg.norm(np.median(a, 0))) > .7 and s.std() < .04 for w0, (d, a, s) in zip(wet, row)])
    e = np.flatnonzero(np.diff(np.r_[0, calm.astype(int), 0]))
    rest = np.zeros(n, bool)
    for a, b in zip(e[::2], e[1::2]):
        if b - a >= 5:
            rest[a:b] = True
    t = np.sort([x for x in calls[k] if x < n * 60])
    if rest.sum() < 15 or len(t) < 48:
        continue
    talk = np.split(t, np.flatnonzero(np.diff(t) > 60) + 1)
    talk = [x for x in talk if wet[int(x[0] // 60)]]
    hit = sum(rest[min(n - 1, int(y // 60))] for x in talk for y in x)
    where = np.flatnonzero(wet)
    null = []
    # minutes in which the whole talk stays in shallow water, for each talk by its own length
    fit = [np.array([g for g in where if g + int((x[-1] - x[0]) // 60) < n and wet[g:g + int((x[-1] - x[0]) // 60) + 1].all()]) for x in talk]
    if not all(map(len, fit)):
        continue
    for _ in range(5000):
        null.append(sum(rest[int(g + (y - x[0]) // 60)] for h, x in zip(fit, talk) for g in [rng.choice(h)] for y in x))
    p = np.mean(np.array(null) == 0)
    logs.append((k[:3], p))
    print(f"{k}: rest {rest.sum()} of {wet.sum()} shallow minutes, talks {len(talk)} with {sum(map(len, talk))} calls, calls in rest {hit}, no talk touches a rest in {100 * p:.2f}% of 5,000 deals")
day = {}
for k, p in logs:
    day[k] = max(day.get(k, 0), p)
v = np.array(list(day.values()))
print(f"{len(day)} dates, the weaker tag of a pair, together by Fisher's method p {chi2.sf(-2 * np.log(v).sum(), 2 * len(v)):.1e}")
