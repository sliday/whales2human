"""Could the test off the whale have seen a beat? Asked by a reader of the draft, after all scores. Exploration.

Usage: python3 -I experiments/sleeping-heart/blind.py S06_DIR
The movement of a sleeping whale is added to the record of a tag that has come off, sample by sample, and the
windows are scored again. In the planned band and in a narrower one, with the same tags asleep for comparison.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("offwhale", pathlib.Path(__file__).with_name("offwhale.py"))
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)
s, rng = o.s, np.random.default_rng(12)
folder = pathlib.Path(sys.argv[1])
tags = sorted(p.name[:9] for p in folder.glob("sw*prh*.mat"))


def look(a, fs, low):
    hp = sg.sosfiltfilt(sg.butter(3, [low, 4.6], "band", fs=fs, output="sos"), a, axis=0)
    e = s.envelope(hp, fs)
    h, t = s.beat(e, fs)
    return h, 60 / t, h > max(s.beat(s.shuffled(e, fs, rng), fs)[0] for _ in range(100)), 1000 * np.sqrt((hp ** 2).sum(1).mean())


off, asleep = [], []
for tag in tags:
    fs, A, p = s.load(folder, tag)
    rise = o.final_rise(p, A, fs)
    n = int(240 * fs)
    if rise:
        for a in np.arange(rise[0] + 120, rise[1] - 240, 240):
            off.append((tag, fs, A[int(a * fs):int(a * fs) + n]))
    for a, d in o.SLEEP.get(tag, []):
        for i in range(a + 60, a + d - 300, 240):
            w = A[int(i * fs):int(i * fs) + n]
            asleep.append((tag, w, 60 / s.beat(s.envelope(s.band(A[int((a + 60) * fs):int((a + d - 60) * fs)], fs), fs), fs)[1]))
for low in (1, 1.5, 2, 2.5):
    x = [look(w, fs, low) for _, fs, w in off]
    y = [look(w, 10., low) for _, w, _ in asleep]
    ok = [r for r, (_, _, k) in zip(y, asleep) if r[2] and abs(r[1] / k - 1) < .1]
    plus, n = 0, 0
    for tag, fs, w in off:
        if fs != 10:
            continue
        t2, v, k = asleep[rng.integers(len(asleep))]
        r = look(w + v, fs, low)
        plus += r[2] and abs(r[1] / k - 1) < .1
        n += 1
    print(f"{low} to 4.6 Hz: asleep, windows of 240 s, the usual rate found in {len(ok)} of {len(y)} ({100 * len(ok) / len(y):.0f}%), strength {np.median([r[3] for r in y]):.2f} mg | "
          f"off the whale a beat in {sum(r[2] for r in x)} of {len(x)} ({100 * np.mean([r[2] for r in x]):.0f}%), strength {np.median([r[3] for r in x]):.2f} mg | sleep added to it, usual rate found in {plus} of {n} ({100 * plus / n:.0f}%)", flush=True)
