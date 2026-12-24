"""After the vote: are the bursts a slow stroke of the tail? And do they go on when the body is as still as it gets?

Usage: python3 -I experiments/hump-heart/stroke.py HUMP_DIR S06_DIR      (NumPy, SciPy)
Coherence of the bursts (1 to 2.3 Hz) with the slow movement of the body (.05 to .6 Hz, best of the three axes) at the rate of the beat and at
twice the period (a stroke pushes twice), against the same with the slow movement moved in time by 20 s or more.
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("s", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
FS = s.FS


def coh(e, slow, rate):
    k = int(40 * FS)
    f, c = sg.coherence(e[:, None], slow, FS, nperseg=k, noverlap=k * 3 // 4, nfft=4 * k, axis=0)
    return max(c[np.argmin(np.abs(f - q / 60))].max() for q in (rate, rate / 2))


rng, rows = np.random.default_rng(2), []
for f in sorted(pathlib.Path(sys.argv[1]).glob("mn*prh.mat")):
    k = re.search(r"mn\d\d_\d+[ab]", f.name)[0]
    a, p = s.tag(f)
    slow = sg.sosfiltfilt(sg.butter(2, [.05, .6], "band", fs=FS, output="sos"), a, axis=0)
    for i, j in s.still(a, p):
        top, rate, pv, e = s.test(a[i:j], 300)
        c = coh(e, slow[i:j], rate)
        null = [coh(e, np.roll(slow[i:j], rng.integers(100, j - i - 100), axis=0), rate) for _ in range(100)]
        rows.append((k, rate, pv, c, np.mean(np.array(null) >= c), 1000 * np.sqrt((slow[i:j] ** 2).sum(1).mean()), p[i:j].mean()))
k = np.array([r[0] for r in rows])
rate, pv, c, pc, size, deep = np.array([r[1:] for r in rows]).T
sure, inside = pv < .01, (rate >= s.LOW) & (rate <= s.HIGH)
print("stretches with a beat at p < .01:")
for i in np.flatnonzero(sure):
    print(f"  {k[i]} {rate[i]:4.1f} a minute, {deep[i]:3.0f} m deep, slow movement {size[i]:4.1f} mg, coherence with it {c[i]:.2f}, by chance as high in {100 * pc[i]:.0f}%")
print(f"bursts go with the slow movement (chance below 5%): {np.sum(pc[sure] < .05)} of {sure.sum()} with a beat, {np.sum(pc[~sure] < .05)} of {(~sure).sum()} without")
free = pc >= .05
print(f"without those: rate 10 to 16 in {inside[free].sum()} of {free.sum()} ({100 * inside[free].mean():.0f}%), a beat in {sure[free].sum()} ({100 * sure[free].mean():.0f}%) on {len(set(k[free & sure]))} whales")
half = size < np.median(size)
for word, m in (("stiller half", half), ("less still half", ~half), ("deeper than 25 m", deep > 25), ("above 25 m", deep <= 25)):
    print(f"{word}: slow movement up to {size[m].max():.1f} mg, {m.sum()} stretches, rate 10 to 16 in {100 * inside[m].mean():.0f}%, a beat in {100 * sure[m].mean():.0f}%")
