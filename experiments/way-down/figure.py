"""Figure of the result page. Usage: figure.py S19A.csv S06_DIR S06_NEW_DIR OUT.png   (also Matplotlib)"""
import importlib.util
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

out = sys.argv.pop(4)
spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
R, _ = s.load()
rng = np.random.default_rng(2)
ink, soft = "#1f2328", "#59636e"
fig, ax = plt.subplots(1, 2, figsize=(9.4, 4.9), dpi=160, sharey=True, sharex=True)
for a, k, c in ((ax[0], "5R1", "#2a78d6"), (ax[1], "1+1+3", "#eb6834")):
    v = [r for r in R if r[2] == k]
    a.axvline(0, color=soft, lw=.8)
    a.plot([r[5] + rng.normal(0, .02) for r in v], [r[3] for r in v], "o", ms=5, mfc=c, mec="white", mew=.5, alpha=.6)
    a.set_title(f"{k}, {len(v)} calls of {len({r[1] for r in v})} whales", loc="left", fontsize=11, color=ink)
    a.set_xlabel("Vertical speed of the caller, m/s (down is plus)", color=ink, fontsize=9)
    a.text(-2.35, -9, "going up", color=soft, fontsize=9)
    a.text(2.35, -9, "going down", color=soft, fontsize=9, ha="right")
    for e in ("top", "right"):
        a.spines[e].set_visible(False)
ax[0].set(xlim=(-2.4, 2.4), ylim=(300, -20))
ax[0].set_ylabel("Depth, m", color=ink, fontsize=9)
fig.suptitle("One type of call belongs to the way down", x=.01, ha="left", fontsize=13, fontweight="bold", color=ink)
fig.text(.01, .012, "Tag wearers off Dominica, 2014 to 2016. Speed over 20 s around the call. A few calls lie deeper than 300 m.", color=soft, fontsize=8)
fig.subplots_adjust(left=.075, right=.99, bottom=.17, top=.86, wspace=.06)
fig.savefig(out)
