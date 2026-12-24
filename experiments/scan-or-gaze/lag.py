"""After the score: how quick is the tie of turning and clicks, and does one of them lead? Usage: lag.py clall_dominica.txt S06_DIR S06_NEW_DIR

Second by second at the bottom of dives, both smoothed over 5 s and the running mean of 2 minutes taken away, so slow changes of state are out.
"""
import glob
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).parents[1] / "scan-step" / "score.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(1)
LAGS = np.arange(-40, 41, 5)
clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
mean = lambda x, w: np.convolve(x, np.ones(w) / w, "same")
R = {}
for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
    t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
    if t not in clicks or t in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):
        continue
    p, v = s.nose(f)
    v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
    tilt = np.arcsin(np.clip(v[:, 2], -1, 1))
    turn = np.degrees(np.abs(np.angle(np.exp(1j * np.diff(np.arctan2(v[:, 1], v[:, 0])))))) * np.cos((tilt[1:] + tilt[:-1]) / 2)
    c = clicks[t]
    g = np.diff(c)
    ok = (g > .25) & (g < 4)
    gap = np.interp(np.arange(len(turn)), c[:-1][ok], np.log(g[ok]))
    bad = np.zeros(len(turn), bool)
    for a, b in zip(c[:-1][~ok], c[1:][~ok]):
        bad[max(0, int(a) - 10):int(b) + 10] = True
    a, b = mean(np.log(turn + .05), 5), mean(gap, 5)
    a, b = a - mean(a, 121), b - mean(b, 121)
    d, rows = np.diff(np.r_[0, (p > 200).astype(int), 0]), []
    for x, y in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        k = np.flatnonzero(p[x:y] > .7 * p[x:y].max()) + x
        if len(k) >= 600:
            i = np.arange(k[0] + 45, min(k[-1], len(turn)) - 45)
            r = []
            for q in LAGS:
                j = i[~bad[i] & ~bad[i + q]]
                r.append(np.corrcoef(a[j + q], b[j])[0, 1] if len(j) > 200 else np.nan)
            rows.append(r)
    if rows and np.isfinite(rows).any():
        R[t] = np.nanmean(rows, 0)
o = np.array(list(R.values()))
day = {}
for i, t in enumerate(R):
    day.setdefault(t[:-1], []).append(i)
day = list(day.values())


def band(x):
    k = [x[np.concatenate([day[i] for i in rng.integers(len(day), size=len(day))])].mean() for _ in range(4000)]
    return f"{x.mean():+.3f} (95% over dates {np.quantile(k, .025):+.3f} to {np.quantile(k, .975):+.3f}), below zero on {(x < 0).sum()} of {len(x)} tags"


print(f"{len(o)} tags on {len(day)} dates. Correlation of the gap now with the turning so many seconds later (minus: earlier): " + ", ".join(f"{q:+d} {m:+.3f}" for q, m in zip(LAGS, o.mean(0))))
print("same moment: " + band(o[:, LAGS == 0][:, 0]))
print("5 to 15 s earlier less 5 to 15 s later: " + band(o[:, (LAGS < 0) & (LAGS > -20)].mean(1) - o[:, (LAGS > 0) & (LAGS < 20)].mean(1)))
