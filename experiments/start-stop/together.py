"""Everything together, made after both scores: 33 deployments, whales more than 20 degrees apart

    python3 together.py table
    python3 together.py figure OUT.png"""
import csv
import sys

import numpy as np

import others as O
import start_stop as T

PAIRS = (("start", "start", "Start after a start"), ("stop", "stop", "Stop after a stop"), ("stop", "start", "Start after a stop"), ("start", "stop", "Stop after a start"))


def read():
    R = O.read()
    for y in ("2022", "2023", "2024"):
        E = {}
        for r in csv.DictReader(open(T.HERE / f"{y}-events.csv")):
            E.setdefault(r["recording"], []).append((int(r["whale"]), r["kind"], int(r["step"]), float(r["bearing"])))
        for r in csv.DictReader(open(T.HERE / f"{y}-recordings.csv")):
            if int(r["whales"]) > 1 and r["recording"] in E:
                day = r["recording"].split(".")[1][:8]
                week = "NEC" + str(int(np.datetime64(f"{day[:4]}-{day[4:6]}-{day[6:]}").astype(int)) // 7)
                R.setdefault(("NEC" + y, round(int(r["steps_of_5s"]) / 10)), []).append((week, int(r["steps_of_5s"]), E[r["recording"]]))
    return R


def profile(R, a, b, apart=20, edges=np.arange(-24, 25, 3)):
    """For every week the pairs in each step of time, and by chance"""
    out, weeks = [], []
    for (name, _), Q in R.items():
        P = np.sort([p for _, _, e in Q for _, k, p, _ in e if k == b])
        if len(P) < 50:
            continue
        for week, _, e in Q:
            s, c = np.zeros(len(edges) - 1), np.zeros(len(edges) - 1)
            for i, k, p, g in e:
                for j, l, q, h in e:
                    if k == a and l == b and i != j and abs(T.turn(g - h)) > apart:
                        if edges[0] <= q - p < edges[-1]:
                            s[np.searchsorted(edges, q - p, "right") - 1] += 1
                        c += np.diff(np.searchsorted(P, p + edges)) / len(P)
            out.append((s, c))
            weeks.append(week)
    k = np.unique(weeks, return_inverse=True)[1]
    x = np.zeros((k.max() + 1, 2, len(edges) - 1))
    np.add.at(x, k, np.array(out))
    g = np.random.default_rng(0).integers(0, len(x), (2000, len(x)))
    y = np.array([x[i].sum(0) for i in g])
    return x.sum(0), np.percentile(y[:, 0] / y[:, 1], [2.5, 97.5], axis=0)


def table():
    R = read()
    print(sum(len(q) for q in R.values()), "recordings with two whales or more. Whales more than 20 degrees apart, within a minute")
    for a, b, name in PAIRS:
        x, names = O.rows(R, a, b, 20.5)
        s, c, seen, chance, n, w = O.line(x, names[:, 1])
        print(f"  {name:20s} {s:+.2f} for 100 events  95% [{c[0]:+.2f}, {c[1]:+.2f}]  {seen:.0f} pairs, {chance:.0f} by chance, {n} events, {w} weeks")


def figure(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    R, ink, soft, blue = read(), "#1f2328", "#59636e", "#257de0"
    edges = np.arange(-24, 25, 3)
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.5), dpi=200, sharey=True)
    for ax, (a, b, title) in zip(axes, PAIRS):
        x, c = profile(R, a, b, edges=edges)
        t, r = (edges[:-1] + 1.5) * T.BIN, x[0] / x[1]
        ax.axhline(1, color="#8c959f", lw=1.5, zorder=0)
        ax.axvline(0, color="#d8dee4", lw=1, zorder=0)
        ax.vlines(t, c[0], c[1], color=blue, lw=2)
        ax.plot(t, r, "o", color=blue, ms=6, mec="white", mew=1)
        ax.set_title(title, color=ink, fontsize=10.5, loc="left")
        ax.set_xticks([-120, -60, 0, 60, 120], ["2 min\nbefore", "1", "0", "1", "2 min\nafter"], color=soft, fontsize=9)
        ax.set_yticks([0, 0.5, 1, 1.5], ["0", "half", "as by\nchance", "1.5 x"])
        ax.tick_params(length=0, labelcolor=soft, labelsize=9)
        ax.set_ylim(0, 1.6)
        for k in ax.spines.values():
            k.set_visible(False)
    axes[0].set_ylabel("Pairs of whales", color=soft, fontsize=9)
    fig.tight_layout()
    fig.savefig(out)


if __name__ == "__main__":
    table() if sys.argv[1] == "table" else figure(sys.argv[2])
