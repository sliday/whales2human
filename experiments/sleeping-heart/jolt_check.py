"""Second calculation for the fifth plan, no shared code. Usage: jolt_check.py S06_DIR  (NumPy, SciPy)"""
import glob
import random
import statistics as st
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

random.seed(3)
RESTS = {"sw15_078a": (11.1, [(4039, 1040), (5667, 986), (7292, 903)]), "sw14_114a": (14.7, [(6263, 1028)]), "sw15_078b": (10.9, [(4506, 1168), (6366, 1013), (8561, 603)]),
         "sw15_085a": (13.4, [(5839, 929), (7282, 694), (15190, 579), (16251, 543)]), "sw15_090a": (14.4, [(13494, 1130), (15104, 987), (16542, 964), (18086, 1127), (19728, 809)]),
         "sw15_100a": (15.5, [(4065, 1176), (5741, 782), (13440, 1459), (15487, 1114), (17188, 1166), (19070, 1102)])}
real, null = [], []
for tag, (rate, spans) in RESTS.items():
    m = scipy.io.loadmat(glob.glob(f"{sys.argv[1]}/{tag}prh*.mat")[0], variable_names=["Aw", "fs"])
    fs, A, gap = float(m["fs"][0][0]), np.nan_to_num(m["Aw"]), 60 / rate
    for a, d in spans:
        x = A[int((a + 60) * fs):int((a + d - 60) * fs)]
        v = np.abs(x[2:] - 2 * x[1:-1] + x[:-2]).sum(1)
        n = int(len(v) / fs)
        top = np.array([v[int(i * fs):int((i + 1) * fs)].max() for i in range(n)])
        hot = np.flatnonzero(top > 6 * np.median(top))
        smooth = np.convolve(np.log(v + 1e-5), np.ones(8) / 8, "same")
        peaks = sg.find_peaks(smooth, distance=int(.6 * gap * fs), prominence=.3)[0] / fs

        def change(t):
            step = lambda p: [b - a for a, b in zip(p, p[1:]) if .65 * gap < b - a < 1.35 * gap]
            before, after = step(peaks[(peaks > t - 42) & (peaks < t - 4)]), step(peaks[(peaks > t + 4) & (peaks < t + 42)])
            return np.log(st.median(before[-6:]) / st.median(after[:6])) if len(before) >= 4 and len(after) >= 4 else None
        first = [h for i, h in enumerate(hot) if i == 0 or h - hot[i - 1] > 10]
        got = [change(h + .5) for h in first if 50 <= h < n - 50 and not np.any((np.abs(hot - h) < 45) & (np.abs(hot - h) > 10))]
        got = [g for g in got if g is not None]
        calm = [c for c in (change(t) for t in range(50, n - 50, 3) if not len(hot) or np.abs(hot - t).min() >= 45) if c is not None]
        if got and len(calm) >= 5:
            real += got
            null.append((len(got), calm))
draws = [st.fmean([random.choice(c) for k, c in null for _ in range(k)]) for _ in range(5000)]
print(f"jolts {len(real)}: beat changes by {100 * (np.exp(st.fmean(real) - st.fmean(draws)) - 1):+.1f}%, faster after {sum(r > 0 for r in real)}, one-sided p {(1 + sum(x >= st.fmean(real) for x in draws)) / 5001:.4f}")
