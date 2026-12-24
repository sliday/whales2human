"""Draw budget.png from the numbers of budget.py. Needs matplotlib."""
import contextlib, io, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import budget as b

PARTS = [("deep dive", "#257de0", [4, 5, 6]), ("upright rest", "#f47230", [0]), ("level at the surface", "#00b894", [1]), ("no label", "#d5d5d2", [2, 3])]
INK, SOFT = "#1c1c1a", "#6b6b67"
bars = [(k + (" *" if k in b.YOUNG else " †" if k == "sw15_090c" else ""), v, f"{b.W[k].sum() / 3600:.0f} h") for k, v in sorted(b.B.items(), key=lambda q: -q[1][4:].sum())]
last = {k: v for k, v in b.pool(b.steps[-1][1]).items() if k in b.B}
bars += [("mean, valid hours", b.M.mean(0), f"{sum(b.W[k].sum() for k in b.B) / 3600:.0f} h"),
         ("mean, whole files", np.mean(list(b.shares(last).values()), 0), f"{sum(v.sum() for v in last.values()) / 3600:.0f} h")]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK})
fig, ax = plt.subplots(figsize=(8, 7), dpi=150)
for i, (name, v, h) in enumerate(bars):
    y, x = i + (.8 if i >= len(b.B) else 0), 0
    for label, colour, c in PARTS:
        w = v[c].sum()
        ax.barh(y, w, .7, x, color=colour, edgecolor="white", linewidth=1.5, label=label if i == 0 else None)
        if w >= 7:
            ax.text(x + w / 2, y, f"{w:.0f}", ha="center", va="center", fontsize=8, color="white" if colour == "#257de0" else INK)
        x += w
    ax.text(-1, y, name, ha="right", va="center")
    ax.text(101, y, h, ha="left", va="center", color=SOFT)
ax.set(xlim=(0, 100), ylim=(len(bars) + .4, -.7), yticks=[], xticks=range(0, 101, 25))
ax.set_xticklabels([f"{x}%" for x in range(0, 101, 25)], color=SOFT)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
fig.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(.2, .925), ncol=4, frameon=False, handlelength=1, columnspacing=1.6)
fig.text(.02, .955, "Eighteen tagged whales: most time in deep dives, rest in seven", fontsize=12, weight="bold")
fig.text(.02, .02, "* presumed young.  † its deep dives fell in hours where the tag had moved: 64% deep over all its hours.\n"
         "Whole files add marked hours, 6.6 h before attachment and 51.5 h after release.", fontsize=8, color=SOFT)
fig.subplots_adjust(left=.21, right=.93, top=.89, bottom=.11)
fig.savefig(pathlib.Path(__file__).parent / "budget.png")
