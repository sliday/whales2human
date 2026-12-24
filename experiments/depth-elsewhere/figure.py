"""python3 figure.py escarpment.csv elsewhere.csv depth-elsewhere.png"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import elsewhere as E

INK, SOFT, GRID, BLUE = "#0b0b0b", "#52514e", "#e4e2dc", "#2a78d6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
f, axes = plt.subplots(1, 3, figsize=(9.6, 4.1), dpi=200, facecolor="#fcfcfb", sharex=True, sharey=True)
B, W = E.load(sys.argv[1]), E.load(sys.argv[2])
for x, (name, V, s) in zip(axes, (("Blake Escarpment, known", B, "ble"), ("Savannah Deep, new", W, "sav"), ("Wilmington, new", W, "wil"))):
    d = V.plain()
    # a dot is a whale against the mean of its companions
    a, b = [], []
    for q in np.unique(np.r_[V.i, V.j]):
        if V.station[q] == s:
            o = np.r_[V.j[V.i == q], V.i[V.j == q]]
            a.append(d[o].mean()), b.append(d[q])
    r = V.alike(d, V.station == s)
    x.set_facecolor("#fcfcfb")
    x.axhline(0, color=GRID, lw=1), x.axvline(0, color=GRID, lw=1)
    x.scatter(a, b, s=16 if s != "ble" else 7, color=BLUE, alpha=0.55 if s != "ble" else 0.3, lw=0)
    x.set_title(name, loc="left", fontsize=11, fontweight="bold")
    x.text(0.03, 0.03, f"{r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f})\n{len(a)} whales, {r[4]} days", transform=x.transAxes, va="bottom", color=SOFT, fontsize=10,
           bbox=dict(facecolor="#fcfcfb", edgecolor="none", pad=2))
    x.set(xlim=(-3, 3), ylim=(-3.4, 3))
    x.set_xticks((-2, 0, 2)), x.set_yticks((-2, 0, 2))
    x.tick_params(length=0)
    for k in x.spines.values():
        k.set_visible(False)
axes[0].set_ylabel("depth of a whale, deeper \u2192")
axes[1].set_xlabel("mean depth of the other whales in the same recording, deeper \u2192")
f.suptitle("Whales that hunt at the same time hunt at similar depths, at three places", x=0.02, ha="left", fontsize=13, fontweight="bold")
f.text(0.02, 0.005, "Depth less what is usual for the recorder, the distance and the bearing, in units of its spread. Each dot is a whale.", color=SOFT, fontsize=9)
f.tight_layout(rect=(0, 0.03, 1, 0.99))
f.savefig(sys.argv[3], facecolor=f.get_facecolor())
