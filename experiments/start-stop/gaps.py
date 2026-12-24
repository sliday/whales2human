"""Made after the review of #2069. A stop and a start 90 to 180 degrees apart: one whale that passes the recorder, or two?

    python3 gaps.py        from hunts.csv

For every such pair by the seconds between them: height above the horizon, difference in level. The control sets the stop against starts of other
recordings of the same recorder and length, as many draws as there are pairs times 200."""
import csv

import numpy as np

import hunts as H
import others as O
import start_stop as T


def read():
    R = {}
    for r in csv.DictReader(open(T.HERE / "hunts.csv")):
        day, nec = r["recording"].split(".")[1][:8], len(r["recorder"]) == 4
        week = ("NEC" if nec else r["recorder"][:3]) + str(int(np.datetime64(f"{day[:4]}-{day[4:6]}-{day[6:]}").astype(int)) // 7)
        e = [(int(i), k, int(s), float(c), float(h), float(v)) for i, c, k, s, h, v in (x.split(":") for x in r["events"].split()) if float(h) < O.STEEP]
        R.setdefault((r["recorder"], round(int(r["steps_of_5s"]) / 2)), []).append((week, r["recording"], e))
    return R


def main(lo=90, hi=181):
    X, Z, weeks = [], [], {}
    rng = np.random.default_rng(0)
    for Q in read().values():
        pool = [(n, x) for n, (_, _, e) in enumerate(Q) for x in e if x[1] == "start"]
        for n, (week, name, e) in enumerate(Q):
            for i, k, p, g, h, v in e:
                if k != "stop":
                    continue
                for j, l, q, g2, h2, v2 in e:
                    if l == "start" and i != j and lo <= abs(T.turn(g - g2)) < hi:
                        X.append((5 * (q - p), max(h, h2), abs(v - v2), abs(T.turn(g - g2)), week.startswith("NEC"), len(weeks.setdefault(week, week)) and list(weeks).index(week)))
                far = [x for m, x in pool if m != n and lo <= abs(T.turn(g - x[3])) < hi]
                for m in rng.integers(len(far), size=20) if far else ():
                    x = far[m]
                    Z.append((5 * (x[2] - p), max(h, x[4]), abs(v - x[5]), abs(T.turn(g - x[3]))))
    X, Z = np.array(X, float), np.array(Z, float)
    print(f"{len(X)} pairs of a stop and a start {lo} to 180 degrees apart in one recording")
    for name, a, b in (("start 20 to 55 s after the stop", 20, 56), ("start 20 to 55 s before the stop", -55, -19), ("60 to 235 s after", 60, 236), ("60 to 235 s before", -235, -59)):
        m, c = (X[:, 0] >= a) & (X[:, 0] < b), (Z[:, 0] >= a) & (Z[:, 0] < b)
        f = lambda Y, k: f"height of the higher one {np.median(Y[k, 1]):.0f} degrees, 20 or more {np.mean(Y[k, 1] >= 20):.0%}, level within 1 dB {np.mean(Y[k, 2] < 1):.0%}, 2 dB {np.mean(Y[k, 2] < 2):.0%}, middle angle {np.median(Y[k, 3]):.0f}"
        print(f"  {name:34s} {m.sum():4d} pairs: {f(X, m)}")
        print(f"  {'other recordings':34s} {c.sum():4d} draws: {f(Z, c)}")
    print("The same on both sides of the two tests, and by week")
    for name, k in (("Northeast Channel", X[:, 4] == 1), ("the 30 other recorders", X[:, 4] == 0)):
        after, before = k & (X[:, 0] >= 20) & (X[:, 0] < 56), k & (X[:, 0] <= -20) & (X[:, 0] > -56)
        d = np.array([(after & (X[:, 5] == w)).sum() - (before & (X[:, 5] == w)).sum() for w in np.unique(X[k, 5])])
        g = np.random.default_rng(0).integers(len(d), size=(4000, len(d)))
        lo_, hi_ = np.percentile(d[g].sum(1), [2.5, 97.5])
        print(f"  {name}: {after.sum()} after, {before.sum()} before, difference {d.sum()} ({lo_:.0f} to {hi_:.0f}), {len(d)} weeks")
    print("Pairs within a minute when both whales are low above the horizon")
    for top in (30, 20, 10, 5):
        n = m = 0
        k = X[:, 1] < top
        n, m = (k & (X[:, 0] >= 5) & (X[:, 0] < 60)).sum(), (k & (X[:, 0] <= -5) & (X[:, 0] > -60)).sum()
        print(f"  under {top:2d} degrees: start after stop {n}, before {m}")


if __name__ == "__main__":
    main()
