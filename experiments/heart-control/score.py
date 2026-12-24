"""Would the method of T-1773 find a proven heart? The blue whale of Czapanskiy and colleagues at 10 samples a second. See plan.md.

Usage: python3 -I experiments/heart-control/score.py bw180905_53_400hz.rda bw180905_53_10hz.rda bw180905_53_elg.rda --truth | --real      (NumPy, SciPy)
"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.signal as sg

here = pathlib.Path(__file__).resolve().parent


def imp(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


read = imp(here / "rtable.py", "rtable").read
heart = imp(here.parent / "sleeping-heart" / "score.py", "heart")  # the method as it was scored, not changed
rng = np.random.default_rng(1)
fast, slow, calm = (read(p) for p in sys.argv[1:4])
parts = [(a, b) for a, b in zip(calm["start"], calm["stop"]) if b - a >= 60]

# the beats after the authors' way: 1 to 10 Hz, jerk by Savitzky-Golay, Shannon entropy, two running means of 2 s, peaks 2 s apart or more
FS = 400
t0 = fast["dt"][0]
A = np.c_[fast["surge"], fast["sway"], fast["heave"]]
A = sg.sosfiltfilt(sg.butter(5, [1, 10], "band", fs=FS, output="sos"), A, axis=0)
j = np.abs(sg.savgol_filter(A, 11, 3, deriv=1, axis=0))
h = -(j * np.log(j + 1e-12)).sum(1)
w = np.ones(2 * FS) / (2 * FS)
h = np.convolve(np.convolve(h, w, "same"), w, "same")
truth = []
for a, b in parts:
    x = h[int((a - t0) * FS):int((b - t0) * FS)]
    k = sg.find_peaks(x, distance=2 * FS, prominence=.35 * (np.quantile(x, .98) - np.quantile(x, .05)))[0]
    truth.append((np.median(np.diff(k)) / FS if len(k) >= 4 else np.nan, len(k)))
truth = np.array(truth)
print(f"{len(parts)} still stretches of 60 s or more; beats by the authors' way {int(truth[:, 1].sum())}, gap {np.nanmin(truth[:, 0]):.1f} to {np.nanmax(truth[:, 0]):.1f} s, median {np.nanmedian(truth[:, 0]):.1f}")
if "--real" in sys.argv:
    s0 = slow["dt"][0]
    B = np.nan_to_num(np.asarray(slow["aw"]).reshape(3, -1).T)
    near = found = both = n = 0
    for (a, b), (gap, k) in zip(parts, truth):
        if not np.isfinite(gap):
            continue
        x = B[int((a - s0) * 10):int((b - s0) * 10)]
        e = heart.envelope(heart.band(x, 10.), 10.)
        top, period = heart.beat(e, 10.)
        p = (1 + sum(heart.beat(heart.shuffled(e, 10., rng), 10.)[0] >= top for _ in range(500))) / 501
        ok = abs(period / gap - 1) < .1
        n, near, found, both = n + 1, near + ok, found + (p < .01), both + (ok and p < .01)
        print(f"{(a - s0) / 60:5.1f} min, {b - a:4.0f} s: authors' way {60 / gap:4.1f} a minute ({k} beats), method of T-1773 {60 / period:4.1f}, height {top:.2f}, p {p:.3f}{'  within 10%' if ok else ''}")
    print(f"THE VOTE: rate within 10% in {near} of {n} ({100 * near / n:.0f}%)")
    print(f"beside it: a beat by the rule of T-1773 (p < .01) in {found} of {n}, of these within 10% {both}")
