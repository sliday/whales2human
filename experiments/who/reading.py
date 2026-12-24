"""How often does noise make us read the spacing of one whale wrongly? Every other click of a track, each half read by itself.    python3 reading.py FOLDER [...]    from pull.py"""
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import find_peaks

import who as W
import length

q = length.LAG[length.KEEP] * 1e3
slow, flat = int(1.2 / (q[1] - q[0])) | 1, (q > 7) & (q < 11)


def read(c):
    m = c - median_filter(c, slow)
    s = 1.48 * np.median(abs(m[flat] - np.median(m[flat])))
    i, a = find_peaks(m / s, prominence=3)
    ok = (q[i] > W.LOW) & (q[i] < W.HIGH)
    top = sorted(zip(a["prominences"][ok], q[i][ok]), reverse=True)
    return top[0][1] if top and top[0][0] >= W.STRONG and (len(top) < 2 or top[0][0] >= W.LEAD * top[1][0]) else np.nan


gap = []
for path in sorted(p for w in sys.argv[1:] for p in Path(w).glob("*.npz") if ".part" not in p.name):
    with np.load(path) as z:
        for k in (x for x in z.files if x[0] == "w"):
            c = z[k] / np.median(z[k][..., q > 5], axis=-1, keepdims=True)
            gap.append([read(h.mean(0)) for h in c])                                # halves, hydrophones, lags
g = np.array(gap)
g = abs(g[:, 0] - g[:, 1])[np.isfinite(g).all(1)]
print(len(gap), "tracks,", len(g), "clear in both halves: less than 0.1 ms apart", f"{(g < .1).mean():.1%}, 0.1 to 0.3 {((g >= .1) & (g < .3)).mean():.1%}, 0.3 to 0.5 {((g >= .3) & (g < .5)).mean():.1%}, more than 0.5 {(g >= .5).mean():.1%}")
