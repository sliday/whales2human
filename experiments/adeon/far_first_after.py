"""After the score of 2017-2018: what else could have given it? Nothing here votes.

    python3 far_first_after.py ghosts far-first-test.csv.gz far-first-ghosts.csv WORK [WORK ...]     needs the click tables of scan.py
    python3 far_first_after.py tables                                                             all other numbers of the page, from the tables, a minute
    python3 far_first_after.py figure far-first.png

ghosts: is one whale of a pair only a second direction of the other? Its clicks would then follow at a steady lag. For every pair the lag from each click
of one whale to the nearest click of the other, and how often it stays within 20 ms from one click to the next. The same after one whale's clicks are moved by 7 to 40 s shows what chance gives."""
import csv
import pickle
import sys
from pathlib import Path

import numpy as np

import far
import far_first
import lander


def held(a, b, near=0.02, reach=1.5):
    """Share of neighbouring clicks of a (0.2 to 3 s apart) whose lag to the nearest click of b changes by less than 20 ms"""
    if len(a) < 6 or len(b) < 6:
        return np.nan, 0
    i = np.clip(np.searchsorted(b, a), 1, len(b) - 1)
    lag = np.where(abs(b[i] - a) < abs(b[i - 1] - a), b[i] - a, b[i - 1] - a)
    ok = (np.diff(a) > 0.2) & (np.diff(a) < 3) & (abs(lag[1:]) < reach) & (abs(lag[:-1]) < reach)
    return ((abs(np.diff(lag)) < near) & ok).sum() / max(ok.sum(), 1), int(ok.sum())


def ghosts(table, out, works):
    files = far.read(table)[0]
    works = [Path(w) for w in works]
    where = {p.stem: p for w in works for p in (w / "clicks").glob("*.npz")}
    cal = {w: pickle.load(open(w / "far.pkl", "rb"))["cal"] for w in works}
    day, x = far.pairs(files)
    rows, k = [], 0
    for key, whales in files.items():
        n = len(far.pairs({key: whales})[0])
        if not n:
            continue
        p = where[key[0]]
        c = cal[p.parent.parent]
        with np.load(p) as z:
            d, u = lander.directions(z["d"], c, 11.8)
        t, az = d[:, 0].astype(float), lander.azel(u, c["up"])[0]
        for i, a in enumerate(whales):
            for b in whales[:i]:
                if not len(far.pairs({key: [b, a]})[0]):
                    continue
                lo, hi = max(a[0, 0], b[0, 0]) - far.WINDOW / 2, min(a[-1, 0], b[-1, 0]) + far.WINDOW / 2
                ts = []
                for w in (a, b):
                    m = (t >= lo) & (t <= hi) & (abs(far.turn(az - np.interp(t, w[:, 0], w[:, 1]))) < far.HALF)
                    s = np.sort(t[m])
                    ts.append(s[np.r_[True, np.diff(s) > 0.12]] if len(s) else s)
                share, count = held(*ts)
                back, _ = held(*ts[::-1])
                span = hi - lo
                null = [max(held(ts[0], np.sort((ts[1] - lo + s) % span + lo))[0], held(np.sort((ts[1] - lo + s) % span + lo), ts[0])[0]) for s in np.linspace(7, min(40, span - 7), 60)]
                rows.append((key[0], day[k], x[k, 0], max(share, back), np.nanpercentile(null, 95), count, *x[k, 1:3]))
                k += 1
    assert k == len(day)
    with open(out, "w") as f:
        f.write("recording,station_day,cosine,lag_held,chance_95,clicks\n")
        f.writelines(f"{r[0]},{r[1]},{r[2]:.3f},{r[3]:.3f},{r[4]:.3f},{r[5]}\n" for r in rows)


def first():
    return far_first.until(far.read(far_first.HERE / "far-first-test.csv.gz")[0], far_first.LAST_FIRST)


def seasons():
    return {"2017-2018": first(), "2018-2019": far_first.until(far.read(far_first.HERE / "far-test.csv.gz")[0], far_first.LAST_TEST), "2019-2020": far.read(far_first.HERE / "far-development.csv.gz")[0]}


def tables():
    files = first()
    day, x = far.pairs(files)
    rows = list(csv.DictReader(open(far_first.HERE / "far-first-ghosts.csv")))
    h, chance = (np.array([float(r[k]) for r in rows]) for k in ("lag_held", "chance_95"))
    assert [r["station_day"] for r in rows] == list(day)
    print(f"One whale in two directions? The lag is held in {np.median(h):.0%} of clicks (median of {len(h)} pairs), at most {h.max():.0%}. 95% of chance below {np.median(chance):.0%}")

    def line(name, keep):
        s, q, N, _ = far.agree(day[keep], *x[keep, :3].T)
        print(f"  {name:44s} {s:+.2f} ({q[0]:+.2f} to {q[1]:+.2f})  {keep.sum()} pairs, {len(N)} station-days")
    line("lag held no more often than chance", h <= chance)
    gap = abs(far.turn(x[:, 3] - x[:, 4]))
    print("Whales close together in direction?")
    for lo, hi in ((12, 20), (20, 30), (30, 180)):
        line(f"{lo} to {hi} degrees apart", (gap >= lo) & (gap < hi))
    print("A recorder that turns moves all whales at the same rate")
    for name, f in seasons().items():
        z = np.array(list(rates(f)))
        print(f"  {name}: two whales differ by more than two errors in {(abs(z) > 2).mean():.0%} of {len(z)} pairs, 5% expected")
    print("Sperm whales? Rhythm of the whales in the test")
    r = list(csv.DictReader(open(far_first.HERE / "far-first-whales.csv")))
    for site in ("hat", "jax", "chb", "vac"):
        i = np.array([float(w["interval_s"]) for w in r if w["station_day"].startswith(site)])
        print(f"  {site}: {len(i)} whales, middle interval {np.nanmedian(i):.2f} s, 80% from {np.nanpercentile(i, 10):.2f} to {np.nanpercentile(i, 90):.2f} s")
    print("Site by site in three seasons, all days")
    everything = {}
    for name, f in seasons().items():
        print(name)
        everything |= f
        for site in ("hat", "jax", "vac", "chb"):
            far.line(site, {k: v for k, v in f.items() if k[1].startswith(site)})
    print("all")
    for site in ("hat", "jax", "vac", "chb"):
        far.line(site, {k: v for k, v in everything.items() if k[1].startswith(site)})


def rates(files):
    """difference of the two drifts of a pair in degrees per minute, divided by its error"""
    for whales in files.values():
        for i, a in enumerate(whales):
            for b in whales[:i]:
                if not len(far.pairs({("", ""): [b, a]})[0]):
                    continue
                lo, hi, s, e = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0]), [], []
                for w in (a, b):
                    w = w[(w[:, 0] >= lo) & (w[:, 0] <= hi)]
                    t = (w[:, 0] - w[:, 0].mean()) / 60
                    s.append((t @ w[:, 1]) / (t @ t))
                    r = w[:, 1] - w[:, 1].mean() - s[-1] * t
                    e.append(2 * max((r @ r) / max(len(t) - 2, 1), 0.05 ** 2) / (t @ t))
                yield (s[0] - s[1]) / np.sqrt(sum(e))


def figure(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    spent = {r["station_day"] for r in csv.DictReader(open(far_first.HERE / "far-spent.csv"))}
    s = seasons()
    unread = {k: v for k, v in s["2018-2019"].items() if k[1] not in spent}
    site = lambda files, name: {k: v for k, v in files.items() if k[1].startswith(name)}
    groups = [("Four sites together", [("2018-2019, first planned test", unread, True), ("2017-2018, second planned test", s["2017-2018"], True)]),
              ("Hatteras, all days", [(k, site(v, "hat"), False) for k, v in s.items()]),
              ("Virginia canyons, all days", [(k, site(v, "vac"), False) for k, v in s.items() if k != "2017-2018"])]
    fig, ax = plt.subplots(figsize=(8, 4.6), dpi=200)
    ink, soft, blue, orange = "#1f2328", "#59636e", "#257de0", "#f47230"
    y = 0.0
    for title, group in groups:
        ax.text(-0.95, y, title, color=ink, fontsize=9.5, fontweight="bold", va="center", ha="left")
        y -= 0.85
        for label, files, planned in group:
            day, x = far.pairs(files)
            v, (lo, hi), N, _ = far.agree(day, *x[:, :3].T)
            c = orange if planned else blue
            ax.plot([lo, hi], [y, y], color=c, lw=2, solid_capstyle="round")
            ax.plot(v, y, "o", color=c, ms=9, mec="white", mew=1.5)
            ax.text(1.2, y, f"{v:+.2f}", color=ink, fontsize=9.5, va="center", ha="right", fontweight="bold" if planned else None)
            ax.text(1.42, y, f"{len(N)} days", color=soft, fontsize=9, va="center", ha="right")
            ax.text(-0.95, y, label, color=ink if planned else soft, fontsize=9.5, va="center", ha="left")
            y -= 0.85
        y -= 0.35
    ax.axvline(0.0, color="#c5cbd1", lw=1, ymin=0.02, ymax=0.97, zorder=0)
    ax.set_xlim(-0.97, 1.43)
    ax.set_ylim(y + 0.6, 0.6)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0\nno relation", "0.25", "0.5", "0.75", "1\nalways the same way"], color=soft, fontsize=9)
    ax.set_xlabel("Do two whales swim the same way? Score, with its 95% interval over days", color=soft, fontsize=9, x=0.6)
    ax.set_yticks([])
    ax.tick_params(length=0)
    for k in ax.spines.values():
        k.set_visible(False)
    fig.tight_layout()
    fig.savefig(out)


if __name__ == "__main__":
    ghosts(sys.argv[2], sys.argv[3], sys.argv[4:]) if sys.argv[1] == "ghosts" else figure(sys.argv[2]) if sys.argv[1] == "figure" else tables()
