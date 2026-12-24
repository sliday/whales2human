"""python3 reach_figure.py range-fix/   draws reach.png from development-whales.csv and test-whales.csv of that folder"""
import numpy as np

import figure as F
import reach as R
from review import pairs

plt = F.plt
plt.close("all")
import reach_after as A                                                    # noqa: E402

LABELS = ("under\n1.5 km", "1.5 to\n3 km", "3 to\n5 km", "over\n5 km")
SETS = (("same recording, certainly two whales", "#2a78d6", "o", -.13), ("three days apart or more", "#8c959f", "s", .13))
ok, gap = pairs(A.both, False)
d, n = R.distance(A.both), np.arange(len(gap))
use = {SETS[0][0]: ok & (A.both["file"][:, None] == A.both["file"]) & (n[:, None] > n), SETS[1][0]: ok & (gap >= 72)}
fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
for ax, q, title in zip(axes, (0, 3), ("Course", "Click pace")):
    ax.axhline(0, color="#8c959f", lw=1)
    for name, colour, mark, shift in SETS:
        for k, (lo, hi) in enumerate(R.BINS):
            p = R.products(A.both, use[name] & (d >= lo) & (d < hi), q)
            if (p[2] > 0).sum() < 10:
                continue
            e, a, b = R.interval([p])[0]
            print(title, name, LABELS[k].replace("\n", " "), f"{e:+.2f} ({a:+.2f} to {b:+.2f})", p[2].sum(), "pairs", (p[2] > 0).sum(), "station-days")
            ax.plot([k + shift] * 2, [a, b], color=colour, lw=2, solid_capstyle="round", zorder=2)
            ax.plot(k + shift, e, mark, color=colour, ms=8, mec="white", mew=1.5, zorder=3, label=name if k == 0 else None)
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.set_xticks(range(4), LABELS, fontsize=9)
    ax.set_xlim(-.5, 3.5)
    ax.set_ylim(-.25, 1.4)
    ax.grid(axis="y", color=F.GRID, lw=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
axes[0].text(2.87, .1, "one recording:\ntoo few", ha="center", color=F.SOFT, fontsize=9)
axes[0].set_ylabel("Likeness of two whales (0 = none)")
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left", ncol=2, frameon=False, bbox_to_anchor=(.06, 1.0), fontsize=10)
fig.text(.5, .015, "Distance between the two whales. Three seasons, bars: 95% interval over station-days", ha="center", color=F.SOFT, fontsize=9)
fig.tight_layout(rect=(0, .04, 1, .93))
fig.savefig(F.HERE / "reach.png", dpi=170)
