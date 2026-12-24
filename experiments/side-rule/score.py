"""Do humpback whales lie on the right side and go over onto the back by the left? See plan.md.

Usage: python3 -I experiments/side-rule/score.py DIR --count | --planted | --real      (NumPy, SciPy)
DIR holds the files mnYY_DDDxprh.mat of raw_friedlaender_whales.zip. The rolls onto the back are found by the rule of T-1838 (right-handed/score.py).
"""
import glob
import itertools
import re
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

rng = np.random.default_rng(1)
DEEP = 10  # m


def record(path):
    m = scipy.io.loadmat(path, variable_names=["Aw", "p", "fs"])
    if "Aw" not in m:  # only the frame of the tag is given
        return None
    fs = float(m["fs"].squeeze())
    a = np.nan_to_num(m["Aw"].astype(float))
    r = np.arctan2(a[:, 1], a[:, 2])  # plus: the right side is up, the whale lies on its LEFT (Mark Johnson's a2pr.m)
    q = np.arcsin(np.clip(a[:, 0] / np.maximum(np.linalg.norm(a, axis=1), 1e-9), -1, 1))
    k = max(1, int(round(fs / 2)))
    c = sg.sosfiltfilt(sg.butter(2, .5, fs=fs, output="sos"), np.exp(1j * r).view(float).reshape(-1, 2), axis=0)[::k]
    return np.degrees(np.arctan2(c[:, 1], c[:, 0])), np.degrees(q[::k]), np.nan_to_num(m["p"].ravel())[::k]


def overs(r, q, z):
    """side of each passage from upright (within 45 degrees) to upside down (over 135) in one way: +1 by the left side, -1 by the right"""
    out, state, side = [], None, 0
    for i in range(len(r)):
        if z[i] <= DEEP or abs(q[i]) > 60:
            state = None
        elif abs(r[i]) < 45:
            state, side = "up", 0
        elif state == "up" and 45 <= abs(r[i]) <= 135:
            side = np.sign(r[i])
        elif state == "up" and abs(r[i]) > 135:
            if side and np.sign(r[i]) == side:
                out.append(int(side))
            state = "over"
    return np.array(out)


def lies(r, q, z):
    """spells of 3 s or more (2.4 s after rounding to the steps used) on one side, 45 to 135 degrees, that do not go on to the back: +1 on the left side, -1 on the right"""
    s = np.where((z > DEEP) & (np.abs(q) < 60) & (np.abs(r) > 45) & (np.abs(r) < 135), np.sign(r), 0)
    e = np.flatnonzero(np.diff(np.r_[0, s, 0]))
    out = []
    for a, b in zip(e, e[1:]):
        if a < len(s) and s[a] and b - a >= 6 and max(np.abs(r[max(0, a - 1)]), np.abs(r[min(len(r) - 1, b)])) < 135:
            out.append(int(s[a]))
    return np.array(out)


def flips(v):
    v = np.array(v)
    f = np.array(list(itertools.product((1, -1), repeat=len(v)))) if len(v) < 18 else rng.choice([-1, 1], (200000, len(v)))
    return np.mean(f @ v >= v.sum() - 1e-12)


D = {}
for f in sorted(glob.glob(sys.argv[1] + "/mn*prh.mat")):
    t = re.search(r"mn\d\d_\d+[a-z]", f)[0]
    x = record(f)
    if x is None:
        print(t, "no record in the frame of the whale")
        continue
    if np.mean(np.abs(x[0][x[2] > DEEP]) > 135) > .2:  # upside down for a fifth of the time or more: the frame of the whale is in doubt
        print(t, "left out, upside down too often")
        continue
    D[t] = overs(*x), lies(*x)
    if "--count" in sys.argv:
        print(f"{t}: {len(x[0]) * 2 / 5 / 3600:.1f} hours, rolls over {len(D[t][0])}, spells on a side {len(D[t][1])}, deeper than {DEEP} m {100 * np.mean(x[2] > DEEP):.0f}%, upside down {100 * np.mean(np.abs(x[0][x[2] > DEEP]) > 135):.1f}%")
for name, i, sign in (("over onto the back by the LEFT", 0, 1), ("lying on the RIGHT side", 1, -1)):
    v = {t: sign * w[i] for t, w in D.items() if len(w[i]) >= (3 if i == 0 else 10)}
    if "--count" in sys.argv:
        print(f"{name}: {len(v)} whales, {sum(map(len, v.values()))} cases")
    if "--planted" in sys.argv and v:
        for share in (.5, .6, .65, .7):
            hit = 0
            for _ in range(500):
                own = np.clip(rng.normal(share, .1, len(v)), 0, 1)
                hit += flips([2 * np.mean(rng.random(len(w)) < o) - 1 for o, w in zip(own, v.values())]) < .025
            print(f"{name}: a share of {share} is found in {hit / 5:.0f}%", flush=True)
    if "--real" in sys.argv:
        m = [np.mean(w) for w in v.values()]
        print(f"VOTE, {name}: {50 + 50 * np.mean(m):.0f}%, over half on {sum(x > 0 for x in m)} of {len(m)} whales, one-sided p {flips(m):.4f}")
        print("   " + ", ".join(f"{t} {50 + 50 * np.mean(w):.0f}% ({len(w)})" for t, w in v.items()))
