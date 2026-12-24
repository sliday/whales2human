"""python3 figure.py test.csv.gz dive-in-step.png"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import step as S

d = S.load(sys.argv[1])
i, j = S.pairs(d)
g = abs(d["left"][i] - d["left"][j]) / 60
a, b = np.triu_indices(len(d["left"]), 1)
k = np.char.partition(d["file"], " ")[:, 0]
m = (d["day"][a] != d["day"][b]) & (k[a] == k[b]) & S.both(d, a, b)
h = abs(d["left"][a[m]] - d["left"][b[m]]) / 60
e = np.arange(0, 17)
seen, by = np.histogram(g, e)[0], np.histogram(h, e)[0]
by = by * ((g >= S.NEAR) & (g < S.FAR)).sum() / ((h >= S.NEAR) & (h < S.FAR)).sum()
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": "#0b0b0b", "axes.labelcolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})
f, x = plt.subplots(figsize=(8.4, 4.4), dpi=200, facecolor="#fcfcfb")
x.set_facecolor("#fcfcfb")
x.axvspan(0, S.NEAR, color="#ece9e2", lw=0)
x.bar(e[:-1] + 0.5, seen, width=0.9, color="#2a78d6", label="two whales heard together")
x.step(np.r_[e[:-1], e[-1]], np.r_[by, by[-1]], where="post", color="#0b0b0b", lw=2, label="chance: whales of different days")
x.set(xlim=(0, 16), xlabel="minutes between the moments at which the two left the surface", ylabel="pairs of whales")
x.set_ylim(0, max(seen.max(), by.max()) * 1.2)
x.set_xticks(range(0, 17, 2))
x.text(S.NEAR / 2, x.get_ylim()[1] * 0.965, "within 3 minutes", ha="center", va="top", color="#52514e", fontsize=10)
x.legend(frameon=False, loc="upper right")
x.grid(axis="y", color="#e4e2dc", lw=0.8)
x.set_axisbelow(True)
for s in ("top", "right", "left"):
    x.spines[s].set_visible(False)
x.tick_params(length=0)
f.suptitle("Two whales do not leave the surface together more often than chance", x=0.02, ha="left", fontsize=13, fontweight="bold")
f.tight_layout(rect=(0, 0, 1, 0.98))
f.savefig(sys.argv[2], facecolor=f.get_facecolor())
