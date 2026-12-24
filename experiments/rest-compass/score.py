"""Do resting humpback whales lie along the magnetic field? See plan.md.

Usage: python3 -I experiments/rest-compass/score.py DIR --count | --planted | --real      (NumPy, pandas, SciPy)
DIR holds the files mnYY_DDDxprh.mat and DiveInfo-mnYY_DDDx.csv of raw_friedlaender_whales.zip.
"""
import glob
import re
import sys

import numpy as np
import pandas as pd
import scipy.io

rng = np.random.default_rng(1)
STATE = {1: "rest", 2: "travel", 3: "exploring", 4: "feeding"}


def load(folder):
    """for each whale and state: magnetic course of the body once a second and the number of the dive"""
    out = {}
    for f in sorted(glob.glob(folder + "/DiveInfo-mn*.csv")):
        t = re.search(r"mn\d\d_\d+[a-z]", f)[0]
        m = scipy.io.loadmat(f"{folder}/{t}prh.mat", variable_names=["Aw", "Mw", "fs"])
        if "Aw" not in m:  # mn09_122b: only the frame of the tag is given, the way it sat on the whale is not
            continue
        fs = float(m["fs"].squeeze())
        k = max(1, int(round(fs)))
        n = len(m["Aw"]) // k * k
        a, b = (np.nanmean(m[x][:n].reshape(-1, k, 3), 1) for x in ("Aw", "Mw"))
        up = a / np.linalg.norm(a, axis=1, keepdims=True)
        b = b / np.linalg.norm(b, axis=1, keepdims=True)
        north = b - (b * up).sum(1, keepdims=True) * up
        north /= np.linalg.norm(north, axis=1, keepdims=True)
        east = np.cross(up, north)  # the course grows clockwise, as `head` of the files does, which holds the declination too
        course = np.arctan2(east[:, 0], north[:, 0])
        level = np.abs(up[:, 0]) < np.sin(np.radians(45))
        d = pd.read_csv(f)
        for s in STATE:
            c, q = [], []
            for i, r in enumerate(d[d.behav_state == s].itertuples()):
                w = np.arange(int(r.start_cue), min(int(r.end_cue), len(course) - 1))
                w = w[level[w] & np.isfinite(course[w])]
                c.append(course[w]), q.append(np.full(len(w), i))
            out[t, s] = np.concatenate(c), np.concatenate(q)
    return out


def axis(c):
    """mean of the doubled angles: a course and its opposite count as one"""
    return np.mean(np.exp(2j * c))


def vtest(v, n=20000):
    """one voice for each whale, along north and south +1, along east and west -1. Chance: axes dealt at random"""
    x = np.mean(np.cos(np.angle(v)))
    z = np.cos(rng.uniform(0, 2 * np.pi, (n, len(v)))).mean(1)
    return x, (1 + np.sum(z >= x)) / (n + 1)


if __name__ == "__main__":
    if "--planted" in sys.argv:
        for w in (8,):
            for sd in (20, 30, 40, 50):
                hit = np.mean([vtest(np.exp(2j * np.radians(rng.normal(0, sd, w))), 1000)[1] < .05 for _ in range(1000)])
                print(f"{w} whales whose resting axes scatter by {sd} degrees round north and south: found in {100 * hit:.0f}%")
        sys.exit()
    D = load(sys.argv[1])
    whales = sorted({t for t, _ in D})
    for s, word in STATE.items():
        v = {t: axis(D[t, s][0]) for t in whales if len(D[t, s][0]) >= 300}
        if "--count" in sys.argv:
            print(word, ", ".join(f"{t} {len(D[t, s][0]) / 60:.0f} min in {len(np.unique(D[t, s][1]))} dives" for t in v))
            continue
        x, p = vtest(np.array(list(v.values())))
        print(f"{'THE VOTE, ' if s == 1 else ''}{word}: {len(v)} whales, along the field {x:+.2f} (-1 across, +1 along), one-sided p {p:.4f}")
        print("   " + ", ".join(f"{t} {np.degrees(np.angle(z)) / 2 % 180:.0f} degrees (strength {abs(z):.2f})" for t, z in v.items()))
    if "--real" in sys.argv:
        # is the axis of rest that of travel in the same whale?
        a = np.array([[axis(D[t, s][0]) for s in (1, 2)] for t in whales])
        print(f"rest against travel of the same whale: {np.mean(np.cos(np.angle(a[:, 0]) - np.angle(a[:, 1]))):+.2f} (+1 the same axis)")
