"""Exploration: do gaps follow slow turns of the nose as they follow the stroke?

The running median of 21 gaps wipes out slow change of the gap itself, so here it runs over 301 gaps.
Response = change of the gap in % for each 10 degrees of swing (regression on the pitch and on its shifted twin).
Usage: slow.py norway SW17_DIR | slow.py dominica clall.txt S06_DIR
"""
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.signal as sg

rng = np.random.default_rng(6)
TAGS = "14_106a 14_106b 14_114a 14_114b 14_119a 14_119b 15_061b 15_078a 15_078b 15_078c 15_085a 15_090a 15_090b 15_090c 15_091a 15_091b 15_097a 15_100a 15_100b 16_103a 16_133a".split()


def item(t, z, x, f, whale):
    g = np.diff(t)
    if len(g) < 60:
        return None
    med = lambda k: pd.Series(g).rolling(k, center=True, min_periods=21).median().values
    keep = (np.convolve((g >= .2) & (g <= 2.5), np.ones(21), "same") == 21) & (np.abs(np.log(g / med(21))) < .5)
    i = np.round((t[:-1] + g / 2) * f).astype(int)
    keep &= (i >= 0) & (i < len(x))
    j = np.clip(i, 0, len(x) - 1)
    keep &= (z[j] > 100) if z is not None else True
    y = np.log(g / med(301))
    keep &= np.abs(y) < 1
    return dict(x=np.nan_to_num(x), f=f, i=i[keep], y=100 * y[keep], whale=whale)


data = []
if sys.argv[1] == "norway":
    w = scipy.io.loadmat(sys.argv[2] + "/sw17_196a_data.mat", squeeze_me=True)["whale"]
    for a, b in zip(w, scipy.io.loadmat(sys.argv[2] + "/sw17_196a_dive.mat", squeeze_me=True)["diving"]):
        q = item(np.atleast_1d(a["CLclean"]).astype(float) - float(b["dive_start"]), np.atleast_1d(b["depth_data"])[::5], np.atleast_1d(b["pitch_data"]).astype(float)[::5], float(b["depth_fs"]) / 5, 0)
        data += [q] if q else []
else:
    c = pd.read_csv(sys.argv[2], sep=" ")
    for k, tag in enumerate(TAGS):
        m = scipy.io.loadmat(next(pathlib.Path(sys.argv[3]).glob(f"sw??_{tag[3:]}prh*.mat")), variable_names=["pitch", "fs"])
        fs = float(m["fs"].squeeze())
        d = max(1, int(round(fs / 5)))
        q = c[(c.tag == "sw" + tag) & (c.z > 100)].sort_values("sss")
        data.append(item(q.sss.values, None, np.degrees(m["pitch"].ravel()[::d]), fs / d, k))
for lo, hi in ((.005, .015), (.015, .03), (.03, .05), (.05, .08), (.08, .12), (.12, .16), (.16, .2), (.2, .3), (.3, .5)):
    for q in data:
        q["h"] = sg.hilbert(sg.sosfiltfilt(sg.butter(2, [lo, hi], "band", fs=q["f"], output="sos"), q["x"]))

    def go(move):
        out = []
        for whale in sorted({q["whale"] for q in data}):
            H, Y = [], []
            for q in data:
                if q["whale"] == whale:
                    s = int(rng.uniform(150, 600) * q["f"] * rng.choice([-1, 1])) if move else 0
                    H.append(q["h"][(q["i"] + s) % len(q["h"])]), Y.append(q["y"])
            H, Y = np.concatenate(H), np.concatenate(Y)
            x = np.c_[np.ones(len(H)), H.real, H.imag]
            b = np.linalg.lstsq(x.T @ x, x.T @ Y, rcond=None)[0]
            out.append(10 * (b[1] - 1j * b[2]))
        return np.mean(out)

    r, null = go(False), np.array([abs(go(True)) for _ in range(100)])
    print(f"{sys.argv[1]:9s} {lo} to {hi} Hz: gap changes by {abs(r):5.2f}% for 10 degrees (moved 97.5% {np.quantile(null, .975):.2f}), longest at {np.degrees(-np.angle(r)) % 360:.0f}")
