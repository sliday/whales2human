"""python3 figure.py held-out.csv pacific-pace.png        pace against pulse spacing, one panel for whales with little and one with much company"""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import score as Q

INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
d = Q.read([sys.argv[1]])
count = np.array([(d["file"] == f).sum() for f in d["file"]])
clear = d["clear"] == 1
plt.rcParams.update({"font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
fig, axes = plt.subplots(1, 2, figsize=(9, 4.3), sharex=True, sharey=True, layout="constrained")
for ax, m, color, name in ((axes[0], clear & (count <= 3), "#f47230", "One to three whales in the recording"), (axes[1], clear & (count > 3), "#257de0", "Four whales or more")):
    ax.scatter(d["spacing"][m], d["pace"][m], s=34, c=color, edgecolors="white", linewidths=0.8, zorder=3)
    a, b = np.median(d["spacing"][m]), np.median(d["pace"][m])
    ax.plot([a, a, 1.8], [0.36, b, b], color=INK, lw=1, ls=(0, (4, 3)), zorder=4)
    ax.text(9.8, 0.37, f"half of them: spacing below {a:.1f} ms,\npace below {b:.2f} s", ha="right", va="bottom", color=INK)
    ax.set_title(f"{name}\n{m.sum()} whales, {len(np.unique(d['encounter'][m]))} encounters", loc="left", fontsize=11, color=INK)
    ax.set_xlabel("spacing of the pulses inside a click, ms")
    ax.set_yscale("log")
    ax.set_yticks([0.4, 0.5, 0.7, 1.0, 1.5], ["0.4", "0.5", "0.7", "1.0", "1.5"])
    ax.minorticks_off()
    ax.set_xlim(1.8, 10)
    ax.set_ylim(0.34, 1.9)
    ax.grid(color=GRID, lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(GRID)
    ax.tick_params(length=0)
axes[0].set_ylabel("time between clicks, s")
fig.savefig(sys.argv[2], dpi=170)
