"""python3 figure.py OUT.png        share of recordings with slow clicks by the number of whales that hunt in them, all three seasons"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import audience as A

INK, SOFT, BLUE = "#1f1f1e", "#73726c", "#2a78d6"
rows = [(min(len(r[2]), 6), len(r[3]) > 0, r[0].split(".")[0] + str(r[1] // 10080)) for s in ("2022", "2023", "2024") for r in A.read(s) if r[4] > 400 and len(r[2])]
n, y, week = (np.array(x) for x in zip(*rows))
week = np.unique(week, return_inverse=True)[1]
draws = np.random.default_rng(0).integers(week.max() + 1, size=(4000, week.max() + 1))
fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=200)
first = None
for k in range(1, 7):
    g = n == k
    a, b = np.bincount(week[g], y[g], week.max() + 1), np.bincount(week[g], minlength=week.max() + 1)
    p, (lo, hi) = 100 * a.sum() / b.sum(), np.percentile(100 * a[draws].sum(1) / b[draws].sum(1), [2.5, 97.5])
    first = first or p
    ax.plot([k, k], [lo, hi], color=BLUE, lw=2, solid_capstyle="round")
    ax.plot(k, p, "o", color=BLUE, ms=8, mec="white", mew=1.5)
    ax.text(k + 0.1, p - (1.6 if k == 1 else 0), f"{p:.0f}%", color=INK, va="center", fontsize=10)
    print(k, g.sum(), f"{p:.1f} ({lo:.1f} to {hi:.1f})")
x = np.arange(1, 7)
ax.plot(x, 100 * (1 - (1 - first / 100) ** x), color=SOFT, lw=1.5, ls=(0, (4, 3)))
ax.text(4.15, 45, "if every whale there made them\nas often as a lone one", color=SOFT, fontsize=9.5, ha="right", va="center")
ax.set_xticks(x, ["1", "2", "3", "4", "5", "6 or more"])
ax.set_xlabel("Whales that hunt in the recording", color=INK)
ax.set_ylabel("Recordings with slow clicks, %", color=INK)
ax.set_ylim(0, 55)
ax.set_xlim(0.6, 6.6)
ax.grid(axis="y", color="#e8e7e1", lw=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#c9c8c0")
ax.tick_params(colors=SOFT, length=0)
fig.tight_layout()
fig.savefig(sys.argv[1])
