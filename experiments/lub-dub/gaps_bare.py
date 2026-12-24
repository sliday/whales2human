"""The control that gaps.py lacked: the same measure on tags that float up without a whale. Usage: python3 -I gaps_bare.py S06_DIR"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import scipy.signal as sg

here = pathlib.Path(__file__).resolve().parent


def imp(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


q, o = imp(here / "score.py", "score"), imp(here.parent / "sleeping-heart" / "offwhale.py", "offwhale")
s, rng, v = q.s, np.random.default_rng(1), []
for f in sorted(pathlib.Path(sys.argv[1]).glob("sw*prh*.mat")):
    tag = re.match(r"(sw\d\d_\d+[a-d])", f.name)[1]
    fs, A, p = s.load(sys.argv[1], tag)
    rise = o.final_rise(p, A, fs)
    if not rise:
        continue
    a = A[int((rise[0] + 120) * fs):int((rise[1] - 120) * fs)]
    r = q.beats(a, fs)
    if not r:
        continue
    W, period = r
    x = sg.resample_poly(s.band(a, fs), q.UP, 1, axis=0) * 1000
    at, last = [], 0
    c = sg.fftconvolve((x ** 2).sum(1), np.ones(W.shape[1]), "valid")
    for w in W:
        e = (w ** 2).sum()
        k = [i for i in last + np.flatnonzero(np.abs(c[last:] - e) < 1e-6 * e) if np.allclose(x[i:i + len(w)], w)]
        at.append(k[0] if k else -1)
        last = k[0] if k else last
    at = np.array(at)
    gap = np.diff(at) / q.RATE
    ok = (at[:-1] >= 0) & (at[1:] >= 0) & (gap > .6 * period) & (gap < 1.5 * period)
    if ok.sum() < 40:
        continue
    lo, hi = np.quantile(gap[ok], [1 / 3, 2 / 3])
    P = (W[:-1] ** 2).sum(2)
    n = lambda k: q.length(q.smooth(np.median(P[k], 0)))
    S, L = ok & (gap <= lo), ok & (gap >= hi)
    g = np.median(gap[S]), np.median(gap[L])
    v.append(np.log(n(L) / n(S)) / np.log(g[1] / g[0]))
    print(f"{tag}: gaps {g[0]:.2f} and {g[1]:.2f} s, the 'push' lasts {n(S):.2f} and {n(L):.2f} s, slope {v[-1]:+.2f}")
v = np.array(v)
w = v[rng.integers(len(v), size=(4000, len(v)))].mean(1)
print(f"mean slope on {len(v)} bare tags {v.mean():+.2f} (95% {np.quantile(w, .025):+.2f} to {np.quantile(w, .975):+.2f})")
