"""Figure of the result page. Usage: figure.py DIR case_study_2_data.csv case_study_1_data.csv OUT.png   (also Matplotlib)"""
import contextlib
import io
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

out = sys.argv.pop(4)
g = {"__file__": str(pathlib.Path(__file__).with_name("attack.py")), "__name__": "attack"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(pathlib.Path(g["__file__"]).read_text().split("p1 = lambda")[0], g)
ink, soft = "#1f2328", "#59636e"
bands = ((5, 30), (30, 60), (60, 100), (100, 400))
fig, ax = plt.subplots(1, 2, figsize=(9.6, 4.6), dpi=160, sharey=True)
rng = np.random.default_rng(3)
for a, data, c, title in zip(ax, (g["old"], g["new"]), ("#2a78d6", "#1f8a5b"), ("2009 to 2014, where it was found", "2020, other years, tags and team")):
    a.axvline(50, color=soft, lw=1)
    for i, (lo, hi) in enumerate(bands):
        x = []
        for w in data.values():
            k = (w[:, 1] > lo) & (w[:, 1] <= hi) & (np.abs(w[:, 2]) > 45) & (np.abs(w[:, 2]) < 135)
            if k.sum() >= 10:
                x.append(100 * np.mean(w[k, 2] > 0))
        a.plot(x, i + rng.uniform(-.13, .13, len(x)), "o", ms=6, mfc=c, mec="white", mew=.8, alpha=.55)
        a.plot([np.mean(x)] * 2, [i - .3, i + .3], color=ink, lw=2.6, solid_capstyle="round")
        a.text(103, i, f"{np.mean(x):.0f}%", va="center", color=ink, fontsize=10, fontweight="bold")
    a.set(xlim=(-4, 118), ylim=(3.6, -.6), xticks=[0, 25, 50, 75, 100])
    a.set_title(title, loc="left", fontsize=10, color=ink)
    a.set_xlabel("Time on the right side, % of all time on a side", color=ink, fontsize=9)
    for e in ("top", "right", "left"):
        a.spines[e].set_visible(False)
    a.tick_params(axis="y", length=0)
ax[0].set_yticks(range(4), [f"{lo} to {hi} m" if hi < 400 else "below 100 m" for lo, hi in bands], color=ink)
fig.suptitle("The deeper, the more on the right: resident killer whales on a side", x=.01, ha="left", fontsize=12.5, fontweight="bold", color=ink)
fig.text(.01, .012, "A dot is a whale, bars are means. On a side: rolled 45 to 135 degrees, dives deeper than 30 m.", color=soft, fontsize=8)
fig.subplots_adjust(left=.1, right=.99, bottom=.19, top=.84, wspace=.06)
fig.savefig(out)
