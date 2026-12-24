"""After the vote, after a remark in review: does the vote hang on the threshold of the peaks in the true rate?

Usage: python3 -I experiments/heart-control/threshold.py bw180905_53_400hz.rda bw180905_53_10hz.rda bw180905_53_elg.rda      (NumPy, SciPy)
"""
import os
import sys

import numpy as np
import scipy.signal as sg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as s

s0 = s.slow["dt"][0]
B = np.nan_to_num(np.asarray(s.slow["aw"]).reshape(3, -1).T)
own = np.array([s.heart.beat(s.heart.envelope(s.heart.band(B[int((a - s0) * 10):int((b - s0) * 10)], 10.), 10.), 10.)[1] for a, b in s.parts])
curve = [s.h[int((a - s.t0) * s.FS):int((b - s.t0) * s.FS)] for a, b in s.parts]


def vote(name, gap, beats=""):
    ok = np.isfinite(gap)
    near = np.abs(own[ok] / gap[ok] - 1) < .1
    print(f"{name}: {beats}median gap {np.nanmedian(gap):.1f} s, rate within 10% in {near.sum()} of {ok.sum()} ({100 * near.mean():.0f}%)")


for share in (.2, .25, .3, .35, .4, .45, .5):
    gap, n = [], 0
    for x in curve:
        k = sg.find_peaks(x, distance=2 * s.FS, prominence=share * (np.quantile(x, .98) - np.quantile(x, .05)))[0]
        gap.append(np.median(np.diff(k)) / s.FS if len(k) >= 4 else np.nan)
        n += len(k)
    vote(f"peaks above {share:.2f} of the range{' (the vote)' if share == .35 else ''}", np.array(gap), f"{n} beats, ")

# no threshold at all: the highest peak of the autocorrelation of the same curve, gaps of 3 to 20 s
gap = []
for x in curve:
    x = x[::20] - x.mean()  # 20 samples a second
    r = sg.correlate(x, x, "full", "fft")[len(x) - 1:] / np.arange(len(x), 0, -1)
    top = min(400, int(len(x) * .5))
    k = sg.find_peaks(r[:top])[0]
    k = k[k >= 60]
    gap.append(k[np.argmax(r[k])] / 20 if len(k) else np.nan)
vote("autocorrelation of the 400-sample record, no threshold", np.array(gap))
