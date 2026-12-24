"""After the score: inside one whale, does the push last longer when the next beat comes later? Usage: python3 -I gaps.py S06_DIR

Each beat is sorted by the gap to the next one, within its rest. The push of the third with short gaps is set against that of the third with
long gaps. The end of the push is where the smoothed median power has fallen below 15% of its height. A sway stretches with the gap.
Only gaps between .6 and 1.5 of the usual period, since a missed beat doubles the gap.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
s, rng = q.s, np.random.default_rng(1)
slopes = []
for tag, rests in {**s.SEEN, **s.HELD}.items():
    fs, A, _ = s.load(sys.argv[1], tag)
    short, long, g = [], [], []
    for a, d in rests:
        r = q.beats(A[int((a + 60) * fs):int((a + d - 60) * fs)], fs)
        if not r:
            continue
        W, period = r
        x = sg.resample_poly(s.band(A[int((a + 60) * fs):int((a + d - 60) * fs)], fs), q.UP, 1, axis=0) * 1000
        # places of the beats: where each cut fits the record exactly
        c = sg.fftconvolve(x[:, 0] ** 2 + x[:, 1] ** 2 + x[:, 2] ** 2, np.ones(W.shape[1]), "valid")
        e = (W ** 2).sum((1, 2))
        at, last = [], 0
        for w, v in zip(W, e):
            k = last + np.flatnonzero(np.abs(c[last:] - v) < 1e-6 * v)
            k = [i for i in k if np.allclose(x[i:i + len(w)], w)]
            at.append(k[0] if k else -1)
            last = k[0] if k else last
        at = np.array(at)
        gap = np.diff(at) / q.RATE
        ok = (at[:-1] >= 0) & (at[1:] >= 0) & (gap > .6 * period) & (gap < 1.5 * period)
        lo, hi = np.quantile(gap[ok], [1 / 3, 2 / 3])
        P = (W[:-1] ** 2).sum(2)
        short.append(P[ok & (gap <= lo)]), long.append(P[ok & (gap >= hi)])
        g.append((np.median(gap[ok & (gap <= lo)]), np.median(gap[ok & (gap >= hi)])))
    f = lambda L: q.length(q.smooth(np.median(np.concatenate([x[rng.integers(len(x), size=len(x))] for x in L]), 0)))
    n = lambda L: q.length(q.smooth(np.median(np.concatenate(L), 0)))
    a, b = np.mean(g, 0)
    k = np.log(n(long) / n(short)) / np.log(b / a)
    z = np.quantile([np.log(f(long) / f(short)) / np.log(b / a) for _ in range(200)], [.025, .975])
    slopes.append(k)
    print(f"{tag}: gaps {a:.2f} and {b:.2f} s, the push lasts {n(short):.2f} and {n(long):.2f} s, slope {k:+.2f} (95% {z[0]:+.2f} to {z[1]:+.2f})", flush=True)
v = np.array(slopes)
w = v[rng.integers(len(v), size=(4000, len(v)))].mean(1)
print(f"mean slope inside a tag {v.mean():+.2f} (95% over tags {np.quantile(w, .025):+.2f} to {np.quantile(w, .975):+.2f}); a heart asks for about 0 to +0.3, a sway for +1")
