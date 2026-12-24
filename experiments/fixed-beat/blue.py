"""Does the beat of a blue whale's heart stretch when the heart slows in a dive? See plan.md.

Usage: python3 -I blue.py bw180905_53_400hz.rda bw180905_53_elg.rda [--planted]      (NumPy, SciPy)
Files from github.com/FlukeAndFeather/cetaceanbcg, data CC0. The stretches without movement are those that the authors marked by eye.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("rtable", pathlib.Path(__file__).with_name("rtable.py"))
r_ = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r_)
read, rng = r_.read, np.random.default_rng(1)
FS = 50
a, calm = read(sys.argv[1]), read(sys.argv[2])
n = len(a["dt"]) // 8 * 8
t0 = a["dt"][:8].mean()
X = np.c_[a["surge"], a["sway"], a["heave"]][:n].reshape(-1, 8, 3).mean(1) * 1000  # 50 Hz, thousandths of g


def band(lo, hi):
    return sg.sosfiltfilt(sg.butter(3, [lo, hi], "band", fs=FS, output="sos"), X, axis=0)


Y = band(1, 10)
env = sg.sosfiltfilt(sg.butter(2, .6, fs=FS, output="sos"), np.log(np.sqrt((Y ** 2).sum(1)) + 1e-3))
at = []
for start, stop in zip(calm["start"], calm["stop"]):
    i, j = int((start - t0) * FS) + 100, int((stop - t0) * FS) - 100
    if j - i < 40 * FS:
        continue
    v = (env[i:j] - env[i:j].mean()) / env[i:j].std()
    c = np.fft.irfft(np.abs(np.fft.rfft(v, 2 * len(v))) ** 2)[:20 * FS] / np.arange(len(v), len(v) - 20 * FS, -1)
    c /= c[0]
    k = np.arange(3 * FS, 20 * FS - 1)
    k = k[(c[k] >= c[k - 1]) & (c[k] >= c[k + 1])]
    top = k[c[k] >= .7 * c[k].max()][0]
    if c[top] > .25:
        at += list(sg.find_peaks(v, distance=int(.6 * top), prominence=.7)[0] + i)
at = np.array([i for i in at if 10 * FS < i < len(Y) - 15 * FS])
for _ in range(12):  # each beat on the mean of the others, 2 s on each side
    cut = np.array([Y[i - 2 * FS:i + 2 * FS] for i in at])
    cut /= np.sqrt((cut ** 2).sum((1, 2)))[:, None, None]
    total = cut.sum(0)
    new = np.array([i + max(range(-FS, FS + 1), key=lambda h: (Y[i + h - 2 * FS:i + h + 2 * FS] * (total - c)).sum()) for i, c in zip(at, cut)])
    if (new == at).all():
        break
    at = new
at = np.unique(at)
y = band(.3, 6)
T = np.arange(-2 * FS, 6 * FS) / FS
START = -.95  # s, where the beat begins
cuts = lambda k: np.array([y[i - 2 * FS:i + 6 * FS] for i in k])
before, after = np.r_[np.nan, np.diff(at) / FS], np.r_[np.diff(at) / FS, np.nan]
inside = (at > 5 * FS) & (at < len(y) - 9 * FS)


def stretch(m1, m2, lo, hi):
    """best factor k and shift s so that m2 at t is m1 at START + (t - START - s) / k"""
    w = (T >= lo) & (T <= hi)
    c = m2[w].T.ravel()
    f = lambda k, s: np.corrcoef(np.concatenate([np.interp((T[w] - START - s) / k + START, T, m1[:, j]) for j in range(3)]), c)[0, 1]
    v = max((f(k, s), k, s) for k in np.arange(.8, 1.42, .02) for s in np.arange(-.12, .13, .04))
    return max((f(k, s), k, s) for k in np.arange(v[1] - .02, v[1] + .021, .004) for s in np.arange(v[2] - .04, v[2] + .041, .01))


mean = lambda W: np.median(W, 0)
again = lambda W: np.median(W[rng.integers(len(W), size=len(W))], 0)
print(f"{len(at)} beats")
for word, r in (("gap before", before), ("gap after", after)):
    ok = inside & (r > 5.5) & (r < 18)
    q = np.quantile(r[ok], [1 / 3, 2 / 3])
    A, B = ok & (r <= q[0]), ok & (r >= q[1])
    ra, rb = np.median(r[A]), np.median(r[B])
    A, B = cuts(at[A]), cuts(at[B])
    ratio = np.log(rb / ra)
    if "--planted" in sys.argv:
        if word == "gap after":
            break
        both = np.concatenate([A, B])
        for true in (0, .2, .5):
            out = []
            for _ in range(20):
                o = rng.permutation(len(both))
                m = mean(both[o[:len(A)]])
                m2 = mean(both[o[len(A):]])
                m2 = np.c_[[np.interp((T - START) / np.exp(true * ratio) + START, T, m2[:, j]) for j in range(3)]].T
                out.append(np.log(stretch(m, m2, -1, 3.5)[1]) / ratio)
            print(f"true exponent {true}: found {np.mean(out):+.2f}, spread {np.std(out):.3f}", flush=True)
        break
    for name, lo, hi in (("whole", -1, 3.5), ("first half", -1, 1.25), ("second half", 1.25, 3.5)):
        r1, k, s = stretch(mean(A), mean(B), lo, hi)
        b = [np.log(stretch(again(A), again(B), lo, hi)[1]) / ratio for _ in range(40)]
        print(f"{word}, {ra:.1f} s ({len(A)} beats) against {rb:.1f} s ({len(B)}), {name}: stretch {k:.3f}, likeness {r1:.2f}, exponent {np.log(k) / ratio:+.3f} (95% {np.quantile(b, .025):+.3f} to {np.quantile(b, .975):+.3f})", flush=True)
if "--planted" not in sys.argv:
    # second way, beat by beat: five marks of the curve, each found within .25 s of its usual place
    ok = inside & (before > 5.5) & (before < 18)
    fine = sg.resample_poly(y, 5, 1, axis=0)

    def place(axis, t, sign):
        w = np.arange(int((t - .25) * 5 * FS), int((t + .25) * 5 * FS))
        j = [int(np.argmax(sign * fine[i * 5 + w, axis])) for i in at[ok]]
        return np.array([w[i] / (5 * FS) if 0 < i < len(w) - 1 else np.nan for i in j])

    first = place(0, -.6, -1)
    for axis, t, sign in ((2, .85, 1), (1, 1., 1), (1, 1.65, -1), (1, 2.45, 1), (2, 2.9, 1)):
        d = place(axis, t, sign) - first
        m = np.isfinite(d)
        x, z = np.log(before[ok][m]), np.log(d[m])
        b = [np.polyfit(x[k], z[k], 1)[0] for k in (rng.integers(m.sum(), size=m.sum()) for _ in range(1000))]
        print(f"mark {np.median(d[m]):.2f} s after the first trough, {m.sum()} beats: exponent on the gap before {np.polyfit(x, z, 1)[0]:+.3f} ({np.quantile(b, .025):+.3f} to {np.quantile(b, .975):+.3f})")
