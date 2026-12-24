"""Try to break the companion test of ../compass-repair/companions.py with other code.

  python3 companions_check.py S06 CODAS.csv     S06 holds the prh files of S06 v2, CODAS.csv is the S19A table

Which sensor of sw14_106b, 114b and 119b has the wrong sign? The two repairs are mirror images. Whales tagged on the same day
swim the same way more often than strangers, so the right repair should agree with the companion. Here the headings are those of
../compass-repair/repair.py, and the clocks are found from calls that two tags share. Written after the first program and its
result were read. Score: +1 the same way, -1 opposite ways, over whole minutes with both whales below a depth.
"""
import csv
import sys
from functools import cache
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "compass-repair"))
import repair

BAD = {"sw14_106b", "sw14_114b", "sw14_119b"}
PAIRS = [p.split() for p in ("sw14_106a sw14_106b", "sw14_114a sw14_114b", "sw14_119a sw14_119b", "sw15_078a sw15_078b", "sw15_078a sw15_078c",
                             "sw15_078b sw15_078c", "sw15_090a sw15_090b", "sw15_091a sw15_091b", "sw15_100a sw15_100b")]


@cache
def course(tag, how):
    """Per second: depth, and the horizontal part of the whale's long axis as a complex number."""
    d = loadmat(FILES[tag])
    if how in ("mag", "acc"):
        repair.repair(d, how)
    pitch, head = (d[k].ravel().astype(float) for k in ("pitch", "head"))
    if how == "mirrored":
        pitch, _, head = repair.angles(d["Aw"] * [1, -1, 1], d["Mw"] * [1, -1, 1])
    v, p, k = np.cos(pitch) * np.exp(1j * head), d["p"].ravel().astype(float), round(float(d["fs"].ravel()[0]))
    n = len(p) // k * k
    return p[:n].reshape(-1, k).mean(1), v[:n].reshape(-1, k).mean(1)


@cache
def clock(a, b):
    """Seconds from the start of a to the start of b: from calls listed on both tags (every gap within 2 ms), else attachment times."""
    a, b = ("sw" + t[5:] for t in (a, b))
    calls, on = {a: [], b: []}, {}
    for r in ROWS:
        if r["Tag"] in calls and r["nClicks"] and float(r["nClicks"]) > 2:
            calls[r["Tag"]].append((np.array([float(r[f"ICI{k}"]) for k in range(1, min(int(float(r["nClicks"])), 41))]), float(r["TsTo"])))
        if r["Tag"] in calls and r["TagOnTime"]:
            on[r["Tag"]] = np.dot([3600, 60, 1], [int(x) for x in r["TagOnTime"].split(":")])
    lag = np.array([s - t for x, s in calls[a] for y, t in calls[b] if len(x) == len(y) and abs(x - y).max() < .002])
    near = max((lag[abs(lag - q) < 1] for q in lag), key=len, default=lag)
    return (float(np.median(near)), f"{len(near)} calls") if len(near) >= 5 else (float(on[b] - on[a]), "attachment")


def minutes(x, y, lag, low, high=9999):
    """Whole minutes with both whales between two depths: their numbers and the mean course of each whale."""
    lag = int(round(lag))
    x, y = [w[max(lag, 0):] for w in x], [w[max(-lag, 0):] for w in y]
    n = min(len(x[0]), len(y[0])) // 60 * 60
    (p, u), (q, v) = ([w[:n].reshape(-1, 60) for w in c] for c in (x, y))
    u, v = u.mean(1), v.mean(1)
    k = np.flatnonzero((np.minimum(p.min(1), q.min(1)) >= low) & (np.maximum(p.max(1), q.max(1)) < high) & np.isfinite(u * v))
    return k, u[k], v[k]


def score(*a):
    k, u, v = minutes(*a)
    return ((u * v.conj()).real.sum() / abs(u * v).sum() if len(k) else np.nan), len(k)


def main():
    print("Score below 100 m for the repair that blames the accelerometer / the magnetometer. For sound pairs: as published / mirrored")
    print("pair                   clock                min   score         by dive: ahead   without one dive the lead is   as high at a wrong time")
    for a, b in PAIRS:
        ways, (lag, source) = ("acc", "mag") if b in BAD else ("published", "mirrored"), clock(a, b)
        x, ys = course(a, "published"), [course(b, w) for w in ways]
        now = [score(x, y, lag, 100) for y in ys]
        k, u, v = minutes(x, ys[0], lag, 100)
        dive = np.cumsum(np.r_[0, np.diff(k) > 5])
        right, wrong, size = (np.bincount(dive, z) for z in ((u * v.conj()).real, (u * v).real, abs(u * v)))
        rest = [((right - wrong).sum() - q) / (size.sum() - s) for q, s in zip(right - wrong, size)]
        turned = []                                             # the companion's own record turned round by 20 minutes or more
        for (p, w), (s, _) in zip(ys, now):
            far = [score(x, (np.roll(p, q), np.roll(w, q)), lag, 100) for q in range(1200, len(p) - 1200, 300)]
            turned.append(np.mean([f >= s for f, m in far if m >= 30]))
        print(f"{a} {b}  {lag:7.1f} {source:11} {now[0][1]:3}   {now[0][0]:+.2f} / {now[1][0]:+.2f}   {(right > wrong).sum():2} of {len(right):2}          "
              f"{min(rest):+.2f} to {max(rest):+.2f}                {turned[0]:4.0%} / {turned[1]:4.0%}")
    faulty = [(a, b, course(a, "published"), course(b, "acc"), course(b, "mag"), clock(a, b)[0]) for a, b in PAIRS if b in BAD]
    print("\nThe same with the clock of the companion moved, minutes")
    for m in (-120, -60, -30, -10, 0, 10, 30, 60, 120):
        print(f"  {m:+4}  " + "   ".join(f"{b[5:]} {score(x, y, g + 60 * m, 100)[0]:+.2f} / {score(x, z, g + 60 * m, 100)[0]:+.2f}" for a, b, x, y, z, g in faulty))
    print("\nThe same between other depths, m, with the number of minutes")
    for low, high in ((20, 9999), (50, 9999), (200, 9999), (400, 9999), (6, 100), (-99, 6)):
        cells = []
        for a, b, x, y, z, g in faulty:
            (acc, n), (mag, _) = score(x, y, g, low, high), score(x, z, g, low, high)
            cells.append(f"{b[5:]} {acc:+.2f} / {mag:+.2f} ({n})" if n else f"{b[5:]} no minutes")
        print(f"  {low:4} to {high:4}  " + "   ".join(cells))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit("--help" not in sys.argv)
    FILES = {f.name[:9]: f for f in Path(sys.argv[1]).rglob("sw*prh*.mat")}
    with open(sys.argv[2], encoding="utf-8", newline="") as f:
        ROWS = list(csv.DictReader(f))
    main()
