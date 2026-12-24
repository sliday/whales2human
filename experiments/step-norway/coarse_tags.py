"""After the score, asked for in review: the trial on Dominica tag by tag, and with other choices. Usage: python3 -I coarse_tags.py clall_dominica.txt S06_DIR S06_NEW_DIR"""
import glob
import importlib.util
import pathlib
import re
import sys

import numpy as np
import pandas as pd
import scipy.io

spec = importlib.util.spec_from_file_location("s", pathlib.Path(__file__).parents[1] / "scan-step" / "score.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
C = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}
O = {}
for f in sorted(glob.glob(sys.argv[2] + "/sw*prh*.mat") + glob.glob(sys.argv[3] + "/sw*prh*.mat")):
    t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
    if t in C and t not in ("sw14_106b", "sw14_114b", "sw14_119b", "sw16_133b"):
        p, n = s.nose(f)
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        m = scipy.io.loadmat(f, variable_names=["head", "pitch", "fs"])
        i = (np.arange(len(p)) * float(m["fs"].squeeze())).astype(int)
        O[t] = (p, np.arctan2(n[:, 1], n[:, 0]), np.arcsin(np.clip(n[:, 2], -1, 1)), *(np.nan_to_num(m[k].ravel())[i] for k in ("head", "pitch")), C[t])


def run(T, name, own=True, cut=.5, wide=0, cos=False, plus=3):
    out = {}
    for t, (p, h, tilt, h2, tilt2, c) in O.items():
        if not own:
            h, tilt = h2, tilt2
        g = np.diff(c)
        odd, rows = c[:-1][(g < .25) | (g > 4)], []
        d = np.diff(np.r_[0, (p > 200).astype(int), 0])
        for k, (x, y) in enumerate(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))):
            deep = np.flatnonzero(p[x:y] > cut * p[x:y].max()) + x
            for b in range(deep[0], deep[-1] - T, T):
                i = slice(np.searchsorted(c, b), np.searchsorted(c, b + T))
                if np.searchsorted(odd, b - wide) == np.searchsorted(odd, b + T + wide) and i.stop - i.start >= 8:
                    turn = abs(np.degrees(np.angle(np.exp(1j * (h[b + T] - h[b]))))) * (np.cos((tilt[b] + tilt[b + T]) / 2) if cos else 1)
                    rows.append((k, p[b] / 1000, (b - deep[0]) / (deep[-1] - deep[0]), np.log(np.median(np.diff(c[i]))), np.log(turn + plus), abs(tilt[b]), tilt[b]))
        r = np.array(rows)
        if len(r) >= 40:
            X = np.column_stack([r[:, 3], r[:, 1], r[:, 2], r[:, 2] ** 2, r[:, 5], r[:, 6], pd.get_dummies(r[:, 0].astype(int)).values.astype(float)])
            out[t] = np.linalg.lstsq(X, r[:, 4], rcond=None)[0][0], len(r)
    b = np.array([x for x, _ in out.values()])
    if len(b):
        print(f"{T} s, {name}: {len(b)} tags, {sum(k for _, k in out.values())} stretches, slope {b.mean():+.2f}, median tag {np.median(b):+.2f}, below zero on {(b < 0).sum()}", flush=True)
    return out


for T in (20, 40, 60):
    v = run(T, "as run")
    print("   " + ", ".join(f"{t[2:]} {b:+.2f} ({k})" for t, (b, k) in v.items()))
    run(T, "heading and pitch as in the files, not smoothed", own=False)
    run(T, "70% of the greatest depth", cut=.7)
    run(T, "no buzz or pause within 20 s", wide=20)
    run(T, "turn times the cosine of the tilt", cos=True)
    run(T, "log(turn + 1 degree)", plus=1)
    run(T, "log(turn + 10 degrees)", plus=10)
