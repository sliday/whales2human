"""After the score: is it the prey? Usage: attack.py clall.txt S06_DIR S06_NEW_DIR"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(3)
clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}

# the seconds of each window are not kept by load(), so they are found again here
import glob
import re

import scipy.io

D, T = s.load(), {}
for f in glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat"):
    t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
    if t not in D:
        continue
    m = scipy.io.loadmat(f, variable_names=["p", "fs"])
    fs = float(m["fs"].squeeze())
    p = np.nan_to_num(m["p"].ravel())
    p = p[(np.arange(int(len(p) / fs)) * fs).astype(int)]
    d = np.diff(np.r_[0, (p > 200).astype(int), 0])
    w, at = D[t], np.zeros(len(D[t]))
    for n, (x, y) in enumerate(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))):
        deep = np.flatnonzero(p[x:y] > .7 * p[x:y].max()) + x
        k = w[:, 0] == n
        at[k] = w[k, 1] * (deep[-1] - deep[0]) + deep[0]
    c = clicks[t]
    b = c[:-1][np.diff(c) < .25]
    i = np.searchsorted(b, at)
    before = np.where(i > 0, at - b[np.clip(i - 1, 0, None)], 1e9)
    after = np.where(i < len(b), b[np.clip(i, None, len(b) - 1)] - at - s.WIN, 1e9)
    T[t] = at, before, after


def say(word, b):
    b = np.array(b)
    z = (rng.choice([-1, 1], (40000, len(b))) * b).mean(1)
    k = b[rng.integers(len(b), size=(4000, len(b)))].mean(1)
    print(f"{word}: gap back up against belly up {200 * b.mean():+.1f}% ({200 * np.quantile(k, .025):+.1f} to {200 * np.quantile(k, .975):+.1f}), plus on {(b > 0).sum()} of {len(b)}, two-sided p {np.mean(np.abs(z) >= abs(b.mean())):.4f}", flush=True)


say("as scored", [s.fit(w)[0] for w in D.values()])
for lo in (40, 60, 90, 120):
    say(f"more than {lo} s from any buzz", [s.fit(w[k])[0] for t, w in D.items() if (k := np.minimum(T[t][1], T[t][2]) > lo).sum() >= 50])
say("no buzz comes within 60 s", [s.fit(w[k])[0] for t, w in D.items() if (k := T[t][2] >= 60).sum() >= 50])


def near(w, t):
    """time to the last and the next buzz taken out as well"""
    c = lambda v: v - np.bincount(w[:, 0].astype(int), v)[w[:, 0].astype(int)] / np.bincount(w[:, 0].astype(int))[w[:, 0].astype(int)]
    e = [np.log(np.minimum(x, 600)) for x in T[t][1:]]
    X = np.column_stack([c(v) for v in (w[:, 4], w[:, 5], w[:, 2], w[:, 1], w[:, 1] ** 2, w[:, 3], w[:, 3] ** 2, *e, e[0] ** 2, e[1] ** 2)])
    return np.linalg.lstsq(X, c(w[:, 6]), rcond=None)[0][0]


say("time from and to a buzz taken out", [near(w, t) for t, w in D.items()])
print("share of windows belly up by the time to the next buzz: " + ", ".join(f"{a} to {b} s {100 * np.mean([(D[t][(T[t][2] >= a) & (T[t][2] < b), 4] < 0).mean() for t in D if ((T[t][2] >= a) & (T[t][2] < b)).sum() > 10]):.0f}%" for a, b in ((20, 40), (40, 80), (80, 160), (160, 1e8))))
g = np.concatenate([w[:, 4] for w in D.values()])
y = np.concatenate([s_ - s_.mean() for w in D.values() for s_ in [w[:, 6] - np.bincount(w[:, 0].astype(int), w[:, 6])[w[:, 0].astype(int)] / np.bincount(w[:, 0].astype(int))[w[:, 0].astype(int)]]])
print("gap against the mean of the dive by how far the back points up: " + ", ".join(f"{a:+.1f} to {a + .4:+.1f} {100 * y[(g >= a) & (g < a + .4)].mean():+.1f}%" for a in (-1, -.6, -.2, .2, .6)))
