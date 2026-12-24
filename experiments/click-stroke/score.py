"""Do hunting clicks keep time with the tail? See plan.md.

Usage: python3 -I experiments/click-stroke/score.py clall.txt S06_DIR --planted | --real
Needs NumPy, pandas and SciPy.
"""
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.signal as sg

TAGS = "14_106a 14_106b 14_114a 14_114b 14_119a 14_119b 15_061b 15_078a 15_078b 15_078c 15_085a 15_090a 15_090b 15_090c 15_091a 15_091b 15_097a 15_100a 15_100b 16_103a 16_133a".split()
rng = np.random.default_rng(1)


def load(clicks, folder, tag):
    m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"sw??_{tag.split('_')[1]}prh*.mat")), variable_names=["pitch", "fs"])
    fs = float(m["fs"].squeeze())
    k = max(1, int(round(fs / 5)))
    x, f = np.degrees(np.nan_to_num(m["pitch"].ravel()[::k])), fs / k  # five samples a second are plenty
    s = sg.hilbert(sg.sosfiltfilt(sg.butter(3, [.08, .3], "band", fs=f, output="sos"), x))
    phase, size = np.unwrap(np.angle(s)), np.abs(s)
    w = int(20 * f)
    ahead = pd.Series(np.diff(phase, prepend=phase[0])).rolling(2 * w + 1, center=True).min().values > 0
    good = ahead & (pd.Series(size).rolling(2 * w + 1, center=True).min().values > 1.5)
    q = clicks[clicks.tag == "sw" + tag].sort_values("sss")
    t, z = q.sss.values, q.z.values
    g = np.diff(t)
    ok = (g >= .2) & (g <= 2.5)
    run = np.convolve(ok, np.ones(21), "same") == 21
    y = np.log(g / pd.Series(g).rolling(21, center=True).median().values)
    keep = run & (z[:-1] > 100) & (np.abs(y) < .5)
    return f, phase, good, (t[:-1] + g / 2)[keep], y[keep]


def wave(phase, good, f, t, y, shift=0.):
    """Complex size of the wave once and twice a stroke, and the number of gaps used."""
    i = np.round((t + shift) * f).astype(int)
    i = i[(i >= 0) & (i < len(phase))] if shift == 0 else i % len(phase)
    n = min(len(i), len(y))
    i, v = i[:n], y[:n]
    u = good[i]
    p, v = phase[i[u]], v[u]
    x = np.c_[np.ones(len(p)), np.cos(p), np.sin(p), np.cos(2 * p), np.sin(2 * p)]
    b = np.linalg.lstsq(x.T @ x, x.T @ v, rcond=None)[0]
    return np.array([b[1] - 1j * b[2], b[3] - 1j * b[4]]), len(p)


def main():
    clicks = pd.read_csv(sys.argv[1], sep=" ", index_col=None)
    data = [load(clicks, sys.argv[2], t) for t in TAGS]
    count = [wave(f, g, r, t, y)[1] for r, f, g, t, y in data]
    print(f"tags {len(data)}, gaps in strokes {sum(count)} (from {min(count)} to {max(count)} a tag)")
    draw = lambda: np.concatenate([rng.uniform(30, 300, 1), rng.choice([-1, 1], 1)]).prod()
    shifts = 400 if "--planted" in sys.argv else 2000
    null = np.array([[wave(f, g, r, t, y, draw())[0] for r, f, g, t, y in data] for _ in range(shifts)])  # shifts, tags, waves
    group = np.abs(null.mean(1))
    if "--planted" in sys.argv:
        limit = np.quantile(group, .975, axis=0)
        print(f"97.5% of shifted sets below {100 * limit[0]:.2f}% once and {100 * limit[1]:.2f}% twice a stroke")
        for size in (0, .0025, .005, .01):
            hits = np.zeros(2)
            for _ in range(60):
                k = rng.integers(shifts)
                hits += np.abs((null[k] + size * np.exp(1j * .7)).mean(0)) > limit
            print(f"planted wave of {100 * size:.2f}%: found once {hits[0] / 60:.2f}, twice {hits[1] / 60:.2f}")
        return
    real = np.array([wave(f, g, r, t, y)[0] for r, f, g, t, y in data])
    own = (1 + (np.abs(null) >= np.abs(real)).sum(0)) / (1 + shifts)
    for k, name in enumerate(("once a stroke", "twice a stroke")):
        v = real[:, k].mean()
        boot = [np.abs(real[rng.integers(len(real), size=len(real)), k].mean()) for _ in range(4000)]
        print(f"{name}: wave of {100 * abs(v):.2f}% of the gap (shifted 97.5% {100 * np.quantile(group[:, k], .975):.2f}%, tags drawn anew {100 * np.quantile(boot, .0125):.2f} to {100 * np.quantile(boot, .9875):.2f}%), longest gaps at {np.degrees(-np.angle(v)) % 360 / (k + 1):.0f} degrees, p {(1 + np.sum(group[:, k] >= abs(v))) / (1 + shifts):.4f}")
        print(f"   each tag alone: size {100 * np.median(np.abs(real[:, k])):.2f}% in the median (shifted {100 * np.median(np.abs(null[:, :, k])):.2f}%), p < .05 in {(own[:, k] < .05).sum()} of {len(real)} tags; " + ", ".join(f"{t[3:]} {100 * abs(x):.1f}@{np.degrees(-np.angle(x)) % 360 / (k + 1):.0f}" for t, x in zip(TAGS, real[:, k])))


if __name__ == "__main__":
    main()
