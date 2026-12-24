"""Figure of the result page. Usage: figure.py clall.txt S06_DIR S06_NEW_DIR OUT.png   (also Matplotlib)"""
import glob
import importlib.util
import pathlib
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

out = sys.argv.pop(4)
spec = importlib.util.spec_from_file_location("sideways", pathlib.Path(__file__).with_name("sideways.py"))
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
s = q.s
clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
D = {}
for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
    t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
    if t in clicks and t not in q.FAULTY + ("sw16_133b",) and (v := q.table(f, clicks[t], False)):
        D[t] = v
ink, soft = "#1f2328", "#59636e"
fig, ax = plt.subplots(1, 2, figsize=(9.4, 4.7), dpi=160, sharey=True)
edges = np.array([-.3, -.16, -.1, -.06, -.03, 0, .03, .06, .1, .16, .3])
for a, j, c, title in ((ax[0], 0, "#2a78d6", "Sideways"), (ax[1], 1, "#eb6834", "Up and down")):
    line = []
    for w, o in D.values():
        x = s.rest(w, w[:, 3])
        M = np.column_stack([s.rest(w, o[:, 2]), s.rest(w, o[:, 3])])
        y = s.rest(w, o[:, j])
        y = y - M @ np.linalg.lstsq(M, y, rcond=None)[0]
        k = np.digitize(x, edges) - 1
        line.append([y[k == i].mean() if (k == i).sum() >= 4 else np.nan for i in range(len(edges) - 1)])
    line = np.array(line)
    mid = 100 * (np.exp((edges[:-1] + edges[1:]) / 2) - 1)
    m = np.nanmean(line, 0)
    e = np.nanstd(line, 0, ddof=1) / np.sqrt(np.isfinite(line).sum(0))
    g = np.linspace(-.25, .25, 50)
    a.plot(100 * (np.exp(g) - 1), 100 * (np.exp(-g) - 1), color=soft, lw=1.4, ls=(0, (4, 3)))
    a.axhline(0, color=soft, lw=.8)
    a.errorbar(mid, 100 * (np.exp(m) - 1), yerr=100 * e, fmt="o", ms=6, color=c, mec="white", mew=.8, elinewidth=1.4)
    a.set_title(title, loc="left", fontsize=11, color=ink)
    a.set_xlabel("Gap between clicks against the usual, %", color=ink, fontsize=9)
    for k in ("top", "right"):
        a.spines[k].set_visible(False)
ax[0].text(-21, 33, "even step", color=soft, fontsize=9)
ax[0].set_ylabel("Turning of the nose against the usual, %", color=ink, fontsize=9)
ax[0].set_ylim(-45, 45)
fig.suptitle("Fewer clicks, slower turning: sideways the step from click to click stays the same", x=.01, ha="left", fontsize=12, fontweight="bold", color=ink)
fig.text(.01, .012, "Means of 20 tags with standard errors, windows of 20 s in the search phase. Usual means for the same dive, depth and tilt of the body.", color=soft, fontsize=8)
fig.subplots_adjust(left=.08, right=.99, bottom=.19, top=.85, wspace=.06)
fig.savefig(out)
