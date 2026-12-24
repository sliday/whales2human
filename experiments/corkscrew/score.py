"""Do sperm whales spin about their long axis on the way down and up, and which way? See plan.md.

Usage: python3 -I experiments/corkscrew/score.py S06_DIR S06_NEW_DIR --count | --planted | --real       (NumPy, SciPy)
"""
import pathlib
import re
import sys

import numpy as np
import scipy.io

WHALE = {"14_106a": "FRUIT", "14_106b": "SOURSOP", "14_114a": "SOPH", "14_114b": "JOCASTA", "14_119a": "SALLY", "14_119b": "TBB", "15_061b": "ATWOOD", "15_078a": "FORK",
         "15_078b": "NALGENE", "15_078c": "TWEAK", "15_085a": "FORK", "15_090a": "PINCHY", "15_090b": "FORK", "15_091a": "TBB", "15_091b": "SAM", "15_097a": "TBB",
         "15_100a": "LAIUS", "15_100b": "SOPH", "16_103a": "UNID", "16_133a": "JOCASTA", "16_134a": "LAIUS"}
BAD = ("14_106b", "14_114b", "14_119b", "16_133b")  # the dip of the compass jumps between two values in these files
rng = np.random.default_rng(1)


def spin(path):
    """Turning about the nose-to-tail axis second by second, in turns, plus by the left side as in a roll. Also pitch and depth."""
    m = scipy.io.loadmat(path, variable_names=["Aw", "Mw", "pitch", "roll", "p", "fs"])
    fs = float(m["fs"].squeeze())
    n = int(len(m["p"]) / fs)
    cut = (np.arange(n + 1) * fs).astype(int)
    a, b = (np.add.reduceat(np.nan_to_num(m[k]), cut[:-1], 0)[:n] for k in ("Aw", "Mw"))
    q, r, z = (np.nan_to_num(m[k].ravel())[cut[:-1]] for k in ("pitch", "roll", "p"))
    a, b = (np.stack([np.convolve(x[:, j], np.ones(3) / 3, "same") for j in range(3)], 1) for x in (a, b))  # means of 3 s
    up = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    north = b - (b * up).sum(1, keepdims=True) * up
    north /= np.maximum(np.linalg.norm(north, axis=1, keepdims=True), 1e-9)
    R = np.stack([north, np.cross(up, north), up], 1)  # rows: directions of the world in the frame of the whale
    # the change of the frame from one second to the next, as seen by the whale; its part about the first axis
    D = np.einsum("tji,tjk->tik", R[:-1], R[1:])
    turn = -np.arctan2(D[:, 1, 2] - D[:, 2, 1], D[:, 1, 1] + D[:, 2, 2]) / (2 * np.pi)  # minus: grows with the roll, see below
    # test of sense and size: over 3 s, body near level, the spin must equal the change of the roll in the file
    t3 = np.convolve(turn, np.ones(3), "valid")
    d3 = np.angle(np.exp(1j * (r[3:] - r[:-3]))) / (2 * np.pi)
    k = (np.abs(q[3:]) < .3) & (np.abs(q[:-3]) < .3) & (z[3:] > 20) & (np.abs(d3) > .016) & (np.abs(d3) < .32)
    return turn, np.degrees(q[1:]), z[1:], np.corrcoef(t3[k], d3[k])[0, 1]


def legs(path):
    """For each dive below 200 m: seconds and net spin on the steep way down and up, below 20 m, before the first and after the last level stretch"""
    s, q, z, fit = spin(path)
    deep = np.flatnonzero(np.diff(np.r_[0, (z > 20).astype(int), 0]))
    out = []
    for i, j in zip(deep[::2], deep[1::2]):
        if z[i:j].max() < 200:
            continue
        bottom = np.flatnonzero(z[i:j] > .85 * z[i:j].max())
        for word, a, b, steep in (("down", i, i + bottom[0], q < -45), ("up", i + bottom[-1], j, q > 45)):
            k = np.arange(a, b)
            k = k[steep[a:b] & (np.abs(s[a:b]) < .25)]
            if len(k) >= 60:
                out.append((word, len(k), s[k].sum(), np.abs(s[k]).sum()))
    return out, fit


def load():
    data, fits = {}, []
    for d in sys.argv[1:3]:
        for f in sorted(pathlib.Path(d).glob("sw*prh*.mat")):
            t = re.match(r"sw(\d\d_\d+[a-d])", f.name)[1]
            if t in BAD:
                continue
            x, fit = legs(f)
            fits.append(fit)
            if len(x) >= 3:
                data[t] = x
    return data, fits


def crowd(x, k=20000):
    x = np.array(x)
    z = rng.choice([-1, 1], (k, len(x))) @ x
    return x.mean(), (1 + (np.abs(z) >= abs(x.sum()) - 1e-12).sum()) / (1 + k)


def whales(data, leg, f):
    out = {}
    for t, x in data.items():
        v = [f(a) for a in x if a[0] == leg]
        if v:
            out.setdefault(WHALE.get(t, t), []).append(np.mean(v))
    return {k: np.mean(v) for k, v in out.items()}


if __name__ == "__main__":
    data, fits = load()
    n = {w: sum(a[0] == w for x in data.values() for a in x) for w in ("down", "up")}
    print(f"tags {len(data)}, ways down {n['down']}, ways up {n['up']}, minutes {sum(a[1] for x in data.values() for a in x if a[0] == 'down') / 60:.0f} and {sum(a[1] for x in data.values() for a in x if a[0] == 'up') / 60:.0f}; spin against the change of roll while level: r {np.median(fits):.2f} (lowest {min(fits):.2f})")
    for w in ("down", "up"):
        q = [a[3] for x in data.values() for a in x if a[0] == w]
        print(f"   turning on the way {w}, both ways added: {np.median(q):.2f} turns in the median")
    if "--real" in sys.argv:
        for w in ("down", "up"):
            v = whales(data, w, lambda a: a[2])
            m, p = crowd(list(v.values()))
            x = np.array(list(v.values()))
            b = x[rng.integers(len(x), size=(5000, len(x)))].mean(1)
            s = whales(data, w, lambda a: np.sign(a[2]))
            print(f"way {w}: net spin {m:+.2f} turns to the left (95% {np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f}), left in {(x > 0).sum()} of {len(x)} whales, two-sided p {p:.4f}; ways with a net spin to the left {50 + 50 * np.mean(list(s.values())):.0f}%")
            print("   " + ", ".join(f"{k} {y:+.2f}" for k, y in v.items()))
