"""Does the method still read the known heart of a blue whale at 5 samples a second? For the plan.

Usage: python3 -I experiments/hump-heart/thin.py bw180905_53_400hz.rda bw180905_53_10hz.rda bw180905_53_elg.rda      (NumPy, SciPy)
Needs experiments/heart-control/ of #2476.
"""
import contextlib
import io
import pathlib
import runpy
import sys

import numpy as np
import scipy.signal as sg

sys.argv = [*sys.argv[:4], "--truth"]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(pathlib.Path(__file__).resolve().parents[1] / "heart-control" / "score.py"))
heart, slow, truth, parts = (g[k] for k in ("heart", "slow", "truth", "parts"))
s0 = slow["dt"][0]
full = np.nan_to_num(np.asarray(slow["aw"]).reshape(3, -1).T)
thin = sg.decimate(full, 2, ftype="fir", axis=0)
for word, x, fs, hi in (("10 samples a second, 1 to 4.6 Hz", full, 10., 4.6), ("5 samples a second, 1 to 2.3 Hz", thin, 5., 2.3)):
    r = []
    for (a, b), (gap, _) in zip(parts, truth):
        if np.isfinite(gap):
            y = sg.sosfiltfilt(sg.butter(3, [1, hi], "band", fs=fs, output="sos"), x[int((a - s0) * fs):int((b - s0) * fs)], axis=0)
            r.append(heart.beat(heart.envelope(y, fs), fs)[1] / gap)
    print(f"{word}: right within 10% in {np.sum(np.abs(np.array(r) - 1) < .1)} of {len(r)} stretches")
