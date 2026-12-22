"""Do the click times and the motion sensors of a tag share a clock?

See "Which clock is off" in next-click-plan.md. A foraging whale moves in a typical way around a pause in its
clicks. The curve of each tag is compared with the mean curve of the other tags, at lags up to 20 s.
  click_clock.py D            the reference tags only
  click_clock.py D --score    also sw15_091a and sw15_091b, whose coda clocks disagree
  click_clock.py D --missing  seconds missing from the sensor record, added after the score
"""
import re
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

from next_click import read, usual

SIDE, FAR, STEP = 600, 200, 11.23        # tenths of a second either side, largest lag, disputed shift in seconds
DISPUTED = {"sw15_091a": 6771, "sw15_091b": 6034}        # first coda of a later audio file, last one of the first


def movement(path):
    """Log change in acceleration, one-second mean, and depth, both at 10 Hz."""
    d = loadmat(path, squeeze_me=True, variable_names=["p", "A", "fs"])
    j, fs = np.linalg.norm(np.diff(d["A"], axis=0), axis=1), float(d["fs"])
    t, ok = np.arange(len(j)) / fs, np.isfinite(j)
    grid = np.arange(int(t[-1] * 10)) / 10
    j = np.interp(grid, t[ok], np.log(np.maximum(j[ok], 1e-6)))
    return np.convolve(j, np.ones(11) / 11, "same"), np.interp(grid, np.arange(len(d["p"])) / fs, d["p"])


def curves(t, moved, depth, since=0, until=np.inf):
    """Movement around the last click before a pause of 4 to 30 s and the first one after it, deeper than 200 m."""
    t = usual(t)
    g = np.diff(t)
    i = [k for k in np.flatnonzero((g > 4) & (g < 30)) if 10 < k < len(g) - 10
         and np.median(g[k - 10:k]) < 1.6 and np.median(g[k + 1:k + 11]) < 1.6]
    i = np.array([k for k in i if max(since, 100) < t[k] < min(until, len(moved) / 10 - 140)
                  and depth[int(t[k] * 10)] > 200], int)
    out = []
    for end in (0, 1):
        x = moved[(t[i + end] * 10).astype(int)[:, None] + np.arange(-SIDE, SIDE + 1)]
        out.append(x - x.mean(1, keepdims=True))
    return np.stack(out, 1)              # pause, start or end, time


def match(x, reference):
    """Correlation with the reference at each lag, averaged over starts and ends. Positive: movement comes late."""
    total = 0
    for a, m in zip(x, reference):
        b = np.lib.stride_tricks.sliding_window_view(a, len(m) - 2 * FAR)
        m = m[FAR:-FAR] - m[FAR:-FAR].mean()
        b = b - b.mean(1, keepdims=True)
        total = total + b @ m / np.sqrt((b**2).sum(1) * (m @ m))
    return total / 2


def lasting(depth, n=30, skip=7):
    """Step between straight lines through the 3 s before and after each moment, and their two speeds, per sample."""
    x = np.arange(n) - (n - 1) / 2
    w = np.lib.stride_tricks.sliding_window_view(np.asarray(depth, float), n)
    level, slope, i = w.mean(1), w @ x / (x @ x), np.arange(n + skip, len(depth) - n - skip)
    a, b = i - skip - n, i + skip
    return i, level[b] - level[a] - (slope[a] + slope[b]) * (skip + n / 2), slope[a], slope[b]


def missing(files):
    """The largest lasting step of each tag below 20 m, where the speed is the same on both sides."""
    for k, f in files.items():
        d = loadmat(f, squeeze_me=True, variable_names=["p", "fs"])
        p, fs = d["p"], float(d["fs"])
        i, step, before, after = lasting(p, int(3 * fs), int(.7 * fs))
        speed = (before + after) * fs / 2
        size = np.where((p[i] > 20) & (np.abs(before - after) * fs < .3) & (np.abs(speed) > .1), np.abs(step), 0)
        j = size.argmax()
        near = np.abs(np.diff(p[i[j] - int(fs):i[j] + int(fs)])).max()
        print(f"{k} largest lasting step {step[j]:6.2f} m at {i[j] / fs:8.1f} s, {step[j] / speed[j]:5.1f} s of travel, "
              f"{size[j] / np.quantile(size, .9999):.1f} times the 99.99% point, {near:.2f} m of it between two samples")


def line(name, x, reference, rng):
    r = match(x.mean(0), reference)
    boot = [match(x[rng.integers(len(x), size=len(x))].mean(0), reference) for _ in range(200)]
    lag = (np.argmax(boot, 1) - FAR) / 10
    at = [r[FAR + round(10 * s)] for s in (0, STEP, -STEP)]
    print(f"{name:26} pauses {len(x):3}  lag {(r.argmax() - FAR) / 10:5.1f} s, resampled within 3 s of zero "
          f"{(abs(lag) <= 3).mean():.2f}, of +{STEP} {(abs(lag - STEP) <= 3).mean():.2f}, of -{STEP} "
          f"{(abs(lag + STEP) <= 3).mean():.2f}  match at 0 {at[0]:.2f}, +{STEP} {at[1]:.2f}, -{STEP} {at[2]:.2f}", flush=True)
    return abs(r.argmax() - FAR) <= 30, at[0] > max(at[1:])


def main(root, mode=""):
    files = {re.search(r"sw\d\d_\d{3}[a-z]", f.name)[0]: f for f in sorted((root / "S06").iterdir())}
    if mode == "--missing":
        return missing(files)
    files.pop("sw16_134a", None)         # its depths do not match the click file
    score = mode == "--score"
    clicks = {k: v for k, v in read(root / "CUE" / "clall.txt", files).items() if len(v)}
    data = {k: (clicks[k], *movement(files[k])) for k in clicks if score or k not in DISPUTED}
    x, rng = {k: curves(*v) for k, v in data.items()}, np.random.default_rng(3)
    clear = [k for k in x if k not in DISPUTED and len(x[k]) >= 60]
    mean = {k: x[k].mean(0) for k in clear}
    good = [line(k, x[k], np.mean([m for q, m in mean.items() if q != k], 0), rng) for k in clear]
    print(f"{len(good)} reference tags, {sum(a for a, _ in good)} within 3 s of zero, {sum(b for _, b in good)} better at zero")
    if score:
        everyone = np.mean(list(mean.values()), 0)
        for k, cut in DISPUTED.items():
            line(k, x[k], everyone, rng)
            for part, span in ((", first audio file", (0, cut)), (", later files", (cut, np.inf))):
                y = curves(*data[k], *span)
                if len(y) >= 20:
                    line(k + part, y, everyone, rng)
                else:
                    print(k + part, len(y), "pauses, too few")


if __name__ == "__main__":
    main(Path(sys.argv[1]), *sys.argv[2:])
