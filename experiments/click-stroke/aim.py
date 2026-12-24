"""After the second score, exploration: muscle, or a beam that swings nearer and farther? Usage: aim.py SW17_DIR clall.txt S06_DIR S06_NEW_DIR"""
import contextlib
import importlib.util
import io
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.signal as sg

sys.argv.append("--count")
spec = importlib.util.spec_from_file_location("new", pathlib.Path(__file__).with_name("new.py"))
n = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(n)
rng = np.random.default_rng(5)
w = scipy.io.loadmat(sys.argv[1] + "/sw17_196a_data.mat", squeeze_me=True)["whale"]
v = scipy.io.loadmat(sys.argv[1] + "/sw17_196a_dive.mat", squeeze_me=True)["diving"]
D = []
for a, b in zip(w, v):
    t = np.atleast_1d(a["CLclean"]).astype(float) - float(b["dive_start"])
    if len(t) < 60:
        continue
    x, z = (np.nan_to_num(np.atleast_1d(b[k]).astype(float))[::5] for k in ("pitch_data", "depth_data"))
    f = float(b["depth_fs"]) / 5
    keep, y, m = n.gaps(t, z[np.clip((t * f).astype(int), 0, len(x) - 1)])
    fl = np.atleast_1d(a["bottom_dist"]).astype(float)
    fl = (fl if len(fl) == len(t) else np.full(len(t), np.nan))[:-1]
    D.append(dict(x=x, z=z, f=f, i=np.clip(np.round((t[:-1] + np.diff(t) / 2) * f).astype(int)[keep], 0, len(x) - 1), y=y[keep], m=m[keep], floor=fl[keep]))
cat = lambda k: np.concatenate([d[k] for d in D])
fl = cat("floor")
print("floor distance: quantiles", np.nanquantile(fl, [.05, .25, .5, .75, .95]).round(1), "| step between clicks, 95%:", round(float(np.nanquantile(np.abs(np.diff(fl)), .95)), 3), "| gap medians", np.quantile(cat("m"), [.1, .5, .9]).round(2))


def row(name, pick, lo, hi, least=1.5):
    def go(move):
        P, Y = [], []
        for d in D:
            h = sg.hilbert(sg.sosfiltfilt(sg.butter(3, [lo, hi], "band", fs=d["f"], output="sos"), d["x"]))
            i = d["i"]
            if move:
                i = (i + int(rng.uniform(30, 300) * d["f"] * rng.choice([-1, 1]))) % len(h)
            k = pick(d) & (np.abs(h[i]) > least)
            P.append(np.angle(h[i][k])); Y.append(d["y"][k])
        P, Y = np.concatenate(P), np.concatenate(Y)
        return n.wave(P, Y)[0][0], len(P)
    r, c = go(False)
    null = np.array([abs(go(True)[0]) for _ in range(100)])
    print(f"{name:34s} gaps {c:6d} wave {100 * abs(r):5.2f}% (moved {100 * np.quantile(null, .975):.2f}) longest at {np.degrees(-np.angle(r)) % 360:.0f}")


for lo, hi in ((.015, .03), (.03, .05), (.05, .08), (.08, .12), (.12, .16), (.16, .2), (.2, .3), (.3, .5)):
    row(f"{lo} to {hi} Hz", lambda d: np.ones(len(d["y"]), bool), lo, hi, .75)
slow = lambda d: pd.Series(d["x"]).rolling(int(30 * d["f"]), center=True, min_periods=1).mean().values[d["i"]]
row("way down", lambda d: slow(d) < -30, .08, .3)
row("level", lambda d: np.abs(slow(d)) <= 30, .08, .3)
row("way up", lambda d: slow(d) > 30, .08, .3)
for a, b in ((.2, .35), (.35, .6), (.6, 2.5)):
    row(f"usual gap {a} to {b} s", lambda d: (d["m"] >= a) & (d["m"] < b), .08, .3)
