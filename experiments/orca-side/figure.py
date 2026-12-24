"""Figure of the result page. Usage: figure.py DIR OUT.png   (also Matplotlib)"""
import contextlib
import importlib.util
import io
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

out = sys.argv.pop(2)
spec = importlib.util.spec_from_file_location("own", pathlib.Path(__file__).with_name("own.py"))
own = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(own)
data = {f.name[2:9]: own.rolls(f, 90) for f in sorted(pathlib.Path(sys.argv[1]).glob("oo*.npz"))}
rows = sorted((50 + 50 * e[:, 2].mean(), len(e), t, [50 + 50 * np.concatenate([e[e[:, 0] == d, 2] for d in np.unique(e[:, 0])[k::2]] or [[0]]).mean() for k in (0, 1)]) for t, e in data.items() if len(e) >= 5)
ink, soft = "#1f2328", "#59636e"
fig, ax = plt.subplots(figsize=(8.4, 6), dpi=160)
for i, (m, n, t, half) in enumerate(rows):
    c = "#2a78d6" if m > 50 else "#eb6834"
    ax.plot([50, m], [i, i], color=c, lw=2.5, solid_capstyle="round")
    ax.plot(half, [i, i], "o", ms=4, mfc="white", mec=soft, mew=1)
    ax.plot(m, i, "o", ms=8, color=c, mec="white", mew=1.2)
    ax.text(109, i, str(n), color=soft, fontsize=8.5, ha="right", va="center")
ax.set_yticks(range(len(rows)), [f"{t} " + ("Southern" if t.endswith("m") else "Northern") for *_, t, _ in rows], fontsize=8.5, color=ink)
ax.set_xticks([0, 25, 50, 75, 100])
ax.axvline(50, color=soft, lw=1)
ax.set(xlim=(-3, 110), ylim=(-.8, len(rows) + .1), xlabel="Rolls beyond 90 degrees by the left side, %")
ax.text(109, len(rows) - .3, "rolls", color=soft, fontsize=8.5, ha="right")
ax.text(48.5, len(rows) - .3, "right side more often", color="#b8431a", fontsize=8.5, ha="right")
ax.text(51.5, len(rows) - .3, "left side more often", color="#1c5cab", fontsize=8.5)
for e in ("top", "right", "left"):
    ax.spines[e].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.set_title("Killer whales: no common side shown, tags differ", loc="left", color=ink, fontsize=12, fontweight="bold")
fig.text(.18, .005, "Large: all rolls of a tag. Small: every other dive and the rest. 19 tags with 5 rolls or more.", color=soft, fontsize=8)
fig.subplots_adjust(left=.18, right=.97, bottom=.12, top=.93)
fig.savefig(out)
