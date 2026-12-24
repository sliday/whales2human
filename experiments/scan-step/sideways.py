"""Turning of the nose sideways and up and down, in true degrees of the sphere, with the tilt of the body taken out. Exploratory on 20 tags.

Usage: sideways.py clall.txt S06_DIR S06_NEW_DIR            the 20 tags of the vote
       sideways.py clall.txt S06_DIR S06_NEW_DIR --held     three tags left out of the vote, compass repaired (plan-2.md)
"""
import glob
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
FAULTY = ("sw14_106b", "sw14_114b", "sw14_119b")


def nose(path, repair):
    """as score.nose; with repair the first axis of the compass is turned in the frame of the tag (discoveries/compass-repair.md)"""
    if not repair:
        return s.nose(path)
    m = scipy.io.loadmat(path, variable_names=["A", "M", "Aw", "p", "fs"])
    fs = float(m["fs"].squeeze())
    A, M, a = (np.nan_to_num(m[k].astype(float)) for k in ("A", "M", "Aw"))
    b = np.zeros_like(a)
    for k in np.array_split(np.arange(len(a)), max(1, int(len(a) / fs / 300))):
        u, _, v = np.linalg.svd(A[k].T @ a[k])
        b[k] = M[k] * [-1, 1, 1] @ (u @ v)
    lo = sg.butter(2, .08, fs=fs, output="sos")
    a, b = sg.sosfiltfilt(lo, a, axis=0), sg.sosfiltfilt(lo, b, axis=0)
    up = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    north = b - (b * up).sum(1, keepdims=True) * up
    north /= np.maximum(np.linalg.norm(north, axis=1, keepdims=True), 1e-9)
    f = np.stack([north[:, 0], np.cross(north, up)[:, 0], up[:, 0]], 1)
    i = (np.arange(int(len(f) / fs)) * fs).astype(int)
    return np.nan_to_num(m["p"].ravel())[i], f[i]


def table(path, t, repair):
    p, f = nose(path, repair)
    f = f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)
    w = s.windows(p, f, t)
    if len(w) < 40:
        return None
    tilt = np.arcsin(np.clip(f[:, 2], -1, 1))
    side = np.degrees(np.abs(np.angle(np.exp(1j * np.diff(np.arctan2(f[:, 1], f[:, 0])))))) * np.cos((tilt[1:] + tilt[:-1]) / 2)
    climb = np.degrees(np.abs(np.diff(tilt)))
    d = np.diff(np.r_[0, (p > 200).astype(int), 0])
    out = []
    for n, (x, y) in enumerate(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))):
        deep = np.flatnonzero(p[x:y] > .7 * p[x:y].max()) + x
        for q in w[w[:, 0] == n]:
            b = int(round(q[1] * (deep[-1] - deep[0]) + deep[0]))
            k = slice(b, b + s.WIN)
            out.append((np.log(side[k].mean()), np.log(climb[k].mean()), tilt[k].mean(), np.abs(tilt[k]).mean()))
    return w, np.array(out)


def fit(w, y, extra):
    """slope on the gap within dives, with depth, place in the dive and the tilt of the body taken out"""
    x, y = s.rest(w, w[:, 3]), s.rest(w, y)
    M = np.column_stack([x] + [s.rest(w, e) for e in extra])
    return np.linalg.lstsq(M, y, rcond=None)[0][0]


if __name__ == "__main__":
    clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
    held, D = "--held" in sys.argv, {}
    for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
        t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
        if t in clicks and t != "sw16_133b" and (t in FAULTY) == held:
            v = table(f, clicks[t], held)
            if v:
                D[t] = v
    print(f"{len(D)} tags, {sum(len(w) for w, _ in D.values())} windows; turning sideways {np.exp(np.median(np.concatenate([o[:, 0] for _, o in D.values()]))):.2f}, up and down {np.exp(np.median(np.concatenate([o[:, 1] for _, o in D.values()]))):.2f} degrees a second")
    if "--count" in sys.argv:
        sys.exit()
    rng = np.random.default_rng(5)
    for word, j in (("sideways", 0), ("up and down", 1)):
        b = np.array([fit(w, o[:, j], [o[:, 2], o[:, 3]]) for w, o in D.values()])
        null = []
        for _ in range(300):
            e = []
            for w, o in D.values():
                u = w.copy()
                u[:, 4] = o[:, j]
                e.append(fit(w, s.shifted(u), [o[:, 2], o[:, 3]]))
            null.append(np.mean(e))
        k = b[rng.integers(len(b), size=(4000, len(b)))].mean(1)
        print(f"{word}: slope on the gap {b.mean():+.2f} (tags drawn anew {np.quantile(k, .025):+.2f} to {np.quantile(k, .975):+.2f}), below zero on {(b < 0).sum()} of {len(b)}, dives moved round {np.mean(null):+.2f}, spread {np.std(null):.2f}, one-sided p {(1 + np.sum(np.array(null) <= b.mean())) / 301:.4f}; " + ", ".join(f"{t[2:]} {v:+.2f}" for t, v in zip(D, b)))
