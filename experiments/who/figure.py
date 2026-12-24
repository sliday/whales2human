"""python3 figure.py who.png"""
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import after as A
import who as W

ink, soft, own, other = "#1f2328", "#59636e", "#257de0", "#f5702a"
fig, ax = plt.subplots(figsize=(8, 3.7), dpi=200)
ax.axvline(0, color="#c5cbd1", lw=1, zorder=1)
rows = (("Its own earlier pace", own, [2], 0, 5), ("Another whale's earlier pace", other, [3], 0, 4), ("Its own earlier pace", own, [2, 3], 0, 2), ("Another whale's earlier pace", other, [2, 3], 1, 1))
for names, up, face in ((["2023", "2024"], .13, True), (["2022"], -.2, False)):
    D = [W.load(n) for n in names]
    T, week, _ = A.rows(D, [W.relate(d) for d in D])
    for lab, col, c, k, y in rows:
        m = np.isfinite(T[:, c]).all(1)
        v, q, *_ = W.fit(T[m, 1], T[m][:, c], week[m])
        print(" and ".join(names), lab, c, W.text(v[k], q[:, k]))
        ax.hlines(y + up, *q[:, k], color=col, lw=2.5 if face else 1.5, alpha=1 if face else .6, zorder=2)
        ax.plot(v[k], y + up, "o", ms=10 if face else 7, mfc=col if face else "white", mec="white" if face else col, mew=1.5, zorder=3)
        if face:
            ax.text(q[1, k] + .03, y + up, f"{v[k]:+.2f}", va="center", color=ink, fontsize=10)
for y, lab in ((5.75, "Each asked alone"), (2.75, "Both known")):
    ax.text(-.95, y, lab, color=ink, fontsize=11, fontweight="bold", va="center")
for lab, col, c, k, y in rows:
    ax.text(-.95, y, lab, color=ink, fontsize=10, va="center")
ax.plot(.66, .12, "o", ms=8, mfc=soft, mec="white", clip_on=False)
ax.text(.69, .12, "2023 to 2025, test", color=soft, fontsize=8.5, va="center")
ax.plot(.24, .12, "o", ms=6, mfc="white", mec=soft)
ax.text(.27, .12, "2022, explored", color=soft, fontsize=8.5, va="center")
ax.set(xlim=(-.97, 1.05), ylim=(-.2, 6.1), yticks=[])
ax.set_xticks([0, .5, 1], ["0\nno relation", "0.5", "1\nkept in full"], color=soft, fontsize=9)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
fig.tight_layout()
fig.savefig(sys.argv[1])
