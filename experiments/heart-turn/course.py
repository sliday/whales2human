"""After the score: the beat minute by minute around the turn. Usage: course.py S06_DIR"""
import importlib.util
import pathlib
import sys

import numpy as np

sys.argv.append("--none")
spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
turn = [r for r in s.rests(s.TURN) if r[2] not in s.WEAK]
stay = [r for r in s.rests(s.STAY) if r[2] not in s.WEAK]
W = 60
at = np.arange(-300, 541, 30)


def line(r, t):
    fs, hp, _, u, a, d = r[:6]
    out = []
    for c in at:
        lo, hi = t + c - W / 2, t + c + W / 2
        out.append(s.rate(hp[int(lo * fs):int(hi * fs)], fs, u) if lo >= a + 30 and hi <= a + d - 30 else np.nan)
    return np.array(out)


def show(word, m):
    base = np.nanmean(np.log(m[:, (at >= -150) & (at <= -60)]), 1, keepdims=True)
    y = 100 * (np.log(m) - base)
    print(word)
    print("   s from the turn " + " ".join(f"{c:5d}" for c in at))
    print("   change, %       " + " ".join(f"{np.nanmean(v):+5.1f}" if np.isfinite(v).sum() >= 4 else "    ." for v in y.T))
    print("   read            " + " ".join(f"{np.isfinite(v).sum():5d}" for v in y.T))
    return y


y = show("12 turns", np.array([line(r, r[6]) for r in turn]))
for tag in ("sw15_078a", "sw15_085a", "sw15_090a"):
    show(tag, np.array([line(r, r[6]) for r in turn if r[2] == tag] * (1 if tag != "sw15_078a" else 2)))
show("rests without a turn, counted from second 340", np.array([line(r, r[4] + 340) for r in stay]))
for r in turn:
    fs, _, _, u, a, d, t = r
    v = np.array([[line(r, t)[k] for k in np.flatnonzero((at >= lo) & (at <= hi))] for lo, hi in ((-150, -60), (60, 150))])
    print(f"{r[2]} {a}: {np.nanmean(v[0]):.1f} before, {np.nanmean(v[1]):.1f} after")
# how long the turn takes, the depth before and after, and the pushes in it
import scipy.io
for tag, spans in s.TURN.items():
    if tag in s.WEAK:
        continue
    m = scipy.io.loadmat(next(pathlib.Path(sys.argv[1]).glob(f"{tag}prh*.mat")), variable_names=["pitch", "p", "fs"])
    fs = float(m["fs"].squeeze())
    sec = lambda v: np.array([np.median(v[int(i * fs):int((i + 1) * fs)]) for i in range(int(len(v) / fs))])
    pitch, depth = sec(np.degrees(np.nan_to_num(m["pitch"].ravel()))), sec(m["p"].ravel())
    for r in turn:
        if r[2] == tag:
            t = r[6]
            lo = max([k for k in range(t - 170, t) if pitch[k] < -55] or [t - 170])
            hi = min([k for k in range(t, t + 170) if pitch[k] > 55] or [t + 170])
            print(f"{tag} {r[4]}: from -55 to +55 degrees in {hi - lo} s, pitch 2 min before {pitch[t - 120]:.0f}, after {pitch[t + 120]:.0f}, depth {depth[t - 90]:.1f} to {depth[t + 90]:.1f} m")
