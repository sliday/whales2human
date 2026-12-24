"""Reported without a vote: the three years of the Northeast Channel together.

    python3 after.py                       reads pace.csv, sides-pace.csv and last-pace.csv, and the three tables of tracks
    python3 after.py figure years.png      the scores of every year
    python3 after.py plant                 what the score of course would be if companies did hold a common course"""
import gzip
import sys
from pathlib import Path

import numpy as np

import aeon as A
import sides as B

F, P = A.F, A.P
HERE = Path(__file__).resolve().parent
YEARS = {"2023": "", "2022": "sides-", "2024": "last-"}


def tables(stem, years=YEARS):
    """Rows of the Northeast Channel only, one temporary file for each year, because P.read and F.read take paths"""
    import tempfile
    out = []
    for y in years:
        f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False)
        with gzip.open(HERE / f"{YEARS[y]}{stem}.csv.gz", "rt") if stem == "tracks" else open(HERE / f"{YEARS[y]}{stem}.csv") as g:
            f.write(next(g))
            f.writelines(x for x in g if x.split(",")[1].startswith("aeon1"))
        f.close()
        out.append(f.name)
    return out


def ratio(day, week, n, m, reps=4000):
    u, i = np.unique(week, return_inverse=True)
    N, M = np.bincount(i, n), np.bincount(i, m)
    k = np.random.default_rng(0).integers(0, len(u), (reps, len(u)))
    return N.sum() / M.sum(), np.percentile(N[k].sum(1) / M[k].sum(1), [2.5, 97.5]), len(u)


def figure(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, soft, blue, orange = "#1f2328", "#59636e", "#257de0", "#f47230"
    sets = [("2022", ["2022"]), ("2023", ["2023"]), ("2024 to 2025", ["2024"]), ("all three", list(YEARS))]
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
    ax.axhline(0, color="#c5cbd1", lw=1, zorder=0)
    for k, (_, years) in enumerate(sets):
        d = P.read(tables("pace", years))
        p = P.pairs(d)
        z = A.without(d, p, np.log([(d["recording"] == r).sum() for r in d["recording"]]))
        u, N, M = A.terms(d["station_day"][p[:, 0]], z[p[:, 0]], z[p[:, 1]])
        c = A.interval(u, N, M)[0]
        parts = [F.pairs(F.read(x)[0]) for x in tables("tracks", years)]
        day, x = np.concatenate([a for a, _ in parts]), np.concatenate([b for _, b in parts])
        n = x[:, 0] * x[:, 1] * x[:, 2]
        t, e, _ = ratio(day, A.weeks(day), n, abs(n))
        for v, q, col, dx, name in ((N.sum() / M.sum(), c, blue, -0.09, "Click pace"), (t, e, orange, 0.09, "Course")):
            ax.vlines(k + dx, *q, color=col, lw=2)
            ax.plot(k + dx, v, "o", color=col, ms=9, mec="white", mew=1.5, label=name if k == 0 else None)
            ax.annotate(f"{v:+.2f}", (k + dx, v), (-9 if dx < 0 else 9, 0), textcoords="offset points", ha="right" if dx < 0 else "left", va="center", color=soft, fontsize=9, bbox=dict(fc="white", ec="none", pad=1.2))
    ax.set_xticks(range(len(sets)), [x for x, _ in sets], color=soft, fontsize=9.5)
    ax.set_yticks([0, 0.25, 0.5], ["0, no relation", "0.25", "0.5"], color=soft, fontsize=9)
    ax.set_xlim(-0.5, 3.5)
    ax.set_ylim(-0.25, 0.68)
    ax.set_ylabel("Likeness of two whales, with 95% interval", color=soft, fontsize=9)
    ax.tick_params(length=0)
    for k in ax.spines.values():
        k.set_visible(False)
    ax.legend(frameon=False, fontsize=9.5, labelcolor=ink, loc="upper right", ncols=2)
    fig.tight_layout()
    fig.savefig(out)


def plant(speed=1.2, reps=60):
    """Every real whale keeps its bearings and the error of its drift. The drift itself is made anew: speed in m/s, distance drawn around a middle value in km,
    one course for all whales of a recording in a given share of recordings, else a course of its own for each."""
    files = {}
    for path in tables("tracks"):
        files.update({k: v for k, v in F.read(path)[0].items() if len(v) > 1})
    fit = lambda w: F.drift(w)[1]
    def error(w):
        t = (w[:, 0] - w[:, 0].mean()) / 60
        r = w[:, 1] - w[:, 1].mean() - fit(w) * t
        return np.sqrt(2 * max((r @ r) / max(len(t) - 2, 1), 0.05 ** 2) / (t @ t))
    old = {k: [(fit(w), error(w)) for w in v] for k, v in files.items()}
    print(f"  drift of {sum(map(len, old.values()))} whales with company, degrees a minute, quartiles "
          + ", ".join(f"{q:.2f}" for q in np.percentile([abs(b) for v in old.values() for b, _ in v], [25, 50, 75])))
    for middle, spread in ((10, 0.6), (10, 1.0), (15, 1.0)):
        rng = np.random.default_rng(1)
        for share in (0, 0.33, 0.5, 1):
            out, size = [], []
            for _ in range(reps):
                new = {}
                for k, v in files.items():
                    one, common, new[k] = rng.random() < share, rng.uniform(0, 2 * np.pi), []
                    for w, (b, e) in zip(v, old[k]):
                        course = common if one else rng.uniform(0, 2 * np.pi)
                        far = 1000 * middle * np.exp(spread * rng.normal())
                        d = np.degrees(speed * np.sin(course - np.radians(w[:, 1].mean())) / far) * 60 + e * rng.normal()
                        x = w.copy()
                        x[:, 1] += (d - b) * (w[:, 0] - w[:, 0].mean()) / 60
                        new[k].append(x)
                        size.append(abs(d))
                x = F.pairs(new)[1]
                n = x[:, 0] * x[:, 1] * x[:, 2]
                out.append(n.sum() / abs(n).sum())
            print(f"  whales around {middle} km (spread {spread}), one course in {share:.0%} of recordings: {np.median(out):+.2f} ({np.percentile(out, 5):+.2f} to {np.percentile(out, 95):+.2f}), drift {np.median(size):.2f}")


def main():
    show = lambda name, s, c, more: print(f"  {name:52s} {s:+.2f}  95% [{c[0]:+.2f}, {c[1]:+.2f}]  {more}")
    # course
    D, X = [], []
    for path in tables("tracks"):
        day, x = F.pairs(F.read(path)[0])
        D.append(day)
        X.append(x)
    day, x = np.concatenate(D), np.concatenate(X)
    n = x[:, 0] * x[:, 1] * x[:, 2]
    s, c, w = ratio(day, A.weeks(day), n, abs(n))
    show("shared course", s, c, f"{len(day)} pairs, {len(np.unique(day))} station-days, {w} weeks")
    # pace
    d = P.read(tables("pace"))
    p = P.pairs(d)
    z, at = P.centred(d, p), d["station_day"]
    gap = abs(P.turn(d["bearing"][p[:, 0]] - d["bearing"][p[:, 1]]))
    A.alike("  shared pace", d, z, p)
    count = np.log([(d["recording"] == r).sum() for r in d["recording"]])
    A.alike("  shared pace, number of whales taken out", d, A.without(d, p, count), p)
    A.alike("  shared pace, number, noise, loudness, clock out", d,
            A.without(d, p, count, d["noise"], d["snr"], np.sin(np.pi * d["hour"] / 12), np.cos(np.pi * d["hour"] / 12)), p)
    A.alike("  shared pace, whales 20 degrees apart or more", d, z, p[gap >= 20])
    A.alike("  shared pace, both slower than 0.45 s", d, P.centred(d, p[(d["pace"][p] > 0.45).all(1)]), p[(d["pace"][p] > 0.45).all(1)])
    B.contrast("near minus far", d, z, p[gap < 90], p[gap >= 90])
    # being together, or only the same day
    c = np.unique(p)
    q = []
    for v in np.unique(at[c]):
        i = c[at[c] == v]
        a, b = (i[k] for k in np.triu_indices(len(i), 1))
        q.append(np.c_[a, b][d["recording"][a] != d["recording"][b]])
    q = np.vstack(q)
    h = abs(d["hour"][q[:, 0]] - d["hour"][q[:, 1]])
    A.alike("  same day, other recording", d, z, q)
    A.alike("  the same, up to 1.5 hours apart", d, z, q[h <= 1.5])
    A.alike("  the same, 1.5 to 6 hours apart", d, z, q[(h > 1.5) & (h <= 6)])
    A.alike("  the same, more than 6 hours apart", d, z, q[h > 6])
    B.contrast("one recording minus same day", d, z, p, q)
    B.contrast("one recording minus same day within 1.5 hours", d, z, p, q[h <= 1.5])
    # level or change
    e, l = np.log(d["early"]), np.log(d["late"])
    k = p[np.isfinite(e + l)[p].all(1)]
    g = np.clip(l - e, -0.3, 0.3)
    A.alike("  level with level, whales heard in both halves", d, P.centred(d, k), k)
    A.alike("  change with change, the same whales", d, g - np.nanmean(g[np.unique(k)]), k)
    m = np.abs(np.log(d["pace"][p[:, 0]]) - np.log(d["pace"][p[:, 1]]))
    rng = np.random.default_rng(0)
    o = [c[(d["season"][c] == d["season"][i]) & (abs(d["hour"][c] - d["hour"][i]) >= P.AWAY)] for i in p[:, 0]]
    o = np.array([abs(np.log(d["pace"][i]) - np.log(d["pace"][rng.choice(j)])) for i, j in zip(p[:, 0], o)])
    print(f"  middle difference in pace: {np.expm1(np.median(m)):.0%} in one recording, {np.expm1(np.median(o)):.0%} for whales of other days. Middle pace {np.median(d['pace'][c]):.2f} s")


if __name__ == "__main__":
    figure(sys.argv[2]) if sys.argv[1:2] == ["figure"] else plant() if sys.argv[1:2] == ["plant"] else main()
