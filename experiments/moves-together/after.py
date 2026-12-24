"""Looks after the score, none has a vote.   python3 after.py development|test tracks.pkl [...]

flat range   depth from the echo delay with one constant range per whale, so that a group nearing the recorder cannot fake a common descent
hour out     from every vertical speed the mean of the whales of other recordings of the site within 1.5 hours is taken, scaled by least squares
beyond hour  the pair against the first of the two paired with whales of other recordings within 1.5 hours, on the same station-days"""
import sys

import numpy as np

import moves
from moves import boot, load, pairs, score, vertical

SOUND = vertical.SOUND


def flat(x, lander):
    r = np.median(x["r"])
    path = SOUND * x["lag"]
    return path * (2 * r + path) / (4 * lander), r


def show(label, rows, lag="near", keep=None):
    e, lo, hi, days, n, _ = score(rows, "vertical", lag, keep)
    print(f"{label:44s} {e:+.3f} ({lo:+.3f} to {hi:+.3f})  {n} pairs, {days} station-days")
    return e


def beyond(files, reps=60):
    """per station-day: same recording minus other recordings of the hour, days weigh as in the score"""
    real, draws = pairs(files), [pairs(files, 0, s, (.2, 1.5)) for s in range(reps)]

    def days(rows):
        d = np.array([r["station_day"] for r in rows])
        y, n = [np.array([r[k] for r in rows], float) for k in ("verticalnear", "vertical_nnear")]
        g = np.isfinite(y)
        return {k: ((y * n)[g & (d == k)].sum() / n[g & (d == k)].sum(), n[g & (d == k)].sum()) for k in np.unique(d[g])}
    a, b = days(real), days([r for q in draws for r in q])
    k = [x for x in a if x in b]
    w = np.sqrt([a[x][1] for x in k])
    for label, z in (("same recording, days with both", [a[x][0] for x in k]), ("other recordings of the hour", [b[x][0] for x in k]), ("difference", [a[x][0] - b[x][0] for x in k])):
        e, lo, hi, n = boot(np.array(k), w * z, w)
        print(f"{label:44s} {e:+.3f} ({lo:+.3f} to {hi:+.3f})  {n} station-days")


def main():
    files = load(sys.argv[2:])
    print(sys.argv[1])
    rows = pairs(files)
    show("as planned", rows)
    beyond(files)
    size = {}
    for r in rows:
        size[r["station_day"]] = size.get(r["station_day"], 0) + (r["vertical_nnear"] or 0)
    for d in sorted(size, key=size.get)[-3:]:
        show(f"without {d}", rows, keep=np.array([r["station_day"] != d for r in rows]))
    old = vertical.depths
    vertical.depths = flat
    show("flat range", pairs(load(sys.argv[2:])))
    vertical.depths = old


if __name__ == "__main__":
    main()
