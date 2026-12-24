"""Do killer whales roll over by the left side, as sperm whales do? See plan.md.

Usage: python3 -I experiments/orca-side/score.py DIR --count | --planted | --real        (NumPy, SciPy)
DIR holds the files of Zenodo 13308835, as .mat or cut down to 5 samples a second by reduce.py (.npz).
"""
import pathlib
import re
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

DEEP = 5  # m
rng = np.random.default_rng(1)


def read(path):
    m = np.load(path) if path.suffix == ".npz" else scipy.io.loadmat(path, variable_names=["pitch", "roll", "p", "fs"])
    fs = float(np.squeeze(m["fs"]))
    k = max(1, int(round(fs / 5)))
    return fs / k, *(np.nan_to_num(np.ravel(m[x])[::k]).astype(float) for x in ("roll", "pitch", "p"))


def overs(path, deep=DEEP, high=135):
    """Side of each passage from upright (roll within 45 degrees) to upside down (over 135), as in T-1838. Plus is left."""
    f, r, q, z = read(path)
    c = sg.sosfiltfilt(sg.butter(2, .5, fs=f, output="sos"), np.exp(1j * r).view(float).reshape(-1, 2), axis=0)
    r, q = np.degrees(np.arctan2(c[:, 1], c[:, 0])), np.degrees(q)
    out, state, side = [], None, 0
    for a, b, d in zip(r, q, z):
        if d < deep or abs(b) > 60:
            state = None
        elif abs(a) < 45:
            state, side = "up", 0
        elif state == "up" and abs(a) <= high:
            side = np.sign(a)
        elif state == "up":
            if side and np.sign(a) == side:
                out.append(side)
            state = "over"
    return np.array(out), len(z) / f / 3600, (z > deep).mean()


def load(**kw):
    return {re.match(r"(oo\d\d_\d+[a-z])", f.name)[1]: overs(f, **kw) for f in sorted(pathlib.Path(sys.argv[1]).glob("oo*prh*")) if f.suffix in (".npz", ".mat")}


def crowd(x, k=20000):
    x = np.array(x)
    z = rng.choice([-1, 1], (k, len(x))) @ x
    return x.mean(), (1 + (np.abs(z) >= abs(x.sum()) - 1e-12).sum()) / (1 + k)


if __name__ == "__main__":
    data = load()
    use = {t: e for t, (e, *_) in data.items() if len(e) >= 5}
    print(f"tags {len(data)}, hours {sum(h for _, h, _ in data.values()):.0f}; with 5 rolls or more {len(use)}, rolls {sum(map(len, use.values()))}, by tag " + ", ".join(f"{t[2:]} {len(e)}" for t, (e, *_) in data.items()))
    if "--planted" in sys.argv:
        for shift, spread in ((0, 0), (.1, 0), (.24, 0), (0, .3), (.24, .3)):
            hit = 0
            for _ in range(300):
                hit += crowd([np.where(rng.random(len(e)) < (1 + np.clip(shift + spread * rng.normal(), -.9, .9)) / 2, 1, -1).mean() for e in use.values()], 1000)[1] < .05
            print(f"share by one side {50 + 50 * shift:.0f}%, whales differ by {50 * spread:.0f} points: found {hit / 300:.2f}")
    if "--real" in sys.argv:
        x = [e.mean() for e in use.values()]
        v, p = crowd(x)
        b = np.array(x)[rng.integers(len(x), size=(5000, len(x)))].mean(1)
        print(f"by the left side {50 + 50 * v:.1f}% (95% {50 + 50 * np.quantile(b, .025):.0f} to {50 + 50 * np.quantile(b, .975):.0f}), {sum(y > 0 for y in x)} of {len(x)} tags over half, {sum(y == 0 for y in x)} even, two-sided p {p:.4f}")
        e = np.concatenate(list(use.values()))
        print(f"   all rolls together {50 + 50 * e.mean():.1f}%; by tag " + ", ".join(f"{t[2:]} {50 + 50 * e.mean():.0f} ({len(e)})" for t, e in use.items()))
        for word, kw in (("deeper than 20 m", dict(deep=20)), ("to beyond 90 degrees", dict(high=90))):
            u = [e.mean() for e, *_ in load(**kw).values() if len(e) >= 5]
            v, p = crowd(u)
            print(f"   {word}: {50 + 50 * v:.1f}%, {sum(y > 0 for y in u)} of {len(u)} tags, p {p:.4f}")
