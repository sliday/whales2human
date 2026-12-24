"""After the score: is it excitement? Usage: attack.py clall.txt S06_DIR S06_NEW_DIR

In the same windows: the rate of roll and the strokes, which move the beam nowhere. Turning with those taken out. Turning left, right, up and
down. Windows far from a buzz. Gap and turning a window apart.
"""
import glob
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(3)
clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
D = {}
for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
    t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
    if t not in clicks or t in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):
        continue
    p, nose = s.nose(f)
    w = s.windows(p, nose, clicks[t])
    if len(w) < 40:
        continue
    m = scipy.io.loadmat(f, variable_names=["Aw", "p", "fs"])
    fs = float(m["fs"].squeeze())
    a = np.nan_to_num(m["Aw"].astype(float))
    lo = sg.sosfiltfilt(sg.butter(2, .08, fs=fs, output="sos"), a, axis=0)
    i = (np.arange(len(p)) * fs).astype(int)
    r = np.unwrap(np.arctan2(lo[:, 1], lo[:, 2]))[i]
    roll = np.abs(np.degrees(np.diff(r)))
    beat = sg.sosfiltfilt(sg.butter(2, [.1, .6], "band", fs=fs, output="sos"), a, axis=0)
    beat = np.sqrt((beat ** 2).sum(1))[i]
    climb = np.degrees(np.arcsin(np.clip(nose[:, 2] / np.maximum(np.linalg.norm(nose, axis=1), 1e-9), -1, 1)))
    head = np.unwrap(np.arctan2(nose[:, 1], nose[:, 0]))
    # start of each window again, in the order of windows()
    d = np.diff(np.r_[0, (p > 200).astype(int), 0])
    odd = clicks[t][:-1][(np.diff(clicks[t]) < .25)]
    extra = []
    for n, (x, y) in enumerate(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))):
        deep = np.flatnonzero(p[x:y] > .7 * p[x:y].max()) + x
        for q in w[w[:, 0] == n]:
            b = int(round(q[1] * (deep[-1] - deep[0]) + deep[0]))
            k = slice(b, b + s.WIN)
            far = np.min(np.abs(odd - b - s.WIN / 2)) if len(odd) else 1e9
            near0 = lambda v: np.log(np.maximum(v, 1e-3))
            extra.append((near0(roll[k].mean()), near0(beat[k].mean()), near0(np.abs(np.diff(climb[k])).mean()), near0(np.degrees(np.abs(np.diff(head[k])).mean())), far, near0(np.degrees(np.arccos(np.clip(nose[b] @ nose[b + s.WIN - 1] / np.linalg.norm(nose[b]) / np.linalg.norm(nose[b + s.WIN - 1]), -1, 1)))), b))
    D[t] = w, np.array(extra)


def say(word, slopes):
    b = np.array(slopes)
    z = (rng.choice([-1, 1], (40000, len(b))) * b).mean(1)
    k = b[rng.integers(len(b), size=(4000, len(b)))].mean(1)
    print(f"{word}: {b.mean():+.2f} (95% {np.quantile(k, .025):+.2f} to {np.quantile(k, .975):+.2f}), below zero on {(b < 0).sum()} of {len(b)}, one-sided p {np.mean(z <= b.mean()):.4f}")


def two(w, y, others):
    """slope of y on the gap with other columns taken out too"""
    x, y = s.rest(w, w[:, 3]), s.rest(w, y)
    M = np.column_stack([x] + [s.rest(w, o) for o in others])
    return np.linalg.lstsq(M, y, rcond=None)[0][0]


say("turning on the gap, as scored", [s.slope(w) for w, _ in D.values()])
say("rate of roll on the gap", [s.slope(w, e[:, 0]) for w, e in D.values()])
say("size of the strokes on the gap", [s.slope(w, e[:, 1]) for w, e in D.values()])
say("turning, roll taken out", [two(w, w[:, 4], [e[:, 0]]) for w, e in D.values()])
say("turning, roll and strokes taken out", [two(w, w[:, 4], [e[:, 0], e[:, 1]]) for w, e in D.values()])
say("roll, turning taken out", [two(w, e[:, 0], [w[:, 4]]) for w, e in D.values()])
say("up and down only", [s.slope(w, e[:, 2]) for w, e in D.values()])
say("left and right only", [s.slope(w, e[:, 3]) for w, e in D.values()])
say("net turn from the first to the last second", [s.slope(w, e[:, 5]) for w, e in D.values()])
for far in (60, 120):
    say(f"windows more than {far} s from a buzz", [s.slope(w[e[:, 4] > far]) for w, e in D.values() if (e[:, 4] > far).sum() >= 30])
for lag in (-40, -20, 20, 40):
    o = []
    for w, e in D.values():
        at = {(int(q[0]), int(b)): i for i, (q, b) in enumerate(zip(w, e[:, 6]))}
        k = [(i, at[n, b + lag]) for (n, b), i in at.items() if (n, b + lag) in at]
        if len(k) >= 40:
            i, j = np.array(k).T
            o.append(np.polyfit(s.rest(w, w[:, 3])[i], s.rest(w, w[:, 4])[j], 1)[0])
    say(f"gap now, turning {abs(lag)} s {'later' if lag > 0 else 'earlier'}", o)
