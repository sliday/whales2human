"""When does a sperm whale make which type of call? Usage: score.py S19A.csv S06_DIR S06_NEW_DIR      (NumPy, SciPy)

Calls of tag wearers with their type, depth, tilt of the nose and vertical speed. Way down: nose more than 45 degrees down and sinking faster
than 0.5 m/s, over 20 s around the call. Way up: the same upward. A call that two tags credit to their own wearer is left out on both.
"""
import collections
import csv
import glob
import re
import sys

import numpy as np
import scipy.io

rng = np.random.default_rng(1)
OFF = 30625  # s, the tag of sw14_106a came off here and floated up, T-298


def load():
    calls = collections.defaultdict(list)
    with open(sys.argv[1]) as f:
        r = csv.reader(f)
        head = next(r)
        n, g = head.index("nClicks"), head.index("ICI1")
        name = head.index("Name") if "Name" in head else None
        for x in r:
            if x[4] == "1.0" and not (x[0][2:] == "106a" and float(x[1]) > OFF):
                who = x[name] if name else next((v for v in x if re.fullmatch(r"[A-Z][A-Z ]{3,}", v)), "")
                calls[x[0][2:].lstrip("0")].append((float(x[1]), x[3], who, int(float(x[n])), np.array([float(e or 0) for e in x[g:g + 12]])))
    double = set()
    for a in calls:
        for b in calls:
            if a < b and a[:-1] == b[:-1]:
                m = [(i, j, y[0] - x[0]) for i, x in enumerate(calls[a]) for j, y in enumerate(calls[b]) if x[3] == y[3] and np.abs(x[4] - y[4]).max() < .003]
                if m:
                    o = np.array([d for *_, d in m])
                    best = max(o, key=lambda d: (np.abs(o - d) < 3).sum())
                    if (np.abs(o - best) < 3).sum() >= 3:
                        for i, j, d in m:
                            if abs(d - best) < 3:
                                double |= {(a, i), (b, j)}
    rows = []
    for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
        t = re.search(r"sw\d\d_(\d+[a-z])", f)[1].lstrip("0")
        if t not in calls:
            continue
        m = scipy.io.loadmat(f, variable_names=["pitch", "p", "fs"])
        fs = float(m["fs"].squeeze())
        q, z = (np.nan_to_num(m[k].ravel()) for k in ("pitch", "p"))
        dive = np.cumsum(np.r_[0, np.diff((z > 30).astype(int)) == 1])
        for i, (s, k, who, *_ ) in enumerate(calls[t]):
            j, w = int(s * fs), int(10 * fs)
            if (t, i) in double or j < w or j + w >= len(z):
                continue
            tilt, v = np.degrees(np.median(q[j - w:j + w])), (z[j + w] - z[j - w]) / 20
            way = "down" if tilt < -45 and v > .5 else "up" if tilt > 45 and v < -.5 else "other"
            rows.append((t, who, k, z[j], tilt, v, way, dive[j], s))
    return rows, len(double)


if __name__ == "__main__":
    R, lost = load()
    print(f"{len(R)} calls of {len({r[0] for r in R})} tags, {len({r[1] for r in R})} whales; {lost} calls credited to two wearers left out")
    share = lambda v, w: 100 * np.mean([r[6] == w for r in v]) if v else np.nan
    print("type: calls, tags, median depth and tilt, share on the way down, up")
    for k, n in collections.Counter(r[2] for r in R).most_common(12):
        v = [r for r in R if r[2] == k]
        print(f"   {k:6} {n:4} {len({r[0] for r in v}):3}   {np.median([r[3] for r in v]):4.0f} m {np.median([r[4] for r in v]):+4.0f}   down {share(v, 'down'):3.0f}%  up {share(v, 'up'):3.0f}%")
    print("by tag and whale: calls on the way down | all others, commonest types")
    for t in sorted({r[0] for r in R}):
        a, b = ([r[2] for r in R if r[0] == t and (r[6] == "down") == w] for w in (True, False))
        c = lambda v: " ".join(f"{k} {n}" for k, n in collections.Counter(v).most_common(3))
        print(f"   {t:5} {next(r[1] for r in R if r[0] == t):9} {len(a):3}: {c(a):28} | {len(b):3}: {c(b)}")
    print("same depth, 60 to 250 m, by the way: " + "; ".join(f"{w} {len(v)} calls, 5R1 {100 * np.mean([r[2] == '5R1' for r in v]):.0f}%, 1+1+3 {100 * np.mean([r[2] == '1+1+3' for r in v]):.0f}%, on {len({r[0] for r in v})} tags" for w in ("down", "up", "other") if (v := [r for r in R if 60 < r[3] < 250 and r[6] == w])))
    # whales that use both types: how much likelier is the way down for 5R1? whales as units
    d = {}
    for who in {r[1] for r in R}:
        x, y = ([r[6] == "down" for r in R if r[1] == who and r[2] == k] for k in ("5R1", "1+1+3"))
        if len(x) >= 3 and len(y) >= 3:
            d[who] = np.mean(x) - np.mean(y)
    v = np.array(list(d.values()))
    print("share on the way down, 5R1 less 1+1+3, whales with 3 calls of each: " + ", ".join(f"{k} {100 * x:+.0f}" for k, x in d.items()) + f"; mean {100 * v.mean():+.0f} points, all of one sign: exact two-sided p {2 / 2 ** len(v):.3f}" if (v > 0).all() else str(d))
    # dives as units: types of whole dives dealt anew among the dives of a tag
    unit = collections.defaultdict(list)
    for r in R:
        if r[2] in ("5R1", "1+1+3"):
            unit[r[0], int(r[8] // 300)].append(r)  # five minutes hang together
    keys = list(unit)
    way = np.array([np.mean([r[6] == "down" for r in unit[k]]) for k in keys])
    typ = np.array([np.mean([r[2] == "5R1" for r in unit[k]]) for k in keys])
    tag = np.array([k[0] for k in keys])
    c = lambda x: x - np.array([x[tag == t].mean() for t in tag])
    real = c(way) @ c(typ)
    z = []
    for _ in range(20000):
        o = np.arange(len(keys))
        for t in set(tag):
            i = np.flatnonzero(tag == t)
            o[i] = rng.permutation(i)
        z.append(c(way) @ c(typ[o]))
    print(f"stretches of five minutes, {len(keys)}: types dealt anew among the stretches of a tag, one-sided p {(1 + np.sum(np.array(z) >= real - 1e-9)) / 20001:.5f}")
    # the later dates of F04, from 1 April 2015
    late = [r for r in R if r[0] in ("91a", "91b", "97a", "100a", "100b", "103a", "115b", "133a", "133b", "134a")]
    print("later dates of F04, share on the way down: " + "; ".join(f"{who} 5R1 {100 * np.mean(x):.0f}% of {len(x)}, 1+1+3 {100 * np.mean(y):.0f}% of {len(y)}" for who in sorted({r[1] for r in late}) if len(x := [r[6] == "down" for r in late if r[1] == who and r[2] == "5R1"]) >= 3 and len(y := [r[6] == "down" for r in late if r[1] == who and r[2] == "1+1+3"]) >= 3))
