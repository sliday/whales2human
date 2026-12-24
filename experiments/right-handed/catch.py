"""Third plan: is the left side the side of the catch? Usage: catch.py S06_DIR S06_NEW_DIR clall.txt --count | --real

A break in the usual clicks of 2 to 30 s, with even clicking before it, holds a buzz in most cases or a pause.
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(6)


def overs(path):
    """As in score.py, with the second at which the whale leaves upright"""
    m = scipy.io.loadmat(path, variable_names=["pitch", "roll", "p", "fs"])
    fs = float(m["fs"].squeeze())
    k = max(1, int(round(fs / 2)))
    r, q, z = (np.nan_to_num(m[x].ravel()) for x in ("roll", "pitch", "p"))
    c = sg.sosfiltfilt(sg.butter(2, .5, fs=fs, output="sos"), np.exp(1j * r).view(float).reshape(-1, 2), axis=0)[::k]
    r, q, z = np.degrees(np.arctan2(c[:, 1], c[:, 0])), np.degrees(q[::k]), z[::k]
    f, out, state, side, t0 = fs / k, [], None, 0, 0
    for i in range(len(r)):
        if z[i] <= 100 or abs(q[i]) > 60:
            state = None
        elif abs(r[i]) < 45:
            state, side, t0 = "up", 0, i / f
        elif state == "up" and abs(r[i]) <= 135:
            side = np.sign(r[i])
        elif state == "up":
            if side and np.sign(r[i]) == side:
                out.append((t0, i / f, side))
            state = "over"
    return np.array(out), np.flatnonzero((z > 100) & (np.abs(q) < 60)) / f


clicks = pd.read_csv(sys.argv[3], sep=" ")
rows, near_true, near_any = [], [], []
for d in sys.argv[1:3]:
    for f in sorted(pathlib.Path(d).glob("sw*prh*.mat")):
        tag = re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]
        e, deep = overs(f)
        t = np.sort(clicks.sss[clicks.tag == "sw" + ("16_134ad" if tag == "16_134a" else tag)].values)
        if len(e) < 10 or len(t) < 1000:
            continue
        g = np.diff(t)
        even = np.convolve(((g > .2) & (g < 1.5)).astype(float), np.ones(8), "valid") == 8
        i = np.flatnonzero((g[8:] >= 2) & (g[8:] <= 30) & even[: len(g) - 8]) + 8
        a, b = t[i], t[i + 1]  # start and end of each break
        inside = (e[:, 0] > t[0]) & (e[:, 1] < t[-1])
        e = e[inside]
        hit = lambda x: np.array([np.any((a < v + 15) & (b > v - 5)) for v in x])  # a break from 5 s before to 15 s after
        h = hit(e[:, 1])
        pool = deep[(deep > t[0]) & (deep < t[-1])]
        near_true.append(h.mean()), near_any.append(hit(rng.choice(pool, 1500)).mean())
        rows += [(s.WHALE.get(tag, tag), tag, x, y) for x, y in zip(h, e[:, 2])]
r = pd.DataFrame(rows, columns=["whale", "tag", "catch", "side"])
print(f"tags {r.tag.nunique()}, whales {r.whale.nunique()}, rolls {len(r)}, with a break in the clicks {int(r.catch.sum())}")
if "--real" in sys.argv:
    d = np.array(near_true) - np.array(near_any)
    z = rng.choice([-1, 1], (20000, len(d))) @ d
    print(f"1. a break near a roll over: {100 * np.mean(near_true):.0f}% of rolls, {100 * np.mean(near_any):.0f}% of any moments at depth, more in {(d > 0).sum()} of {len(d)} tags, p {np.mean(np.abs(z) >= abs(d.sum()) - 1e-12):.4f}")
    w = r.groupby(["whale", "tag", "catch"]).side.mean().unstack().groupby("whale").mean().dropna()
    for k, word in ((True, "with a break"), (False, "without")):
        v, p = s.crowd(w[k].to_dict())
        print(f"   rolls {word}: {50 + 50 * v:.1f}% by the left side, {(w[k] > 0).sum()} of {len(w)} whales, p {p:.4f}")
    x = (w[True] - w[False]).values
    z = rng.choice([-1, 1], (20000, len(x))) @ x
    boot = [x[rng.integers(len(x), size=len(x))].mean() for _ in range(5000)]
    print(f"2. difference {50 * x.mean():+.1f} points (95% {50 * np.quantile(boot, .025):+.1f} to {50 * np.quantile(boot, .975):+.1f}), two-sided p {np.mean(np.abs(z) >= abs(x.sum()) - 1e-12):.4f}")
