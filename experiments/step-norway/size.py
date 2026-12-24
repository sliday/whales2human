"""After the scores: is the step of the same size in both seas? Usage: size.py S299R_Supplement_data.csv clall_dominica.txt S06_DIR S06_NEW_DIR      (also SciPy)

Coarse step: the turn between two moments some 50 s apart, times the gap, over the time between. It is smaller than the true step, since turns to
and fro cancel. Both seas are measured in the same way: usual clicks, bottom of the dive, pitch within 60 degrees.
"""
import glob
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd

args = sys.argv[:]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


here = pathlib.Path(__file__)
n = module("norway", here.with_name("score.py"))
raw = pd.read_csv(args[1], low_memory=False)
N = {}
for t, r in n.load().items():
    q = raw[raw.ind == t].sort_values("sfromtot")
    d = np.cumsum(np.r_[0, np.diff(q.sfromtot) - q.duration.values[:-1] > 300])
    top = q.groupby(d).depth_last.max()
    N[t] = r[r[:, 4] * 1000 > .7 * top.loc[r[:, 0]].values]
norway = {t: (np.median(np.exp(r[:, 2])), np.median((np.exp(r[:, 3]) - 3) / np.exp(r[:, 1])), np.median((np.exp(r[:, 3]) - 3) / np.exp(r[:, 1] - r[:, 2])), len(r)) for t, r in N.items() if len(r) >= 25}
s = module("dominica", here.parents[1] / "scan-step" / "score.py")
clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(args[2], sep=" ").groupby("tag")}
dominica, T = {}, 50
for f in sorted(glob.glob(args[3] + "/sw*prh*.mat") + glob.glob(args[4] + "/sw*prh*.mat")):
    t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
    if t not in clicks or t in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):
        continue
    p, v = s.nose(f)
    v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
    h, q, c = np.arctan2(v[:, 1], v[:, 0]), np.arcsin(np.clip(v[:, 2], -1, 1)), clicks[t]
    odd = c[:-1][(np.diff(c) < .25) | (np.diff(c) > 4)]
    d, rows = np.diff(np.r_[0, (p > 200).astype(int), 0]), []
    for x, y in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        deep = np.flatnonzero(p[x:y] > .7 * p[x:y].max()) + x
        for b in range(deep[0], deep[-1] - T, T):
            i = slice(np.searchsorted(c, b), np.searchsorted(c, b + T))
            if np.searchsorted(odd, b) == np.searchsorted(odd, b + T) and i.stop - i.start >= 8 and max(abs(q[b]), abs(q[b + T])) < np.pi / 3:
                g = np.median(np.diff(c[i]))
                w = np.degrees(abs(np.angle(np.exp(1j * (h[b + T] - h[b]))))) * np.cos((q[b] + q[b + T]) / 2) / T
                rows.append((g, w, g * w))
    if len(rows) >= 25:
        dominica[t] = (*np.median(rows, 0), len(rows))
rng = np.random.default_rng(1)
for word, o in (("Norway, males", norway), ("Dominica, females and young", dominica)):
    a = np.array(list(o.values()))
    k = lambda j: "{:.2f} ({:.2f} to {:.2f})".format(np.exp(np.log(a[:, j]).mean()), *np.quantile([np.exp(np.log(a[rng.integers(len(a), size=len(a)), j]).mean()) for _ in range(4000)], [.025, .975]))
    print(f"{word}: {len(a)} tags, {int(a[:, 3].sum())} moments; gap {k(0)} s, turning {k(1)} degrees a second, coarse step {k(2)} degrees a click")
    print("   " + ", ".join(f"{t[2:]} {v[2]:.2f}" for t, v in o.items()))
