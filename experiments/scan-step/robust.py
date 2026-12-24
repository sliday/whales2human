"""After both scores: other windows, other smoothing, other parts of the dive, size of the step. Usage: robust.py clall.txt S06_DIR S06_NEW_DIR"""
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
s, butter = q.s, q.s.sg.butter
clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
files = {t: f for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")) if (t := re.search(r"(sw\d\d_\d+[a-z])", f)[1]) in clicks and t not in q.FAULTY + ("sw16_133b",)}
rng = np.random.default_rng(2)


def run(word, win=20, cut=.08, keep=None):
    s.WIN = win
    s.sg.butter = lambda n, f, **k: butter(n, cut if f == .08 else f, **k)
    D = {t: v for t, f in files.items() if (v := q.table(f, clicks[t], False))}
    out = []
    for j in (0, 1):
        b = []
        for w, o in D.values():
            k = np.ones(len(w), bool) if keep is None else keep(w)
            if k.sum() >= 30:
                b.append(q.fit(w[k], o[k, j], [o[k, 2], o[k, 3]]))
        b = np.array(b)
        r = b[rng.integers(len(b), size=(4000, len(b)))].mean(1)
        out.append(f"{b.mean():+.2f} ({np.quantile(r, .025):+.2f} to {np.quantile(r, .975):+.2f}), below zero on {(b < 0).sum()} of {len(b)}")
    print(f"{word}: sideways {out[0]}; up and down {out[1]}", flush=True)
    return D


D = run("as scored")
step = {t: np.exp(np.median(o[:, 0] + w[:, 3])) for t, (w, o) in D.items()}
print("   median turn sideways from click to click, degrees: " + ", ".join(f"{t[2:]} {v:.2f}" for t, v in step.items()))
g, r = (np.array([np.median(v) for v in c]) for c in ([w[:, 3] for w, _ in D.values()], [o[:, 0] for _, o in D.values()]))
print(f"   between tags: turning on the gap r {np.corrcoef(g, r)[0, 1]:+.2f}")
lo, hi = [], []
for w, o in D.values():
    x = s.rest(w, w[:, 3])
    lo.append(np.exp(np.median(o[x < np.quantile(x, .33), 0]))), hi.append(np.exp(np.median(o[x > np.quantile(x, .67), 0])))
print(f"   third with the shortest gaps {np.mean(lo):.2f} degrees a second, third with the longest {np.mean(hi):.2f}")
for win in (10, 40):
    run(f"windows of {win} s", win=win)
for cut in (.04, .15):
    run(f"nose smoothed below {cut} Hz", cut=cut)
run("first half of the bottom part", keep=lambda w: w[:, 1] < .5)
run("second half", keep=lambda w: w[:, 1] >= .5)
