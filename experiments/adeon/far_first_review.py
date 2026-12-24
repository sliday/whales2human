"""Checks made after the review of #1976, from the tables, a minute.    python3 far_first_review.py

1. Which side: same-side and opposite-side pairs of the planned tests.   2. The planned tests with and without Hatteras.
3. Whales of the same recorder but another recording, by hours apart. The two are at least 12 degrees apart, as in a planned pair."""
import datetime as dt

import numpy as np

import far

LAST = dict(vac="20181112", hat="20181111", jax="20181107", chb="20181030")
GAPS = ((0.05, 2), (2, 6), (6, 24), (24, 72), (72, 240), (240, 1e9))


def show(name, day, c, a, b):
    if len(day) < 5:
        return print(f"  {name:34s} only {len(day)} pairs")
    s, (lo, hi), N, M = far.agree(day, c, a, b)
    print(f"  {name:34s} {s:+.2f} ({lo:+.2f} to {hi:+.2f})  {len(day)} pairs, {(M > 0).sum()} station-days")


def when(name):
    return dt.datetime.strptime(name.split(".")[1][:15], "%Y%m%dT%H%M%S").timestamp() / 3600


def hours(files, station):
    """every two whales of one recorder in different recordings: hours apart, day of the first, product"""
    w = [(k[0].split(".")[0], when(k[0]), k[1], x[:, 1].mean(), far.drift(x)[0]) for k, v in files.items() if k[1].startswith(station) for x in v if len(x) >= 4]
    rows = []
    for i, p in enumerate(w):
        for q in w[:i]:
            if p[0] == q[0] and p[1] != q[1] and abs(far.turn(p[3] - q[3])) >= far.APART:
                rows.append((p[2], abs(p[1] - q[1]), np.cos(np.radians(p[3] - q[3])), p[4], q[4]))
    return np.array([r[0] for r in rows]), np.array([r[1:] for r in rows], float)


def main():
    read = lambda f: far.read(f)[0]
    first = {k: v for k, v in read("far-first-test.csv.gz").items() if k[1][3:] <= LAST[k[1][:3]]}
    spent = set(open("far-spent.csv").read().split())
    print("side of the recorder")
    seasons = dict(first=first, second=read("far-test.csv.gz"), third=read("far-development.csv.gz"))
    for name, f in seasons.items():
        day, x = far.pairs(f)
        c, a, b = x.T[:3]
        print(name, len(day), "pairs. Same side (cos > .5)", (c > .5).sum(), "across", (abs(c) <= .5).sum(), "opposite", (c < -.5).sum())
        for label, k in (("same side", c > .5), ("across or opposite", c <= .5), ("opposite side", c < -.5)):
            show(label, day[k], c[k], a[k], b[k])
    for station in ("hat", "vac"):
        print(f"{station}: whales of other recordings, by hours apart")
        for name, f in seasons.items():
            day, x = far.pairs({k: v for k, v in f.items() if k[1].startswith(station)})
            if len(day):
                show(f"{name}, same recording", day, *x.T[:3])
            d, y = hours(f, station)
            for lo, hi in GAPS:
                k = (y[:, 0] >= lo) & (y[:, 0] < hi) if len(d) else np.zeros(0, bool)
                if k.sum():
                    show(f"{name}, {lo:g} to {hi:g} h", d[k], *y[k, 1:].T)


if __name__ == "__main__":
    main()
