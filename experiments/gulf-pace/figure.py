"""python3 figure.py DATA gulf-pace.png SITE [SITE ...]"""
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from breaks import angles
from hours import fade
from pace import Gulf
from selves import LAGS, like, moments

warnings.simplefilter("ignore")
INK, SOFT, GRID, BLUE, ORANGE = "#191919", "#666666", "#e6e6e6", "#257de0", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
G = Gulf(sys.argv[1], sys.argv[3:])
f, (a, b) = plt.subplots(1, 2, figsize=(10, 4.5), dpi=200, sharey=True, gridspec_kw={"width_ratios": (1, 1.25)})
R = [like(G, moments(G, lag)) for lag in LAGS]
for c, (name, color, side) in enumerate((("its own pace before", BLUE, -0.5), ("a companion's pace before", ORANGE, 0.5))):
    x, y = np.array(LAGS) / 60 + side, [r[0][c] for r in R]
    a.vlines(x, [r[1][0][c] for r in R], [r[1][1][c] for r in R], color=color, lw=2, alpha=0.45)
    a.plot(x, y, "o", color=color, ms=9, mec="white", mew=1.5, label=name)
a.set_xticks(np.array(LAGS) / 60)
a.set_xlim(2, 23)
a.set_xlabel("minutes ahead")
a.set_ylabel("likeness of the pace (1 = the same, 0 = strangers)")
a.set_title("A whale's next pace is as close to\na companion's as to its own", loc="left", fontsize=11.5, fontweight="bold")
a.legend(loc="lower left", frameon=False, handletextpad=0.3, borderaxespad=0.2, labelcolor=INK)
F = [r for n, r in fade(G, angles(G, sys.argv[1], sys.argv[3:])) if "angle" not in n][:9]
N = ["heard\nat once", "0 to\n10", "10 to\n30", "30 to\n60", "60 to\n90", "90 to\n150", "150 to\n240", "4 to\n8 h", "8 to\n20 h"]
x = np.arange(len(F))
b.vlines(x, [r[1] for r in F], [r[2] for r in F], color=ORANGE, lw=2, alpha=0.45)
b.plot(x, [r[0] for r in F], "o", color=ORANGE, ms=9, mec="white", mew=1.5)
b.set_xticks(x, N, fontsize=9.5)
b.set_xlabel("minutes from the last click of one whale to the first of the other")
b.set_title("Whales that hunt one after the other are as alike\nas whales that hunt at once, for about an hour", loc="left", fontsize=11.5, fontweight="bold")
for q in (a, b):
    q.axhline(0, color=SOFT, lw=1)
    q.grid(axis="y", color=GRID, lw=0.8)
    q.set_axisbelow(True)
    q.tick_params(length=0)
    q.set_ylim(-0.25, 0.85)
    for k in q.spines.values():
        k.set_visible(False)
f.text(0.01, 0.005, "Gulf of Mexico, 2018 to 2020. Bars: 95%, whole days drawn anew. Found after the planned score.", color=SOFT, fontsize=9)
f.tight_layout(rect=(0, 0.035, 1, 1))
f.savefig(sys.argv[2], facecolor="white")
