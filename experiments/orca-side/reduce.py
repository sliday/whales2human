"""Cuts the files of Zenodo 13308835 (50 samples a second, 2.1 GB) down to 5 a second. Usage: reduce.py FILE.mat OUT.npz

Depth and angles are taken at the sample, the raw axes as means of a fifth of a second.
"""
import sys

import numpy as np
import scipy.io

m = scipy.io.loadmat(sys.argv[1])
fs = float(np.squeeze(m["fs"]))
n = len(np.ravel(m["p"]))
i = np.round(np.arange(int(n / fs * 5)) * fs / 5).astype(int)
i, w = i[i < n], int(fs / 5)
keep = {x: np.ravel(m[x])[i].astype("f4") for x in ("p", "pitch", "roll", "head")}
for x in ("Aw", "Mw"):
    a = np.nan_to_num(m[x])
    keep[x] = np.stack([np.convolve(a[:, j], np.ones(w) / w, "same")[i] for j in range(3)], 1).astype("f4")
np.savez_compressed(sys.argv[2], fs=5.0, original_fs=fs, **keep)
