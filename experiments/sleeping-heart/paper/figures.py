"""Three figures for the paper, as PNG and PDF. The functions are those of the scored programs, imported and not copied.

Usage: python3 -I figures.py S06_DIR clall.txt S19A.csv OUT_DIR      (NumPy, SciPy, Matplotlib)
"""
import contextlib
import importlib.util
import io
import os
import pathlib
import re
import runpy
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

CODE = pathlib.Path(__file__).resolve().parents[1]
TAGS, CLICKS, NAMES = sys.argv[1:4]
OUT = pathlib.Path(sys.argv[4])
OUT.mkdir(exist_ok=True)

spec = importlib.util.spec_from_file_location("offwhale", CODE / "offwhale.py")
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)
s = o.s

BLUE, ORANGE, INK, SOFT, GRID = "#257de0", "#f47230", "#1a1a1a", "#555555", "#e3e5e8"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": "#b5b8bd",
                     "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.titlesize": 9.5,
                     "axes.titlelocation": "left", "axes.grid": True, "grid.color": GRID, "grid.linewidth": .8, "axes.axisbelow": True,
                     "legend.frameon": False, "pdf.fonttype": 42, "savefig.facecolor": "white"})


def save(fig, name):
    for kind in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{kind}", dpi=300, bbox_inches="tight")
    plt.close(fig)


# Figure 1. The 40 s are taken from the middle of the second rest and of the time off the whale, not picked by eye.
fig = plt.figure(figsize=(7.2, 5.6))
outer = fig.add_gridspec(2, 1, height_ratios=[1.35, 1], hspace=.36)
top, low = outer[0].subgridspec(2, 1, hspace=.32), outer[1].subgridspec(1, 3, wspace=.16)
fs, A, p = s.load(TAGS, "sw15_078a")
start, length = s.SEEN["sw15_078a"][1]
rise = o.final_rise(p, A, fs)
traces = [(start + length / 2 - 20, BLUE, "a  Tag 078a on the resting whale (FORK)"), ((rise[0] + rise[1]) / 2 - 20, ORANGE, "b  The same tag, off the whale")]
first = None
for row, (at, color, title) in enumerate(traces):
    ax = fig.add_subplot(top[row], sharex=first, sharey=first)
    first = first or ax
    whole = s.band(A[int((at - 60) * fs):int((at + 100) * fs)], fs)[int(60 * fs):int(100 * fs)]
    ax.plot(np.arange(len(whole)) / fs, 1000 * np.linalg.norm(whole, axis=1), color=color, lw=1.3)
    ax.set_title(title)
    ax.set_xlim(0, 40)
    ax.set_ylim(0, None)
    ax.set_ylabel("push (mg)")
    print(title, f"from {at:.0f} s, highest {1000 * np.linalg.norm(whole, axis=1).max():.2f} mg, median {1000 * np.median(np.linalg.norm(whole, axis=1)):.2f} mg")
    if row == 0:
        ax.tick_params(labelbottom=False)
    else:
        ax.set_xlabel("time (s)")
lag = None
for col, tag in enumerate(("sw15_078a", "sw15_090b", "sw15_100b")):
    ax = fig.add_subplot(low[col])
    fs, A, p = s.load(TAGS, tag)
    rise = o.final_rise(p, A, fs)
    asleep = [a for x, d in {**s.SEEN, **s.HELD}[tag] for a in np.arange(x + 60, x + d - 60 - 240 + 1, 240)]
    off = list(np.arange(rise[0] + 120, rise[1] - 240, 240))
    for spans, color, name in ((off, ORANGE, "off the whale"), (asleep, BLUE, "at rest")):
        c = np.array([s.auto(s.envelope(s.band(A[int(a * fs):int((a + 240) * fs)], fs), fs), fs) for a in spans])[:, :int(s.SLOW * fs) + 1]
        lag = np.arange(c.shape[1]) / fs
        ax.plot(lag, c.T, color=color, lw=.6, alpha=.28)
        ax.plot(lag, c.mean(0), color=color, lw=2.2, label=name)
        print(tag, name, "windows", len(c))
    ax.set_xlim(0, 15)
    ax.set_ylim(-.5, 1)
    ax.set_xticks([0, 5, 10, 15])
    ax.set_title(f"{'cde'[col]}  Tag {tag[5:]}")
    ax.set_xlabel("lag (s)")
    if col:
        ax.tick_params(labelleft=False)
    else:
        ax.set_ylabel("autocorrelation")
    if col == 2:
        h, l = ax.get_legend_handles_labels()
        ax.legend(h[::-1], l[::-1], loc="upper right", fontsize=8, handlelength=1.4, borderaxespad=0)
save(fig, "figure1")

# Figure 2. Rates as printed in results/real.txt and results/developed.txt, filled if the second program detects a beat within 1 a minute of it.
read = lambda name: (CODE / "results" / name).read_text()
first = [(m[1], int(m[2]), float(m[3])) for m in re.finditer(r"(sw\S+) rest at\s+(\d+) s: beat\s+([\d.]+)", read("developed.txt") + read("real.txt"))]
rate = {(t, x): r for t, x, r in first}
second = {(m[1], int(m[2])): float(m[4]) <= .01 and abs(float(m[3]) - rate[m[1], int(m[2])]) < 1.001 for m in re.finditer(r"(sw\S+) rest at\s+(\d+):\s+([\d.]+) a minute.*p ([\d.]+)", read("check.txt"))}
print("figure 2: rests held out", len(second), "same beat detected by the second program", sum(second.values()))
label = {"sw15_078b": "NALGENE, 19 Mar 2015 (078b)", "sw15_078a": "FORK, 19 Mar 2015 (078a)", "sw15_090b": "FORK, 31 Mar 2015 (090b)", "sw15_085a": "FORK, 26 Mar 2015 (085a)",
         "sw15_100b": "SOPH, 10 Apr 2015 (100b)", "sw14_114a": "SOPH, 24 Apr 2014 (114a)", "sw15_090a": "PINCHY, 31 Mar 2015 (090a)", "sw15_100a": "LAIUS, 10 Apr 2015 (100a)"}
fig, ax = plt.subplots(figsize=(6.4, 3.7))
for i, tag in enumerate(label):
    mine = sorted((r, x) for t, x, r in first if t == tag)
    for j, (r, x) in enumerate(mine):
        y = i + .17 * ((j % 3) - 1) * (len(mine) > 1)
        color = ORANGE if tag in s.SEEN else BLUE
        hit = second.get((tag, x), True)
        ax.scatter(r, y, s=44, facecolor=color if hit else "white", edgecolor=color, linewidth=1.5, zorder=3)
dot = lambda c, f: plt.Line2D([], [], marker="o", ls="", ms=6.5, mfc=f, mec=c, mew=1.5)
ax.legend([dot(BLUE, BLUE), dot(BLUE, "white"), dot(ORANGE, ORANGE)], ["held out, second program detects the same beat", "held out, second program does not", "tag used to build the method"],
          loc="upper center", bbox_to_anchor=(.38, -.17), ncols=1, fontsize=8, handletextpad=.3)
ax.set_yticks(range(len(label)), label.values())
ax.tick_params(axis="y", length=0)
ax.set_xlim(10, 17)
ax.set_ylim(-.6, len(label) - .4)
ax.set_xlabel("rate (beats per minute)")
save(fig, "figure2")

# Figure 3. The table g of rising.py itself, run unchanged.
sys.argv = ["rising.py", TAGS, CLICKS, NAMES]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(CODE / "rising.py"))["g"]
fig, ax = plt.subplots(figsize=(5.6, 4.1))
for _, q in g.groupby(["tag", "span"]):
    ax.plot(q.depth, q.rate, color=BLUE, lw=.8, alpha=.35, zorder=2)
ax.scatter(g.depth, g.rate, s=17, color=BLUE, edgecolor="white", linewidth=.5, zorder=3, label="one minute of a glide")
for k, (lo, hi) in enumerate(((0, 100), (100, 200), (200, 300), (300, 400), (400, 600))):
    m = g[g.depth.between(lo, hi)].groupby("tag").rate.median().mean()
    ax.plot([lo + 6, hi - 6], [m, m], color=ORANGE, lw=3.2, solid_capstyle="round", zorder=4, label=None if k else "mean of the tag medians in a depth band")
    print(f"figure 3, {lo} to {hi} m: {m:.1f}")
ax.set_xlim(0, 630)
ax.set_ylim(8, 18)
ax.set_xlabel("depth (m)")
ax.set_ylabel("rate (beats per minute)")
ax.legend(loc="upper right", fontsize=8)
print(f"figure 3: {len(g)} pieces, {g.groupby(['tag', 'span']).ngroups} glides, {g.tag.nunique()} tags, deepest piece {g.depth.max():.0f} m, pieces below 600 m {(g.depth > 600).sum()}")
save(fig, "figure3")
