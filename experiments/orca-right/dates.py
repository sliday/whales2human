"""After the scores: the share on the right side with dates as units. Usage: dates.py ORCA_DIR case_study_2_data.csv case_study_1_data.csv

Whales tagged on one day may have hunted side by side. Older tags carry the day in their name, the whales of 2020 in the times of their dives.
"""
import collections
import csv
import datetime
import glob
import importlib.util
import itertools
import pathlib
import re
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def say(word, share, day):
    d = collections.defaultdict(list)
    for w, v in share.items():
        d[day[w]].append(v)
    m = np.array([np.mean(v) for v in d.values()])
    f = np.array(list(itertools.product((1, -1), repeat=len(m)))) @ (m - .5)
    r = np.random.default_rng(1)
    b = m[r.integers(len(m), size=(10000, len(m)))].mean(1)
    print(f"{word}: {len(share)} whales on {len(m)} dates, right side {100 * m.mean():.0f}% (95% over dates {100 * np.quantile(b, .025):.0f} to {100 * np.quantile(b, .975):.0f}), over half on {(m > .5).sum()}, exact one-sided p {np.mean(f >= (m - .5).sum() - 1e-12):.4f}")


old, day = {}, {}
for f in sorted(glob.glob(sys.argv[1] + "/oo*.npz")):
    t = re.search(r"oo(\d\d_\d+[a-z])", f)[1]
    if t == "11_224b":  # turned front to back
        continue
    m = np.load(f)
    z, r = m["p"].astype(float), np.degrees(m["roll"].astype(float))
    a = np.nan_to_num(m["Aw"].astype(float))
    j = np.r_[0, np.linalg.norm(np.diff(a, axis=0), axis=1)]
    n = len(z) // 10 * 10
    k = j[:n].reshape(-1, 10).argmax(1) + np.arange(0, n, 10)  # the roll at the peak of jerk in each 2 s, as in the tables of 2020
    w = (z[k] > 30) & (np.abs(r[k]) > 45) & (np.abs(r[k]) < 135)
    if w.sum() >= 20:
        old[t], day[t] = np.mean(r[k][w] < 0), t[:-1]
say("2009 to 2014, windows below 30 m", old, day)
rows = s.load(*sys.argv[2:4])
new = {w: v for w, (v, _) in s.shares(rows).items()}
first = {}
for x in csv.DictReader(open(sys.argv[3])):
    w = x["ID"].rstrip("ab")
    first.setdefault(w, set()).add(x["stime"][:10])
print("   days of the whales of 2020: " + ", ".join(f"{w} {'/'.join(sorted(first[w]))}" for w in new))
say("2020", new, {w: min(first[w]) for w in new})
