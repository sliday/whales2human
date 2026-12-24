"""Does a sperm whale lie on its side in order to swing its nose sideways? See plan.md.

Usage: python3 -I score.py S06_DIR S06_NEW_DIR --count | --real [--tilt PITCH ROLL] [--fast]      (NumPy, SciPy)
"""
import glob
import itertools
import re
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

rng = np.random.default_rng(1)
FAULTY = ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b")


def axes(A, M, fs, pitch=0, roll=0):
    """the three axes of the body (nose, flank, back) in the frame of the earth (north, east, up), once a second"""
    lo = sg.butter(2, .08, fs=fs, output="sos")
    a, b = (sg.sosfiltfilt(lo, np.nan_to_num(x.astype(float)), axis=0) for x in (A, M))
    if pitch or roll:
        c, s = np.cos(np.radians(pitch)), np.sin(np.radians(pitch))
        P = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll))
        P = P @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
        a, b = a @ P, b @ P
    up = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    n = b - (b * up).sum(1, keepdims=True) * up
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    E = np.stack([n, np.cross(n, up), up], 2)  # E[t, body axis, earth axis]
    return E[(np.arange(int(len(E) / fs)) * fs).astype(int)]


def parts(E, z, least=200):
    """for each second of the bottom of a dive: roll, turning toward back or belly, toward a flank, seen from above, up and down, rate of roll"""
    nose, flank, back = E[:, 0], E[:, 1], E[:, 2]
    step = nose[1:] - nose[:-1]
    mid = lambda v: (v[1:] + v[:-1]) / 2
    dv, lat = np.degrees((step * mid(back)).sum(1)), np.degrees((step * mid(flank)).sum(1))
    tilt = np.arcsin(np.clip(nose[:, 2], -1, 1))
    bear = np.degrees(np.angle(np.exp(1j * np.diff(np.arctan2(nose[:, 1], nose[:, 0]))))) * np.cos(mid(tilt))
    climb = np.degrees(np.diff(tilt))
    spin = np.degrees(((flank[1:] - flank[:-1]) * mid(back)).sum(1))
    roll = np.degrees(np.arctan2(flank[:, 2], back[:, 2]))[:-1]
    ok = np.zeros(len(step), bool)
    d = np.diff(np.r_[0, (z > least).astype(int), 0])
    for x, y in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        k = np.flatnonzero(z[x:y] > .7 * z[x:y].max()) + x
        if len(k) >= 300:
            ok[k[k < len(ok)]] = True
    ok &= np.abs(np.degrees(tilt[:-1])) < 60
    return np.column_stack([roll, dv, lat, bear, climb, spin])[ok]


def flips(x):
    x = np.array(x)
    f = np.array(list(itertools.product((1, -1), repeat=len(x)))) if len(x) < 18 else rng.choice([-1, 1], (100000, len(x)))
    return np.mean(f @ x >= x.sum() - 1e-12)


def by_date(v):
    d = {}
    for t, x in v.items():
        d.setdefault(t[:-1], []).append(x)
    return np.array([np.mean(x) for x in d.values()])


def report(D, fast=False):
    share, side, level, swing = {}, {}, {}, {}
    for t, w in D.items():
        k = w if fast else w[np.abs(w[:, 5]) < 2]
        r = np.abs(k[:, 0])
        a, b = (r > 60) & (r < 120), r < 30
        share[t] = np.abs(k[:, 1]).sum() / np.abs(k[:, 1:3]).sum() - .5
        if min(a.sum(), b.sum()) >= 120:
            side[t] = np.log(np.abs(k[a, 3]).mean() / np.abs(k[b, 3]).mean())
            level[t] = np.log(np.abs(k[a, 4]).mean() / np.abs(k[b, 4]).mean())
            belly = -np.sign(k[a, 0]) * k[a, 3]
            swing[t] = belly.mean() / np.abs(k[a, 3]).mean()
    f = lambda v: f"on {sum(x > 0 for x in v.values())} of {len(v)} tags, one-sided p over dates {flips(by_date(v)):.5f}"
    print(f"VOTE 1, share of the turning toward back or belly: {50 + 100 * np.mean(list(share.values())):.0f}%, above one half {f(share)}")
    print(f"VOTE 2, turning seen from above, on a side against upright: x{np.exp(np.mean(list(side.values()))):.2f}, above one {f(side)}")
    print(f"   turning up and down, on a side against upright: x{np.exp(np.mean(list(level.values()))):.2f}, below one on {sum(x < 0 for x in level.values())} of {len(level)}, one-sided p for smaller {flips(-by_date(level)):.5f}")
    print(f"   on a side, net turning to one hand as a share of all turning seen from above: {100 * np.mean(list(swing.values())):+.0f}%")
    return share, side, level


if __name__ == "__main__":
    tilt = [float(x) for x in sys.argv[sys.argv.index("--tilt") + 1:][:2]] if "--tilt" in sys.argv else (0, 0)
    D = {}
    for f in sorted(glob.glob(sys.argv[1] + "/sw*prh*.mat") + glob.glob(sys.argv[2] + "/sw*prh*.mat")):
        t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
        if t in FAULTY:
            continue
        m = scipy.io.loadmat(f, variable_names=["Aw", "Mw", "p", "fs"])
        fs = float(m["fs"].squeeze())
        E = axes(m["Aw"], m["Mw"], fs, *tilt)
        z = np.nan_to_num(m["p"].ravel())[(np.arange(len(E)) * fs).astype(int)]
        w = parts(E, z)
        if len(w) >= 1800:
            D[t] = w
    a = np.concatenate(list(D.values()))
    r = np.abs(a[:, 0])
    print(f"{len(D)} tags on {len({t[:-1] for t in D})} dates, {len(a) / 3600:.0f} hours; on a side {100 * np.mean((r > 60) & (r < 120)):.0f}%, upright {100 * np.mean(r < 30):.0f}%, rolling faster than 2 degrees a second {100 * np.mean(np.abs(a[:, 5]) > 2):.0f}%")
    if "--real" in sys.argv:
        report(D, "--fast" in sys.argv)
