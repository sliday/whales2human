"""python3 figure.py   draws hour.png from hour-test.txt and hour-test-other.txt"""
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                            # noqa: E402

HERE = Path(__file__).parent
TIMES = ("same recording", "0.2 to 1.5 hours", "1.5 to 6 hours", "three days or more")
LABELS = ("same\nrecording", "0.2 to 1.5\nhours", "1.5 to 6\nhours", "3 days\nor more")
INK, SOFT, GRID = "#1f2328", "#59636e", "#e6e8eb"
SETS = (("hour-test.txt", "any whale, perhaps the same one again", "#2a78d6", "o", -.1), ("hour-test-other.txt", "certainly another whale", "#eb6834", "D", .1))


def read(name):
    out = {}
    for line in open(HERE / name):
        m = re.match(r"(course|depth|vertical speed|pace)\s+(.+?)\s+([+-]\d\.\d+) \(([+-]\d\.\d+) to ([+-]\d\.\d+)\)", line)
        out[m[1], m[2]] = [float(x) for x in m.groups()[2:]]
    return out


plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
fig, axes = plt.subplots(1, 4, figsize=(12, 3.9), sharey=True)
for ax, m, title in zip(axes, ("course", "depth", "vertical speed", "pace"), ("Course", "Depth", "Going down or up", "Click pace")):
    ax.axhline(0, color="#8c959f", lw=1)
    for name, label, colour, mark, shift in SETS:
        d = read(name)
        for k, t in enumerate(TIMES):
            if (m, t) in d and (shift < 0 or k < 2):
                e, lo, hi = d[m, t]
                ax.plot([k + shift] * 2, [lo, hi], color=colour, lw=2, solid_capstyle="round", zorder=2)
                ax.plot(k + shift, e, mark, color=colour, ms=8, mec="white", mew=1.5, zorder=3, label=label if k == 0 else None)
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.set_xticks(range(4), LABELS, fontsize=8)
    ax.set_xlim(-.5, 3.5)
    ax.set_ylim(-.25, 1.4)
    ax.grid(axis="y", color=GRID, lw=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
axes[0].set_ylabel("Likeness of two whales (0 = none)")
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left", ncol=2, frameon=False, bbox_to_anchor=(.045, 1.0), fontsize=10)
fig.text(.5, .015, "Time between the two whales. Bars: 95% interval over station-days", ha="center", color=SOFT, fontsize=9)
fig.tight_layout(rect=(0, .04, 1, .93))
fig.savefig(HERE / "hour.png", dpi=170)
