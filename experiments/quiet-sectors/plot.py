"""Illustrate the two early quartets with four agreeing delay fits. No scoring."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import delays
import extract
import run

INK, DARK, LIGHT, ORANGE = "#182F40", "#00695F", "#92A8B5", "#B34414"


def panel(ax, root, files, cals, line, label):
    row = extract.rows(root / "hunts.csv")[line-2]
    a, b = next(run.pairs(row))
    name = row["recording"]
    cal = cals[row["recorder"]]
    x = extract.sound(files[name])
    if line == 1092:
        times = [float(r["t"]) for r in extract.rows(root / "witnesses.csv")
                 if int(r["line"]) == line]
    else:
        hit, = [r for r in extract.rows(root / "steered.csv") if int(r["line"]) == line]
        times = list(map(float, hit["first_s"].split()))
    with np.load(root / "arrivals" / (name + ".npz"), allow_pickle=False) as data:
        strong, relaxed = data["strong"], data["relaxed"]
    onset = run.in_sector(strong, b.az)
    onset = onset[(onset >= b.time) & (onset < b.time + 5)]
    early, later = [np.array([delays.reconstruct(delays.delays(x, t, 32)[0], cal, b.az)[0]
                              for t in group]) for group in (times, onset)]
    print(line, "early and onset", *(f"n={len(g)} median {np.median(g):+.2f}°" for g in (early, later)))
    lag = a.time - b.time
    ax.axvspan(lag-65, lag-5, color="#ECF3F6")
    ax.axvspan(lag-5, lag, color="#D5DFE5")
    ax.axvline(0, color=DARK, lw=1)
    ax.axhline(0, color="#B5C6CF", lw=.6)
    for y in (-6, 6):
        ax.axhline(y, color="#718594", lw=.9, ls=(0, (4, 4)))
    for data, color, size, title in [(relaxed, LIGHT, 12, "Relaxed detections"),
                                     (strong, DARK, 17, "Strong detections")]:
        ax.scatter(data[:, 0]-b.time, run.wrap(data[:, 1]-b.az),
                   c=color, s=size, linewidths=0, label=title)
    ax.scatter(np.array(times)-b.time, early, marker="D", s=30, color=ORANGE,
               edgecolor="white", lw=.7, zorder=4, label="Four remeasured early peaks")
    ax.set(xlim=(-120, 60), ylim=(-9, 9), yticks=[-6, 0, 6], xticks=np.arange(-120, 61, 20))
    ax.set_yticklabels(["−6°", "0°", "+6°"])
    ax.tick_params(axis="both", colors=INK, labelsize=10, length=0, pad=6)
    ax.spines[:].set_visible(False)
    ax.set_title(label, fontsize=12, fontweight="bold", color=INK, loc="left", pad=30)
    for t, text, color in [(lag-35, "Search minute", INK), (lag-2.5, "A’s last 5 s", INK), (0, "B starts", DARK)]:
        ax.text(t, 10.5, text, va="center", ha="center", fontsize=9, color=color)


def figure(root):
    files, _ = extract.inputs(root)
    cals = extract.calibration(root)
    fig, axes = plt.subplots(2, 1, figsize=(10.2, 6.9))
    fig.subplots_adjust(left=.095, right=.965, bottom=.17, top=.79, hspace=.66)
    fig.text(.048, .946, "Early clicks and loud starts on opposite sides of a sector",
             color=INK, fontsize=16, fontweight="bold")
    fig.text(.048, .903, "Bearing relative to B’s center. Dashed lines mark the two edges of the sector.",
             color=INK, fontsize=11)
    panel(axes[0], root, files, cals, 1092, "21 June 2024    ·    Original search    ·    row 1092")
    panel(axes[1], root, files, cals, 1248, "11 August 2024    ·    Joint steering    ·    row 1248")
    axes[1].set_xlabel("Seconds from the start of B’s first loud five-second interval",
                       labelpad=9, color=INK, fontsize=11)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=3, frameon=False,
               bbox_to_anchor=(.5, .015), labelcolor=INK, columnspacing=2, handletextpad=.4)
    fig.savefig(root / "bearings.png", dpi=160, facecolor="white")


if __name__ == "__main__":
    figure(Path(sys.argv[1]))
