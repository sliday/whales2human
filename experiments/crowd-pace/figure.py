"""python3 figure.py      draws crowd.png from the published tables, only tracks with even clicks (even.py)"""
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from crowd import slope
from even import atlantic, gulf

warnings.simplefilter("ignore")
INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
_, _, y, n, _, _, unit, day = gulf()
A = {g: v[:4] for g, v in atlantic().items()}
PLACES = [("Gulf of Mexico", "#257de0", (y, n, unit, day)), ("Off Virginia to Florida", "#f47230", A["Off Virginia to Florida"]), ("Northeast Channel", "#1baf7a", A["Northeast Channel"])]
STEPS, NAMES = ((0, 0), (1, 1), (2, 3), (4, 7), (8, 999)), ("none", "1", "2 to 3", "4 to 7", "8 or\nmore")
f, (a, b) = plt.subplots(1, 2, figsize=(10, 4.6), dpi=200, gridspec_kw={"width_ratios": (1.5, 1)})
for c, (name, color, (y, n, unit, day)) in enumerate(PLACES):
    y, n = y.astype(float), n.astype(float)
    d = np.unique(day, return_inverse=True)[1]
    u = np.unique(unit, return_inverse=True)[1]
    y = y - (np.bincount(u, y) / np.bincount(u))[u]
    D = np.array([np.bincount(np.random.default_rng(q).integers(d.max() + 1, size=d.max() + 1), minlength=d.max() + 1) for q in range(2000)])
    s = lambda m, v=None: np.bincount(d[m], None if v is None else v[m], d.max() + 1)
    m0, x, v, lo, hi = n == 0, [], [], [], []
    for q, (p, r) in enumerate(STEPS):
        m = (n >= p) & (n <= r)
        if m.sum() < 40:
            continue
        g = lambda w: 100 * np.expm1((w @ s(m, y)) / (w @ s(m)) - (w @ s(m0, y)) / (w @ s(m0)))
        x.append(q + (c - 1) * 0.12), v.append(g(np.ones(d.max() + 1))), lo.append(np.nanpercentile(g(D), 2.5)), hi.append(np.nanpercentile(g(D), 97.5))
    print(name, "against none around:", ", ".join(f"{p:+.1f} ({q:+.1f} to {r:+.1f})" for p, q, r in zip(v, lo, hi)))
    a.vlines(x, lo, hi, color=color, lw=2, alpha=0.45)
    a.plot(x, v, "o-", color=color, ms=8, lw=2, mec="white", mew=1.5, label=name)
    for k, group in enumerate((unit, day)):
        r = slope(y, n, group, day)
        print("  each doubling" if k == 0 else "  same day", f"{r[0]:+.1f} ({r[1]:+.1f} to {r[2]:+.1f})")
        h = 2 - c + (0.16 if k == 0 else -0.16)
        b.hlines(h, r[1], r[2], color=color, lw=2, alpha=0.45)
        b.plot(r[0], h, "o", color=color if k == 0 else "white", ms=8, mec="white" if k == 0 else color, mew=1.5 if k == 0 else 2)
a.set_xticks(range(5), NAMES)
a.set_xlabel("other sperm whales heard around")
a.set_ylabel("interval between clicks,\nagainst whales with none around (%)")
a.set_title("In two seas whales click faster\nwhere more of them hunt", loc="left", fontsize=11.5, fontweight="bold")
a.legend(loc="lower left", frameon=False, handletextpad=0.4, borderaxespad=0.1, labelcolor=INK)
b.set_yticks((2, 1, 0), ("Gulf of\nMexico", "Virginia\nto Florida", "Northeast\nChannel"))
b.set_ylim(-1.15, 2.5)
b.axvline(0, color=SOFT, lw=1)
b.set_xlabel("change for each doubling of the whales (%)")
b.set_title("Within one day little\nof it is left", loc="left", fontsize=11.5, fontweight="bold")
b.plot([], [], "o", color=SOFT, ms=8, mec="white", label="all days")
b.plot([], [], "o", color="white", ms=8, mec=SOFT, mew=2, label="whales of the same day")
b.legend(loc="lower left", facecolor="white", edgecolor="none", framealpha=1, handletextpad=0.3, borderaxespad=0.1, labelcolor=INK, fontsize=10)
a.axhline(0, color=SOFT, lw=1)
a.set_ylim(-24, 25)
a.grid(axis="y", color=GRID, lw=0.8), b.grid(axis="x", color=GRID, lw=0.8)
for q in (a, b):
    q.set_axisbelow(True)
    q.tick_params(length=0)
    for k in q.spines.values():
        k.set_visible(False)
f.text(0.01, 0.005, "Bars: 95%, whole days drawn anew. Only tracks with even clicks, a choice made after the planned score.", color=SOFT, fontsize=9)
f.tight_layout(rect=(0, 0.035, 1, 1))
f.savefig("crowd.png", facecolor="white")
