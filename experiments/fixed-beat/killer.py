"""Does the beat of a killer whale's heart stretch when the heart slows? Beats from the electrocardiogram. See plan.md.

Usage: python3 -I killer.py corky_400hz.rda corky_ecg.rda --planted | --real      (NumPy, SciPy)
"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("rtable", pathlib.Path(__file__).with_name("rtable.py"))
r_ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r_)
rng = np.random.default_rng(1)
FS = 200
a, e = r_.read(sys.argv[1]), r_.read(sys.argv[2])
t0 = a["dt"][0]
n = int((a["dt"][-1] - t0) * FS)
X = np.c_[[np.interp(t0 + np.arange(n) / FS, a["dt"], np.asarray(a[k]) / 9.81 * 1000) for k in ("surge", "sway", "heave")]].T
Y = sg.sosfiltfilt(sg.butter(3, [2, 12], "band", fs=FS, output="sos"), X, axis=0)
beat = np.unique(np.asarray(e["dt"])[np.array(e["ecg_beat"], bool)])
beat = beat[np.r_[True, np.diff(beat) > .3]]
gap = np.r_[np.nan, np.diff(beat)]
at = ((beat - t0) * FS).astype(int)
ok = (at > FS) & (at < n - 3 * FS) & (gap > .6) & (gap < 2.2)
at, gap = at[ok], gap[ok]
LEN = int(1.7 * FS)
W = np.array([Y[i:i + LEN] for i in at])
q = np.sqrt((W ** 2).sum(2).mean(1))
keep = q < np.quantile(q, .7)  # the quietest 70% of beats, by the size of the movement alone
W, gap = W[keep], gap[keep]
T = np.arange(LEN) / FS
cut = np.quantile(gap, [1 / 3, 2 / 3])
SHORT, LONG = W[gap <= cut[0]], W[gap >= cut[1]]
g1, g2 = np.median(gap[gap <= cut[0]]), np.median(gap[gap >= cut[1]])
RATIO = np.log(g2 / g1)
START, LO, HI = .5, .45, 1.3  # s on the clock of the electrocardiogram, which runs about .6 s ahead of the tag


def stretch(m1, m2):
    """best factor k and shift s so that the long-gap curve at t is the short-gap curve at START + (t - START - s) / k"""
    w = (T >= LO) & (T <= HI)
    c = m2[w].T.ravel()
    f = lambda k, s: np.corrcoef(np.concatenate([np.interp((T[w] - START - s) / k + START, T, m1[:, j]) for j in range(3)]), c)[0, 1]
    v = max((f(k, s), k, s) for k in np.arange(.76, 1.33, .03) for s in np.arange(-.08, .081, .02))
    return max((f(k, s), k, s) for k in np.arange(v[1] - .03, v[1] + .031, .01) for s in np.arange(v[2] - .02, v[2] + .021, .01))


def draw(S, L, times):
    return np.array([np.log(stretch(np.median(S[rng.integers(len(S), size=len(S))], 0), np.median(L[rng.integers(len(L), size=len(L))], 0))[1]) / RATIO for _ in range(times)])


print(f"{len(W)} beats; gap before: short {g1:.2f} s ({len(SHORT)}), long {g2:.2f} s ({len(LONG)})")
if "--planted" in sys.argv:
    # both groups are drawn from all beats, whatever their gap, and the second is stretched by hand
    for true in (0, .25, .5):
        k, out = np.exp(true * RATIO), []
        for _ in range(60):
            o = rng.permutation(len(W))
            S, L = W[o[:len(SHORT)]], W[o[len(SHORT):len(SHORT) + len(LONG)]]
            m2 = np.median(L, 0)
            m2 = np.c_[[np.interp((T - START) / k + START, T, m2[:, j]) for j in range(3)]].T
            out.append(np.log(stretch(np.median(S, 0), m2)[1]) / RATIO)
        print(f"true exponent {true}: found {np.mean(out):+.2f}, spread {np.std(out):.2f}, 5 to 95% {np.quantile(out, .05):+.2f} to {np.quantile(out, .95):+.2f}", flush=True)
if "--real" in sys.argv:
    r, k, s = stretch(np.median(SHORT, 0), np.median(LONG, 0))
    b = draw(SHORT, LONG, 100)
    lo, hi = np.quantile(b, [.025, .975])
    word = "fixed" if hi < .15 else "stretches as in people" if lo > .15 else "undecided"
    print(f"THE VOTE: stretch {k:.2f}, shift {s:+.2f} s, likeness {r:.2f}; exponent {np.log(k) / RATIO:+.2f} (95% {lo:+.2f} to {hi:+.2f}) -> {word}")
