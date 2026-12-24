"""Do sperm whales roll over by a preferred side? See plan.md.

Usage: python3 -I experiments/right-handed/score.py S06_DIR S06_NEW_DIR --count | --planted | --real      (NumPy, SciPy)
"""
import pathlib
import re
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

WHALE = {"14_106a": "FRUIT", "14_106b": "SOURSOP", "14_114a": "SOPH", "14_114b": "JOCASTA", "14_119a": "SALLY", "14_119b": "TBB", "15_061b": "ATWOOD", "15_078a": "FORK",
         "15_078b": "NALGENE", "15_078c": "TWEAK", "15_085a": "FORK", "15_090a": "PINCHY", "15_090b": "FORK", "15_091a": "TBB", "15_091b": "SAM", "15_097a": "TBB",
         "15_100a": "LAIUS", "15_100b": "SOPH", "16_103a": "UNID", "16_133a": "JOCASTA", "16_134a": "LAIUS"}  # the rest have no name in S19A
rng = np.random.default_rng(1)


def overs(path):
    """(dive, side) of each passage from upright (roll within 45 degrees) to upside down (over 135), deeper than 100 m"""
    m = scipy.io.loadmat(path, variable_names=["pitch", "roll", "p", "fs"])
    fs = float(m["fs"].squeeze())
    k = max(1, int(round(fs / 2)))
    r, q, z = (np.nan_to_num(m[x].ravel()) for x in ("roll", "pitch", "p"))
    c = sg.sosfiltfilt(sg.butter(2, .5, fs=fs, output="sos"), np.exp(1j * r).view(float).reshape(-1, 2), axis=0)[::k]
    r, q, z = np.degrees(np.arctan2(c[:, 1], c[:, 0])), np.degrees(q[::k]), z[::k]
    deep = z > 100
    dive = np.cumsum(np.r_[0, np.diff(deep.astype(int)) == 1])
    out, state, side = [], None, 0
    for i in range(len(r)):
        if not deep[i] or abs(q[i]) > 60:  # roll has no meaning when the nose points up or down
            state = None
        elif abs(r[i]) < 45:
            state, side = "up", 0
        elif state == "up" and 45 <= abs(r[i]) <= 135:
            side = np.sign(r[i])
        elif state == "up" and abs(r[i]) > 135:
            if side and np.sign(r[i]) == side:
                out.append((dive[i], int(side)))
            state = "over"
    return out


def load():
    data = {}
    for d in sys.argv[1:3]:
        for f in pathlib.Path(d).glob("sw*prh*.mat"):
            tag = re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]
            e = overs(f)
            if len(e) >= 10:
                data[tag] = np.array(e)
    return dict(sorted(data.items()))


def whales(data):
    out = {}
    for t, e in data.items():
        out.setdefault(WHALE.get(t, t), []).append(e[:, 1].mean())
    return {k: np.mean(v) for k, v in out.items()}


def crowd(x):
    """Mean over whales, two-sided p by sign flips"""
    x = np.array(list(x.values()))
    z = rng.choice([-1, 1], (20000, len(x))) @ x
    return x.mean(), (1 + (np.abs(z) >= abs(x.sum()) - 1e-12).sum()) / 20001


def own(data, n=4000):
    """Do tags differ more than dives dealt out at random? Spread of the tag means, with the number of dives kept"""
    dives = [[e[e[:, 0] == d, 1] for d in np.unique(e[:, 0])] for e in data.values()]
    size = [len(d) for d in dives]
    s, m = np.array([x.sum() for d in dives for x in d], float), np.array([len(x) for d in dives for x in d], float)
    cut = np.r_[0, np.cumsum(size)[:-1]]
    f = lambda o: np.average((np.add.reduceat(s[o], cut) / np.add.reduceat(m[o], cut) - s.sum() / m.sum()) ** 2, weights=np.add.reduceat(m[o], cut))
    real = f(np.arange(len(s)))
    null = np.array([f(rng.permutation(len(s))) for _ in range(n)])
    return np.sqrt(real), np.sqrt(null.mean()), (1 + (null >= real).sum()) / (1 + n)


if __name__ == "__main__":
    data = load()
    print(f"tags {len(data)}, whales {len(whales(data))}, rolls over {sum(map(len, data.values()))}, dives {sum(len(np.unique(e[:, 0])) for e in data.values())}, by tag " + ", ".join(f"{t[3:]} {len(e)}" for t, e in data.items()))
    if "--planted" in sys.argv:
        for shift, spread, word in ((0, 0, "no side"), (.1, 0, "all whales 55 to 45"), (.2, 0, "all whales 60 to 40"), (0, .2, "each its own, spread 10 points"), (0, .4, "each its own, spread 20 points")):
            a = b = 0
            for _ in range(200):
                bias = {w: np.clip(shift + spread * rng.normal(), -.9, .9) for w in whales(data)}
                fake = {t: np.c_[e[:, 0], np.where(rng.random(len(e)) < (1 + bias[WHALE.get(t, t)]) / 2, 1, -1)] for t, e in data.items()}
                a += crowd(whales(fake))[1] < .025
                b += own(fake, 200)[2] < .025
            print(f"{word}: test 1 finds {a / 200:.2f}, test 2 {b / 200:.2f}", flush=True)
    if "--real" in sys.argv:
        w = whales(data)
        v, p = crowd(w)
        print(f"1. all whales: {50 + 50 * v:.1f}% by the positive side, whales over half {sum(x > 0 for x in w.values())} of {len(w)}, two-sided p {p:.4f}")
        a, b, p = own(data)
        print(f"2. own side: spread of the tags {50 * a:.1f} points, dives dealt at random {50 * b:.1f}, p {p:.4f}")
        print("   by tag, % positive: " + ", ".join(f"{t[3:]} {WHALE.get(t, '?')} {50 + 50 * e[:, 1].mean():.0f} ({len(e)})" for t, e in data.items()))
        name = [WHALE.get(t, t) for t in data]
        x = np.array([e[:, 1].mean() for e in data.values()])
        same = np.array([[i < j and a == b for j, b in enumerate(name)] for i, a in enumerate(name)])
        gap = np.abs(x[:, None] - x[None])
        null = []
        for _ in range(5000):
            o = rng.permutation(len(x))
            null.append(gap[np.ix_(o, o)][same].mean())
        print(f"   the same whale on two tags ({same.sum()} pairs): differ by {50 * gap[same].mean():.1f} points, any two tags {50 * np.mean(null):.1f}, p {np.mean(np.array(null) <= gap[same].mean()):.4f}")
