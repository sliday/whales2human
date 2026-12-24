"""After the score. Usage: attack.py S06_DIR S06_NEW_DIR ORCA_DIR | --rock S06_DIR S06_NEW_DIR

A. The votes for the killer whales of 2009 to 2014, below 30 m (the prediction came from them). B. Rocking: does the nose swing to and fro with the roll?
"""
import glob
import importlib.util
import pathlib
import re
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def sperm(a, b):
    for f in sorted(glob.glob(a + "/sw*prh*.mat") + glob.glob(b + "/sw*prh*.mat")):
        t = re.search(r"(sw\d\d_\d+[a-z])", f)[1]
        if t not in s.FAULTY:
            m = scipy.io.loadmat(f, variable_names=["Aw", "Mw", "p", "fs"])
            fs = float(m["fs"].squeeze())
            E = s.axes(m["Aw"], m["Mw"], fs)
            yield t, E, np.nan_to_num(m["p"].ravel())[(np.arange(len(E)) * fs).astype(int)]


if "--rock" not in sys.argv:
    D = {}
    for f in sorted(glob.glob(sys.argv[3] + "/oo*.npz")):
        t = "oo" + f.split("/oo")[1][:7]
        if t == "oo11_224b":  # turned front to back
            continue
        m = np.load(f)
        E = s.axes(m["Aw"], m["Mw"], 5.0)
        z = m["p"].astype(float)[(np.arange(len(E)) * 5).astype(int)]
        nose, flank, back = E[:, 0], E[:, 1], E[:, 2]
        step = nose[1:] - nose[:-1]
        mid = lambda v: (v[1:] + v[:-1]) / 2
        tilt = np.arcsin(np.clip(nose[:, 2], -1, 1))
        w = np.column_stack([np.degrees(np.arctan2(flank[:, 2], back[:, 2]))[:-1], np.degrees((step * mid(back)).sum(1)), np.degrees((step * mid(flank)).sum(1)), np.degrees(np.angle(np.exp(1j * np.diff(np.arctan2(nose[:, 1], nose[:, 0]))))) * np.cos(mid(tilt)), np.degrees(np.diff(tilt)), np.degrees(((flank[1:] - flank[:-1]) * mid(back)).sum(1))])
        w = w[(z[:-1] > 30) & (np.abs(tilt[:-1]) < 1.05)]
        if len(w) >= 600:
            D[t] = w
    print(f"killer whales below 30 m, {len(D)} tags, all moments")
    s.report(D, True)
else:
    # roll and swing of the nose at the bottom of the dive, seconds as they come
    lag, one = range(-20, 21, 2), []
    for t, E, z in sperm(*[a for a in sys.argv[1:] if a != "--rock"]):
        nose, flank, back = E[:, 0], E[:, 1], E[:, 2]
        tilt = np.arcsin(np.clip(nose[:, 2], -1, 1))
        yaw = np.degrees(np.angle(np.exp(1j * np.diff(np.arctan2(nose[:, 1], nose[:, 0]))))) * np.cos((tilt[1:] + tilt[:-1]) / 2)
        lie = flank[:-1, 2] / np.maximum(np.hypot(flank[:-1, 2], back[:-1, 2]), .1)  # +1 on one side, -1 on the other
        d, c = np.diff(np.r_[0, (z > 200).astype(int), 0]), []
        for x, y in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
            k = np.flatnonzero(z[x:y] > .7 * z[x:y].max()) + x
            if len(k) >= 300:
                a, b = k[0] + 20, min(k[-1], len(yaw)) - 20
                c.append([np.corrcoef(lie[a:b], yaw[a + j:b + j])[0, 1] for j in lag])
        if len(c) >= 2:
            one.append(np.mean(c, 0))
    c = np.array(one)
    print(f"{len(c)} tags. Correlation of the side the whale lies on with the swing of the nose, by seconds after the roll: " + ", ".join(f"{j} {v:+.2f}" for j, v in zip(lag, c.mean(0))))
    j = np.abs(c.mean(0)).argmax()
    print(f"strongest at {list(lag)[j]} s: same sign on {(np.sign(c[:, j]) == np.sign(c.mean(0)[j])).sum()} of {len(c)} tags")
