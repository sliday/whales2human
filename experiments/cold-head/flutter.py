"""Can the shaking of the tag tell the wearer's own codas from those of others? Looked at after review.

Usage: python3 -I experiments/cold-head/flutter.py S19A.csv S06_DIR
T-71 proposed the flutter that a whale's own click makes on its tag as a check of the caller label.
Three measures of shaking during a coda against the seconds around it. AUC 0.5 is a coin, 1 is perfect.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.stats

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
d = pd.read_csv(sys.argv[1])
d = d[d.Tag != "sw133b"]
double = set(s.disputed(d[d.Focal == 1]))
gaps = dict(zip(d.index, d[[f"ICI{k}" for k in range(1, 41)]].fillna(0).values))
names, rows = ["steps", "sharp steps", "sharp steps at the clicks"], []
for tag, g in d.groupby("Tag"):
    m = scipy.io.loadmat(next(pathlib.Path(sys.argv[2]).glob(f"sw??_{tag[2:]}prh*.mat")), variable_names=["A", "fs"])
    fs, a = float(m["fs"].squeeze()), np.nan_to_num(m["A"])
    step = np.r_[0, np.linalg.norm(np.diff(a, axis=0), axis=1)]
    sharp = np.r_[0, np.abs(a[1:-1] - (a[:-2] + a[2:]) / 2).sum(1), 0]
    out = []
    for i, start, length, own in zip(g.index, g.TsTo, g.Duration, g.Focal):
        b, e = int(start * fs), int((start + length) * fs) + 1
        if i in double or b < 3 * fs or e + 3 * fs >= len(a):
            continue
        around = np.r_[int(b - 2.5 * fs):int(b - .3 * fs), int(e + .3 * fs):int(e + 2.5 * fs)]
        clicks = np.unique(np.round((start + np.r_[0, np.cumsum(gaps[i][gaps[i] > 0])]) * fs).astype(int))
        out.append((own, *(np.log(v[k].mean() / np.median(v[around])) for v, k in ((step, slice(b, e + 1)), (sharp, slice(b, e + 1)), (sharp, clicks)))))
    v = np.array(out)
    mine, other = v[v[:, 0] == 1, 1:], v[v[:, 0] == 0, 1:]
    if min(len(mine), len(other)) >= 15:
        rows.append((tag, len(mine), len(other), *(scipy.stats.mannwhitneyu(mine[:, k], other[:, k])[0] / len(mine) / len(other) for k in range(3))))
t = pd.DataFrame(rows, columns=["tag", "own", "others", *names])
print(t.round(3).to_string(index=False))
print("mean over tags:", ", ".join(f"{n} {t[n].mean():.2f}" for n in names), f"| tags above 0.7: {int((t[names] > .7).any(axis=1).sum())} of {len(t)}")
