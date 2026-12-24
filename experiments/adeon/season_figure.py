"""Figure of the first-season page: what neighbours tell, season by season.

    python3 season_figure.py OUT.png --first A.pkl [...] --second B.pkl [...] --third C.pkl [...]"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from season_checks import table, vertical  # noqa: E402  (first: it sets the 60 s windows)
from heading import boot, pair_windows  # noqa: E402

INK, SOFT, GRID, OWN, OLDER, POOLED = "#191919", "#666666", "#e6e6e6", "#257de0", "#00b894", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": SOFT, "text.color": INK,
                     "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False})


def partial(day, x, y, q):
    a, b = (v - x @ np.linalg.lstsq(x, v, rcond=None)[0] for v in (y, q))
    return boot(day, a * b, np.full(len(a), a.std() * b.std()))[:2]


def dots(ax, x, rows, colour):
    e = np.array([r[1] for r in rows]).T
    ax.vlines(x, e[0], e[1], color=colour, lw=2, zorder=3)
    ax.plot(x, [r[0] for r in rows], "o", color=colour, ms=7.5, mec="white", mew=1.5, zorder=4)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    for s in ("--first", "--second", "--third"):
        p.add_argument(s, nargs="+", required=True)
    a = p.parse_args()
    speed, rows = [], []
    for paths in (a.first, a.second, a.third):
        files = vertical.load(paths)
        day, q = pair_windows(files)
        speed.append(boot(day, q[:, 2] * q[:, 0] * q[:, 1], q[:, 2] * q[:, 0] ** 2)[:2])
        rows.append(table(files)[:3:2])
    rows.append((np.concatenate([r[0] for r in rows]), np.concatenate([r[1] for r in rows])))
    fig, (l, r) = plt.subplots(1, 2, figsize=(9.6, 3.9), dpi=170, gridspec_kw=dict(wspace=0.24, width_ratios=[1, 1.55]))
    names = ["2017-18\nnew", "2018-19", "2019-20"]
    dots(l, np.arange(3), speed, INK)
    l.set_xticks(range(3), names)
    l.set_xlim(-0.5, 2.5)
    l.set_ylim(-0.05, 0.6)
    l.set_ylabel("Shared velocity, m²/s² per axis")
    l.set_title("Whales near one lander\nshare a course in every season", loc="left", fontsize=10)
    x = np.arange(4)
    for shift, given, colour in ((-0.17, [0, 1], OWN), (0, [0, 1, 2], OLDER), (0.17, [0, 1, 3], POOLED)):
        dots(r, x + shift, [partial(d, z[:, given], z[:, 5], z[:, 4]) for d, z in rows], colour)
    r.set_xticks(x, names + ["all three"])
    r.set_xlim(-0.5, 5.75)
    r.set_ylabel("Partial correlation with a whale's\nnext two minutes")
    r.set_title("Neighbours go with a whale's next two minutes, but add nothing we can\ndetect beyond a course pooled from them and the whales heard before", loc="left", fontsize=10)
    for y, colour, text in ((0.265, OWN, "Neighbours now, given\nthe whale's own movement"),
                            (0.125, OLDER, "given also the course of\nwhales heard before, up\nto an hour and a half"),
                            (-0.03, POOLED, "given instead one course\npooled from those whales\nand the neighbours now")):
        r.plot([3.5, 3.68], [y, y], color=colour, lw=4, solid_capstyle="round", zorder=4)
        r.text(3.8, y, text, va="center", fontsize=8.5, zorder=5, bbox=dict(fc="white", ec="none", pad=1.5))
    for ax in (l, r):
        ax.axhline(0, color=SOFT, lw=1, zorder=1)
        ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
        ax.tick_params(length=0)
    fig.savefig(a.out, bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    main()
