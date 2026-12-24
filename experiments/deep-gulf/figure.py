"""python3 figure.py      draws hours-apart.png from the published table"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from pace import FAR, NEAR, TEST, Trains, like

INK, SOFT, GRID, BLUE = "#191919", "#666666", "#e6e6e6", "#257de0"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
T, U = Trains(TEST), Trains(TEST, sized=False)
z, u = T.usual(T.y), U.usual(U.y)
near = T.pairs(NEAR, FAR)
f, (a, b) = plt.subplots(1, 2, figsize=(10.5, 4.9), dpi=200, gridspec_kw={"width_ratios": (1.35, 1)})
steps = ((0.5, 1.6, "½–1½\nhours"), (1.6, 3.1, "1½–3"), (3.1, 6.1, "3–6"), (6.1, 12, "6–12"), (12, 24, "12–24"), (24, 72, "1–3\ndays"), (72, 240, "3–10\ndays"))
r = [like(T, z, T.pairs((lo, hi), FAR)) for lo, hi, _ in steps]
x = np.arange(len(r))
a.vlines(x, [q[1] for q in r], [q[2] for q in r], color=BLUE, lw=2, alpha=0.45)
a.plot(x, [q[0] for q in r], "o-", color=BLUE, ms=8, lw=2, mec="white", mew=1.5)
i, j = U.pairs((-0.5, 0.5), elsewhere=True)
e = like(U, u, (i[i < j], j[i < j]))
a.vlines(8, e[1], e[2], color=SOFT, lw=2, alpha=0.45)
a.plot(8, e[0], "o", color=SOFT, ms=8, mec="white", mew=1.5)
a.set_xticks([*x, 8], [s[2] for s in steps] + ["same hour,\nother place"], fontsize=9.5)
a.axvline(7.1, color=GRID, lw=1)
a.set_xlabel("time between the two whales, at one place")
a.set_ylabel("likeness of the click pace\n(1 = the same, 0 = strangers)")
a.set_title("At one place whales click alike\nfor some hours, not for days", loc="left", fontsize=11.5, fontweight="bold")
s = np.log(T.sp)
last = np.char.startswith(T.d["recorder"], "dep04")
some = lambda m: tuple(k[m[near[0]] & m[near[1]]] for k in near)
rows = (("As planned", like(T, z, near)), ("Size taken out", like(T, T.usual(T.y, [s, s ** 2]), near)), ("Size and conditions\ntaken out, planned", like(T, T.usual(T.y, T.conditions()), near)),
        ("November 2018 to\nNovember 2019", like(T, z, some(~last))), ("November 2019 to\nJune 2020", like(T, z, some(last))))
y = -np.array([0, 1, 2, 3.5, 4.5])
b.hlines(y, [q[1][1] for q in rows], [q[1][2] for q in rows], color=BLUE, lw=2, alpha=0.45)
b.plot([q[1][0] for q in rows], y, "o", color=BLUE, ms=8, mec="white", mew=1.5)
for h, (_, q) in zip(y, rows):
    b.text(q[2] + 0.012, h, f"{q[0]:+.2f}", va="center", fontsize=10)
b.set_yticks(y, [q[0] for q in rows])
b.set_xlabel("likeness, half an hour to three hours apart")
b.set_title("About half of it is their size,\nand the last months show none", loc="left", fontsize=11.5, fontweight="bold")
b.set_xlim(-0.1, 0.32), b.set_ylim(-5.1, 0.6), a.set_ylim(-0.08, 0.3)
for q, w in ((a, "y"), (b, "x")):
    q.grid(axis=w, color=GRID, lw=0.8)
    q.set_axisbelow(True)
    q.tick_params(length=0)
    (q.axhline if w == "y" else q.axvline)(0, color=SOFT, lw=1)
    for k in q.spines.values():
        k.set_visible(False)
f.text(0.01, 0.008, "Bars: 95%, whole weeks drawn anew. The two whales: the time between the pulses in their clicks differs by 0.15 ms or more.\nOther place: whales of any size, 30 km away or more.", color=SOFT, fontsize=8.5)
f.tight_layout(rect=(0, 0.065, 1, 1))
f.savefig("hours-apart.png", facecolor="white")
