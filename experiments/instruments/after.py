"""Readings without a vote, named in plan.md.    python3 after.py HOURS.csv PACE.csv COURSE.csv

1. Earlier whales at least 60 degrees away and at most 45 minutes before.
2. Two whales of one recording, surely two: the pace of the others in the first half foretells the pace of a whale in the second half.
3. Added after the score: likeness of two whales by the angle between them. 0 no relation, about 1 the same.

Corrected on 2026-12-24: two rows of one recording are not surely two whales, one that pauses gives two. together.py has whales heard at the same time."""
import sys

import numpy as np

import forecast as f


def halves(path, H):
    D, out = f.read(path), []
    for n, s in enumerate(sorted(set(D["season"]))):
        d = {k: v[D["season"] == s] for k, v in D.items()}
        F, ok = f.instruments(d, {k: v[H["season"] == s] for k, v in H.items() if k != "season"})
        first, second = np.log(d["early"]), np.log(d["late"])
        centre = np.nanmean(np.r_[first, second])
        others = np.array([[r == q and i != j and abs((d["bearing"][i] - d["bearing"][j] + 180) % 360 - 180) >= 12 for j, q in enumerate(d["recording"])] for i, r in enumerate(d["recording"])])
        others &= np.isfinite(first)
        early = np.array([(first[k] - centre).mean() if k.any() else np.nan for k in others])
        m = ok & np.isfinite(early) & np.isfinite(second)
        if m.sum() < 5:
            continue
        week = (d["hour"][m] // 168).astype(int)
        i = np.unique(week, return_inverse=True)[1]
        w = 1 / np.sqrt(np.bincount(i))[i]
        less = lambda x: x[m] - np.average(x[m], 0, w)
        out.append(dict(y=less(second) / second[m].std(), early=early[m] / second[m].std(), F={k: less(v) for k, v in F.items()}, week=week * 10 + n, season=np.full(m.sum(), s)))
    F = {k: np.concatenate([o["F"][k] for o in out]) for k in out[0]["F"]}
    return {k: np.concatenate([o[k] for o in out]) for k in ("y", "early", "week", "season")}, F


def by_angle(path, what):
    D = f.read(path)
    y = D["z"].copy() if what == "course" else np.log(D["pace"])
    for s in set(D["season"]):
        m = D["season"] == s
        y[m] = (y[m] - (0 if what == "course" else y[m].mean())) / y[m].std()
    h, n = D["hour"], np.arange(len(y))
    week = (h // 168).astype(int) * 10 + np.unique(D["season"], return_inverse=True)[1]
    gap, a = h[:, None] - h, abs((D["bearing"][:, None] - D["bearing"] + 180) % 360 - 180)
    c = np.cos(np.radians(a)) if what == "course" else np.ones(a.shape)
    site = D["season"][:, None] == D["season"]
    for name, when in (("same recording", (D["recording"][:, None] == D["recording"]) & (n[:, None] > n)), ("0.2 to 1.5 hours", site & (gap >= f.LO) & (gap <= f.HI))):
        for lo, hi in ((12, 30), (30, 60), (60, 181)):
            i, j = np.nonzero(when & (a >= lo) & (a < hi))
            u, k = np.unique(week[i], return_inverse=True)
            w = 1 / np.sqrt(np.bincount(k))
            p, q = w * np.bincount(k, y[i] * y[j] * c[i, j]), w * np.bincount(k, c[i, j] ** 2)
            r = np.random.default_rng(0).integers(len(u), size=(f.REPS, len(u)))
            x = np.percentile(p[r].sum(1) / q[r].sum(1), [2.5, 97.5])
            print(f"   {what:7s} {name:17s} {lo:3d} to {min(hi, 180):3d} degrees  {p.sum() / q.sum():+.2f} ({x[0]:+.2f} to {x[1]:+.2f})  {len(i)} pairs, {len(u)} weeks")


if __name__ == "__main__":
    H = f.read(sys.argv[1])
    print("1. EARLIER WHALES 60 DEGREES AWAY OR MORE, 12 TO 45 MINUTES BEFORE. 95% intervals")
    for what, path in zip(("pace", "course"), sys.argv[2:4]):
        f.show(what, *f.table(path, H, what, hi=0.75, apart=60.0), level=95)
    print("2. ONE RECORDING, THE OTHERS IN THE FIRST HALF, A WHALE IN THE SECOND. 95% intervals")
    f.show("pace", *halves(sys.argv[2], H), level=95)
    print("3. LIKENESS BY THE ANGLE BETWEEN TWO WHALES. 95% intervals")
    for what, path in zip(("pace", "course"), sys.argv[2:4]):
        by_angle(path, what)
