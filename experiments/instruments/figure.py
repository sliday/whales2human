"""python3 figure.py test.txt instruments.png       the numbers of the planned score as a picture"""
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROWS = ["clock", "thermometer", "echosounder", "noise and loudness", "all instruments", "earlier whales"]
NAMES = {"clock": "Time of day", "thermometer": "Thermometer", "echosounder": "Echosounder", "noise and loudness": "Noise and loudness", "all instruments": "All instruments together",
         "earlier whales": "Whales heard 12 to 90 minutes before"}
WHALE, TOOL, INK, SOFT, GRID = "#2a78d6", "#7a7974", "#0b0b0b", "#52514e", "#e1e0d9"
text = open(sys.argv[1]).read()
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.3), sharex=True, sharey=True, facecolor="#fcfcfb")
for ax, what, title in zip(axes, ("pace", "course"), ("Click pace of the next whale", "Course of the next whale")):
    part = text[text.index(what + ":"):]
    part = part[:part.index("earlier whales beyond")]
    ax.set_facecolor("#fcfcfb")
    for y, k in enumerate(reversed(ROWS)):
        m = re.search(rf"^   {k} +against the usual value +([-+\d.]+)% \(([-+\d.]+)% to ([-+\d.]+)%\)", part, re.M)
        if not m:
            ax.text(1, y, "not used", va="center", color=SOFT, fontsize=9.5)
            continue
        v, a, b = map(float, m.groups())
        c = WHALE if k == "earlier whales" else TOOL
        ax.plot([a, b], [y, y], color=c, lw=2, solid_capstyle="round", zorder=2)
        ax.plot(v, y, "o", ms=9, color=c, mec="#fcfcfb", mew=2, zorder=3)
        ax.text(v, y + 0.24, f"{round(v):+d}%".replace("+0%", "0%"), ha="center", color=INK, fontsize=10, bbox=dict(fc="#fcfcfb", ec="none", pad=0.8))
    ax.axvline(0, color=SOFT, lw=1, zorder=1)
    ax.set_title(title, loc="left", color=INK, fontsize=12, pad=10)
    ax.set_xlabel("Change of the squared error of the forecast, %", color=SOFT)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=SOFT)
    for s in ax.spines.values():
        s.set_visible(False)
axes[0].set_yticks(range(len(ROWS)), [NAMES[k] for k in reversed(ROWS)], color=INK)
axes[0].set_ylim(-0.6, len(ROWS) - 0.35)
fig.tight_layout(w_pad=3)
fig.savefig(sys.argv[2], dpi=170, facecolor=fig.get_facecolor())
