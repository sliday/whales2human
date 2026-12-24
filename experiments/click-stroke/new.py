"""Second plan. Usage: new.py SW17_DIR clall.txt S06_DIR S06_NEW_DIR --count | --real  (NumPy, pandas, SciPy)"""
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
rng = np.random.default_rng(3)
AIM = np.exp(-1j * np.radians([98, 212]))


def swing(x, f):
    v = sg.hilbert(sg.sosfiltfilt(sg.butter(3, [.08, .3], "band", fs=f, output="sos"), x))
    phase, size, w = np.unwrap(np.angle(v)), np.abs(v), int(20 * f)
    low = lambda q: pd.Series(q).rolling(2 * w + 1, center=True).min().values
    return phase, (low(np.diff(phase, prepend=phase[0])) > 0) & (low(size) > 1.5)


def gaps(t, z):
    g = np.diff(t)
    m = pd.Series(g).rolling(21, center=True).median().values
    y = np.log(g / m)
    keep = (np.convolve((g >= .2) & (g <= 2.5), np.ones(21), "same") == 21) & (z[:-1] > 100) & (np.abs(y) < .5)
    return keep, y, m


def norway():
    w = scipy.io.loadmat(sys.argv[1] + "/sw17_196a_data.mat", squeeze_me=True)["whale"]
    out = []
    for a, b in zip(w, scipy.io.loadmat(sys.argv[1] + "/sw17_196a_dive.mat", squeeze_me=True)["diving"]):
        t = np.atleast_1d(a["CLclean"]).astype(float)
        if len(t) < 60:
            continue
        x, z = (np.nan_to_num(np.atleast_1d(b[k]).astype(float))[::5] for k in ("pitch_data", "depth_data"))
        f, t0 = float(b["depth_fs"]) / 5, t - float(b["dive_start"])
        i = np.clip((t0 * f).astype(int), 0, len(x) - 1)
        keep, y, m = gaps(t0, z[i])
        floor = np.atleast_1d(a["bottom_dist"]).astype(float)
        floor = floor if len(floor) == len(t) else np.full(len(t), np.nan)  # some dives have none
        lf = np.log(np.where(floor > 0, floor, np.nan))
        lf = (lf - pd.Series(lf).rolling(21, center=True, min_periods=5).median().values)[:-1]
        out.append((*swing(x, f), f, (t0[:-1] + np.diff(t0) / 2)[keep], y[keep], m[keep], lf[keep]))
    return out


def dominica():
    d = pd.read_csv(sys.argv[2], sep=" ", index_col=None)
    out = []
    for tag in ("sw15_061a", "sw15_061c", "sw16_115b", "sw16_134a"):
        path = [p for k in sys.argv[3:5] for p in pathlib.Path(k).glob(f"{tag}prh*.mat")][0]
        c = scipy.io.loadmat(path, variable_names=["pitch", "fs"])
        fs = float(c["fs"].squeeze())
        k = max(1, int(round(fs / 5)))
        q = d[d.tag == tag].sort_values("sss")
        t = q.sss.values
        keep, y, m = gaps(t, q.z.values)
        x, f = np.degrees(np.nan_to_num(c["pitch"].ravel()[::k])), fs / k
        out.append((*swing(x, f), f, (t[:-1] + np.diff(t) / 2)[keep], y[keep], m[keep], np.zeros(keep.sum())))
    return out


def rows(item, shift=0):
    p, u, f, t, y, m, lf = item
    i = np.round((t + shift) * f).astype(int) % len(p)
    k = u[i]
    return p[i[k]], y[k], m[k], lf[k]


def wave(p, y, extra=None):
    x = np.c_[np.ones(len(p)), np.cos(p), np.sin(p), np.cos(2 * p), np.sin(2 * p)]
    if extra is not None:
        x = np.c_[x, extra]
    b = np.linalg.lstsq(x.T @ x, x.T @ y, rcond=None)[0]
    return np.array([b[1] - 1j * b[2], b[3] - 1j * b[4]]), b[5:]


def mean_wave(sets, joined, shifted=False):
    draw = lambda: rng.uniform(30, 300) * rng.choice([-1, 1]) if shifted else 0
    r = [rows(q, draw()) for q in sets]
    if joined:  # dives of one whale are one record
        return wave(np.concatenate([a[0] for a in r]), np.concatenate([a[1] for a in r]))[0]
    return np.mean([wave(a[0], a[1])[0] for a in r], 0)


for name, sets, joined in (("A. Norway, one whale", norway(), True), ("B. Dominica, four tags", dominica(), False)):
    null = np.array([mean_wave(sets, joined, True) for _ in range(1000)])
    turn = lambda v: (v * np.conj(AIM)).real
    r = [rows(q) for q in sets]
    print(f"{name}: records {len(sets)}, gaps in strokes {sum(len(a[0]) for a in r)}, chance limit 97.5% once {100 * np.quantile(turn(null)[:, 0], .975):.2f}%, twice {100 * np.quantile(turn(null)[:, 1], .975):.2f}%")
    if "--real" not in sys.argv:
        continue
    v = mean_wave(sets, joined)
    boot = []
    for _ in range(1000):
        j = [sets[k] for k in rng.integers(len(sets), size=len(sets))]
        boot.append(turn(mean_wave(j, joined)))
    lo, hi = 100 * np.quantile(boot, [.025, .975], axis=0)
    for k, word, period in ((0, "once", 1), (1, "twice", 2)):
        print(f"   {word}: wave {100 * abs(v[k]):.2f}% longest at {np.degrees(-np.angle(v[k])) % 360 / period:.0f} degrees, along the prediction {100 * turn(v)[k]:.2f}% (records drawn anew {lo[k]:.2f} to {hi[k]:.2f}), p {(1 + np.sum(turn(null)[:, k] >= turn(v)[k])) / 1001:.4f}")
    if joined:
        p, y, m, lf = (np.concatenate([a[k] for a in r]) for k in range(4))
        k = np.isfinite(lf)
        a, b = wave(p[k], y[k])[0], wave(p[k], y[k], lf[k])
        print(f"   gaps with a floor distance {k.sum()}: wave once {100 * abs(a[0]):.2f}%, with the floor in the model {100 * abs(b[0][0]):.2f}%, twice {100 * abs(a[1]):.2f}% and {100 * abs(b[0][1]):.2f}%, slope of the gap on the floor {b[1][0]:.3f}, wave of the floor distance itself {100 * abs(wave(p[k], lf[k])[0][0]):.2f}%")
        u, g = np.median(m), 2 * np.pi / np.median(np.concatenate([np.diff(q[0])[q[1][1:]] * q[2] for q in sets]))
        print(f"   usual gap {u:.2f} s, stroke {g:.1f} s, wave {1000 * u * abs(v[0]):.1f} ms, a delay swinging by 8 ms would give {8 * 2 * np.pi * u / g:.1f} ms")
