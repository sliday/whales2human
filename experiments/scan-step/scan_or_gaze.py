"""After both scores: a scan or a gaze? Usage: scan_or_gaze.py clall.txt S06_DIR S06_NEW_DIR

A gaze on something beside the path turns one way for as long as it lasts, and the distance changes slowly. A scan turns to and fro.
A. windows in which the nose goes on one way against windows in which it swings back. B. quick changes, from one window of 10 s to the next,
against slow ones, means of a minute.
"""
import glob
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("sideways", pathlib.Path(__file__).with_name("sideways.py"))
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
s = q.s
rng = np.random.default_rng(4)
clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}


def say(word, b):
    b = np.array(b)
    r = b[rng.integers(len(b), size=(4000, len(b)))].mean(1)
    print(f"{word}: {b.mean():+.2f} ({np.quantile(r, .025):+.2f} to {np.quantile(r, .975):+.2f}), below zero on {(b < 0).sum()} of {len(b)}", flush=True)
    return b


one, two, share, quick, slow = [], [], [], [], []
for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
    t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
    if t not in clicks or t in q.FAULTY + ("sw16_133b",):
        continue
    p, n = s.nose(f)
    az = np.degrees(np.unwrap(np.arctan2(n[:, 1], n[:, 0])))
    s.WIN = 20
    v = q.table(f, clicks[t], False)
    if v:
        w, o = v
        d = np.diff(np.r_[0, (p > 200).astype(int), 0])
        way = []
        for k, (x, y) in enumerate(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))):
            deep = np.flatnonzero(p[x:y] > .7 * p[x:y].max()) + x
            for r in w[w[:, 0] == k]:
                b = int(round(r[1] * (deep[-1] - deep[0]) + deep[0]))
                e = np.diff(az[b:b + 20])
                way.append(abs(e.sum()) / np.abs(e).sum())
        way = np.array(way)
        share.append(np.mean(way > .95))
        for keep, out in ((way > .95, one), (way < .7, two)):
            if keep.sum() >= 25:
                out.append(q.fit(w[keep], o[keep, 0], [o[keep, 2], o[keep, 3]]))
    s.WIN = 10
    v = q.table(f, clicks[t], False)
    if v:
        w, o = v
        X = [s.rest(w, c) for c in (w[:, 3], o[:, 0], o[:, 2], o[:, 3])]
        X = np.column_stack(X)
        time = np.array([np.round(a * 1e4) for a in w[:, 1]])
        same = np.flatnonzero((np.diff(w[:, 0]) == 0))
        # neighbours in the table that are neighbours in time: the place in the dive moves by one window
        step = np.diff(w[:, 1])
        near = [i for i in same if step[i] < 1.5 * np.min(step[same][w[same, 0] == w[i, 0]])]
        if len(near) >= 40:
            Y = X[np.array(near) + 1] - X[near]
            quick.append(np.linalg.lstsq(Y[:, [0, 2, 3]], Y[:, 1], rcond=None)[0][0])
        g = w[:, 0] * 1000 + np.concatenate([np.arange((w[:, 0] == k).sum()) // 6 for k in np.unique(w[:, 0])])
        Z = np.array([X[g == k].mean(0) for k in np.unique(g) if (g == k).sum() >= 4])
        if len(Z) >= 25:
            slow.append(np.linalg.lstsq(Z[:, [0, 2, 3]], Z[:, 1], rcond=None)[0][0])
print(f"windows of 20 s in which the nose goes one way only: {100 * np.mean(share):.0f}%")
say("A. nose goes one way, slope", one)
say("   nose swings back, slope", two)
say("B. quick changes, 10 s to the next 10 s", quick)
say("   slow changes, six windows together", slow)
