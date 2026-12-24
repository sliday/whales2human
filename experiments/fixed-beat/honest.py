"""Could aligning make the beats alike? Usage: python3 -I honest.py S06_DIR

Beats are aligned on the part from 1 s before to .3 s after the middle ALONE. Everything is then judged on the part from .5 to 2 s after it,
which no step has looked at. The same on tags that float up without a whale. Three numbers for each tag:
likeness of the later part in beats with short and with long gaps, the same for the later part of a random moment, and the exponent of the time
of the later part on the gap before. A planted stretch (exponent .5 and 1, each beat stretched in the record of the long gaps) shows that one would be seen.
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import scipy.signal as sg

here = pathlib.Path(__file__).resolve().parents[1] / "sleeping-heart"


def imp(name):
    spec = importlib.util.spec_from_file_location(name, here / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


s, o = imp("score"), imp("offwhale")
rng = np.random.default_rng(1)
R = 40
T = np.arange(-2 * R, 4 * R) / R
FIT = slice(-R, int(.3 * R))
LATE = (T >= .5) & (T <= 2)
START = -.6


def beats(a, fs):
    hp = s.band(a, fs)
    e = s.envelope(hp, fs)
    period = s.beat(e, fs)[1]
    at = sg.find_peaks(e, distance=int(.6 * period * fs), prominence=.5)[0] * 4
    x = sg.resample_poly(hp, 4, 1, axis=0) * 1000
    move = np.arange(-R // 2, R // 2 + 1)
    at = at[(at > 4 * R) & (at < len(x) - 6 * R)]
    for _ in range(12):
        cut = np.array([x[i + FIT.start:i + FIT.stop] for i in at])
        total = cut.sum(0)
        new = np.array([i + move[np.argmax([(x[i + h + FIT.start:i + h + FIT.stop] * (total - c)).sum() for h in move])] for i, c in zip(at, cut)])
        new = np.clip(new, 3 * R, len(x) - 5 * R)
        if (new == at).all():
            break
        at = new
    at = np.unique(at)
    return x, at[np.r_[True, np.diff(at) > .5 * period * R]], period


def stretch(m1, m2):
    c = m2[LATE].T.ravel()
    f = lambda k: np.corrcoef(np.concatenate([np.interp((T[LATE] - START) / k + START, T, m1[:, j]) for j in range(3)]), c)[0, 1]
    v = max((f(k), k) for k in np.arange(.7, 1.45, .01))
    return v


def one(name, pieces, fs):
    S, L, N, g = [], [], [], []
    for a in pieces:
        x, at, period = beats(a, fs)
        gap = np.diff(at) / R
        ok = (gap > .6 * period) & (gap < 1.5 * period)
        if ok.sum() < 20:
            continue
        q = np.quantile(gap[ok], [1 / 3, 2 / 3])
        W = np.array([x[i - 2 * R:i + 4 * R] for i in at[1:]])
        S.append(W[ok & (gap <= q[0])]), L.append(W[ok & (gap >= q[1])])
        N.append(np.array([x[i - 2 * R:i + 4 * R] for i in rng.integers(3 * R, len(x) - 5 * R, size=len(L[-1]))]))
        g.append((np.median(gap[ok & (gap <= q[0])]), np.median(gap[ok & (gap >= q[1])])))
    if not S:
        return None
    S, L, N, (g1, g2) = np.concatenate(S), np.concatenate(L), np.concatenate(N), np.mean(g, 0)
    r = np.log(g2 / g1)
    m = lambda W: np.median(W, 0)
    a = np.corrcoef(m(S)[LATE].ravel(), m(L)[LATE].ravel())[0, 1]
    n = np.corrcoef(m(S)[LATE].ravel(), m(N)[LATE].ravel())[0, 1]
    v = stretch(m(S), m(L))
    b = [np.log(stretch(m(S[rng.integers(len(S), size=len(S))]), m(L[rng.integers(len(L), size=len(L))]))[1]) / r for _ in range(60)]
    seen = []
    for true in (.5, 1):
        k = np.exp(true * r)
        Z = np.array([np.c_[[np.interp((T - START) / k + START, T, w[:, j]) for j in range(3)]].T for w in L])
        seen.append(np.log(stretch(m(S), m(Z))[1]) / r)
    print(f"{name}: {len(S)} and {len(L)} beats, gaps {g1:.1f} and {g2:.1f} s | later part alike r {a:+.2f} (random moments {n:+.2f}) | exponent {np.log(v[1]) / r:+.2f} (95% {np.quantile(b, .025):+.2f} to {np.quantile(b, .975):+.2f}) | planted .5 and 1 read as {seen[0]:+.2f} and {seen[1]:+.2f}", flush=True)
    return a, np.log(v[1]) / r


print("whales at rest")
for tag, rests in {**s.SEEN, **s.HELD}.items():
    fs, A, _ = s.load(sys.argv[1], tag)
    one(tag, [A[int((a + 60) * fs):int((a + d - 60) * fs)] for a, d in rests], fs)
print("tags that float up without a whale")
v = []
for f in sorted(pathlib.Path(sys.argv[1]).glob("sw*prh*.mat")):
    tag = re.match(r"(sw\d\d_\d+[a-d])", f.name)[1]
    fs, A, p = s.load(sys.argv[1], tag)
    rise = o.final_rise(p, A, fs)
    if rise:
        v.append(one(tag, [A[int((rise[0] + 120) * fs):int((rise[1] - 120) * fs)]], fs))
v = np.array([x for x in v if x])
print(f"bare tags: later part alike r {np.median(v[:, 0]):+.2f} in the median, from {v[:, 0].min():+.2f} to {v[:, 0].max():+.2f}")
