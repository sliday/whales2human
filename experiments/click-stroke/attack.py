"""Attempts to break the result, written after the score. Usage: attack.py clall.txt S06_DIR bands | parts

bands: is the tie special to the tail, or do gaps follow slow turns of the body as well?
parts: way down, bottom, way up; halves of the tag; small and large swings; short and long gaps.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(4)
clicks = pd.read_csv(sys.argv[1], sep=" ")


def gaps(tag):
    q = clicks[clicks.tag == "sw" + tag].sort_values("sss")
    t, z = q.sss.values, q.z.values
    g = np.diff(t)
    ok = (g >= .2) & (g <= 2.5)
    m = pd.Series(g).rolling(21, center=True).median().values
    y = np.log(g / m)
    keep = (np.convolve(ok, np.ones(21), "same") == 21) & (z[:-1] > 100) & (np.abs(y) < .5)
    return (t[:-1] + g / 2)[keep], y[keep], m[keep]


def pitch(tag):
    m = scipy.io.loadmat(next(pathlib.Path(sys.argv[2]).glob(f"sw??_{tag.split('_')[1]}prh*.mat")), variable_names=["pitch", "fs"])
    fs = float(m["fs"].squeeze())
    k = max(1, int(round(fs / 5)))
    return np.degrees(np.nan_to_num(m["pitch"].ravel()[::k])), fs / k


def fit(phase, y):
    x = np.c_[np.ones(len(y)), np.cos(phase), np.sin(phase), np.cos(2 * phase), np.sin(2 * phase)]
    b = np.linalg.lstsq(x.T @ x, x.T @ y, rcond=None)[0]
    return np.array([b[1] - 1j * b[2], b[3] - 1j * b[4]])


def report(name, sets, n=300):
    """sets: (phase track, usable samples, sample index of each gap, gap) for each tag"""
    sets = [(p, u, i, y) for p, u, i, y in sets if u[i].sum() > 150]
    if not sets:
        return
    real = np.array([fit(p[i[u[i]]], y[u[i]]) for p, u, i, y in sets])
    null = []
    for _ in range(n):
        row = []
        for p, u, i, y in sets:
            j = (i + int(rng.uniform(150, 1500) * rng.choice([-1, 1]))) % len(p)
            row.append(fit(p[j[u[j]]], y[u[j]]) if u[j].sum() > 80 else [0, 0])
        null.append(np.mean(row, 0))
    v, lim = real.mean(0), np.quantile(np.abs(null), .975, axis=0)
    print(f"{name:26s} tags {len(sets):2d} gaps {sum(u[i].sum() for _, u, i, _ in sets):6d} | once {100 * abs(v[0]):.2f}% (moved {100 * lim[0]:.2f}) at {np.degrees(-np.angle(v[0])) % 360:.0f} | twice {100 * abs(v[1]):.2f}% (moved {100 * lim[1]:.2f}) at {np.degrees(-np.angle(v[1])) % 360 / 2:.0f}")


tags = [(t, *gaps(t), *pitch(t)) for t in s.TAGS]
if sys.argv[3] == "bands":
    for lo, hi in ((.015, .03), (.03, .05), (.05, .08), (.08, .12), (.12, .16), (.16, .2), (.2, .3), (.3, .5)):
        sets = []
        for tag, t, y, m, x, f in tags:
            h = sg.hilbert(sg.sosfiltfilt(sg.butter(3, [lo, hi], "band", fs=f, output="sos"), x))
            i = np.round(t * f).astype(int)
            k = i < len(x)
            sets.append((np.angle(h), np.abs(h) > .75, i[k], y[k]))
        report(f"{lo} to {hi} Hz", sets)
else:
    every = []
    for tag, t, y, m, x, f in tags:
        q = s.load(clicks, sys.argv[2], tag)
        h = np.abs(sg.hilbert(sg.sosfiltfilt(sg.butter(3, [.08, .3], "band", fs=f, output="sos"), x)))
        i = np.round(t * f).astype(int)
        k = i < len(x)
        slow = pd.Series(x).rolling(int(30 * f), center=True, min_periods=1).mean().values
        every.append((q[1], q[2], i[k], y[k], m[k], h, slow))
    pick = lambda g: [(p, u & g(h, slow, np.arange(len(p)) / len(p)), i, y) for p, u, i, y, m, h, slow in every]
    report("all", pick(lambda h, w, r: True))
    report("way down (pitch < -30)", pick(lambda h, w, r: w < -30))
    report("bottom (-30 to 30)", pick(lambda h, w, r: np.abs(w) <= 30))
    report("way up (pitch > 30)", pick(lambda h, w, r: w > 30))
    report("first half", pick(lambda h, w, r: r < .5))
    report("second half", pick(lambda h, w, r: r >= .5))
    report("swing 1.5 to 3 degrees", pick(lambda h, w, r: h < 3))
    report("swing 3 to 6 degrees", pick(lambda h, w, r: (h >= 3) & (h < 6)))
    report("swing over 6 degrees", pick(lambda h, w, r: h >= 6))
    for a, b in ((.2, .6), (.6, .9), (.9, 2.5)):
        report(f"usual gap {a} to {b} s", [(p, u, i[(m >= a) & (m < b)], y[(m >= a) & (m < b)]) for p, u, i, y, m, h, w in every])
