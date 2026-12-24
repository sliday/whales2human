"""Figure of the result page. Usage: figure.py S06_DIR S06_NEW_DIR OUT.png  (also Matplotlib)"""
import importlib.util
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

out = sys.argv.pop(3)
spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
data = s.load()
who = {}
for t, e in data.items():
    who.setdefault(s.WHALE.get(t, t), []).append(e[:, 1])
rows = sorted(((50 + 50 * np.mean([x.mean() for x in v]), k, sum(map(len, v)), [50 + 50 * x.mean() for x in v]) for k, v in who.items()))
ink, soft, blue = "#1f2328", "#59636e", "#2a78d6"
fig, ax = plt.subplots(figsize=(8.4, 6), dpi=160)
for i, (m, k, n, each) in enumerate(rows):
    ax.plot([50, m], [i, i], color=blue if m > 50 else "#eb6834", lw=2.5, solid_capstyle="round")
    ax.plot(each, [i] * len(each), "o", ms=4, mfc="white", mec=soft, mew=1)
    ax.plot(m, i, "o", ms=8, color=blue if m > 50 else "#eb6834", mec="white", mew=1.2)
    ax.text(83, i, f"{n}", color=soft, fontsize=8.5, va="center", ha="right")
ax.set_yticks(range(len(rows)), [k if not k[0].isdigit() else f"tag {k[3:]}" for _, k, *_ in rows], fontsize=8.5, color=ink)
ax.axvline(50, color=soft, lw=1)
ax.set(xlim=(36, 84), ylim=(-.8, len(rows) + .1), xlabel="Rolls over by the left side, % of all rolls onto the back")
ax.text(83, len(rows) - .25, "rolls", color=soft, fontsize=8.5, ha="right")
ax.text(49.4, len(rows) - .25, "right side more often", color="#b8431a", fontsize=8.5, ha="right")
ax.text(50.6, len(rows) - .25, "left side more often", color="#1c5cab", fontsize=8.5)
for e in ("top", "right", "left"):
    ax.spines[e].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.set_title("Hunting sperm whales roll onto their back by the left side", loc="left", color=ink, fontsize=12, fontweight="bold")
fig.text(.13, .005, "Large: a whale. Small: its single tags. 25 tags, 18 whales off Dominica.", color=soft, fontsize=8)
fig.subplots_adjust(left=.13, right=.97, bottom=.12, top=.93)
fig.savefig(out)
