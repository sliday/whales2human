"""Second program, no shared code and no marks of the authors: do two whales turn on their sides, and dive, at the same time?

Usage: python3 -I check.py DIR      (NumPy, SciPy) with "<tag> 1Hzprh.mat"
A curve of each whale, 1 when it is more than 60 degrees on its side below 15 m and else 0, and one of depth. Correlation of the two whales in
windows of 2 h, best over lags of a minute either way, against the same with the other whale moved by 2 to 6 windows.
The neighbours are taken in the windows in which their positions, by `score.py`, are mostly within .5 km; the list is printed there by --windows.
"""
import sys

import numpy as np
import scipy.io


def curve(name):
    m = scipy.io.loadmat(f"{sys.argv[1]}/{name} 1Hzprh.mat", variable_names=["DN", "p", "roll"])
    sec = np.rint(m["DN"][:, 0] * 86400 - 719529 * 86400).astype(np.int64)
    n = sec[-1] - sec[0] + 1
    p, s = np.zeros(n), np.zeros(n)
    p[sec - sec[0]] = np.nan_to_num(m["p"][:, 0])
    s[sec - sec[0]] = (np.cos(np.nan_to_num(m["roll"][:, 0].astype(float))) < .5) & (m["p"][:, 0] > 15)
    return sec[0], p, s


def best(x, y, w=60):
    x = x - x.mean()
    out = []
    for h in range(-w, w + 1):
        v = y[w + h:len(y) - w + h]
        v = v - v.mean()
        u = x[w:len(x) - w]
        out.append((u @ v) / (np.sqrt((u @ u) * (v @ v)) + 1e-9))
    return max(out), int(np.argmax(out)) - w


for a, b, starts in (("Bm190916-TDR14", "Bm190916-TDR15", None), ("Bm160716-A20", "Bm160717-A21", [float(v) for v in open(sys.argv[2]).read().split()] if len(sys.argv) > 2 else [])):
    (ta, pa, sa), (tb, pb, sb) = curve(a), curve(b)
    if starts is None:
        starts = np.arange(max(ta, tb) + 1800, min(ta + len(pa), tb + len(pb)) - 9000, 7200)
    for word, x, y in (("on the side", sa, sb), ("depth", pa, pb)):
        real, null, lags = [], [], []
        cut = lambda t, k, z: z[int(t - k):int(t - k) + 7200] if t >= k and t - k + 7200 <= len(z) else None
        for t in starts:
            u, v = cut(t, ta, x), cut(t, tb, y)
            if u is None or v is None or u.std() == 0 or v.std() == 0:
                continue
            r, h = best(u, v)
            real.append(r)
            lags.append(h)
            for k in (-6, -5, -4, -3, -2, 2, 3, 4, 5, 6):
                v = cut(t + 7200 * k + 613, tb, y)
                if v is not None and v.std() > 0:
                    null.append(best(u, v)[0])
        print(f"{a} and {b}, {word}: {len(real)} windows of 2 h, median r {np.median(real):.2f} at a median lag of {-np.median(lags):+.0f} s, other times {np.median(null):.2f} (95% {np.quantile(null, .95):.2f}), above that in {np.sum(np.array(real) > np.quantile(null, .95))}")
