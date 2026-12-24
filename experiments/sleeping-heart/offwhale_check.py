"""Second calculation for the second plan. Usage: offwhale_check.py S06_DIR

The method of check.py (differences, harmonic sum, no filter) on the last hour before and after the tag comes off.
Windows are found from depth alone: the last time the tag leaves 200 m upward slower than 0.5 m/s.
"""
import glob
import sys

import numpy as np
import scipy.io

rng = np.random.default_rng(7)


def strength(a):
    x = np.log(np.abs(a[2:] - 2 * a[1:-1] + a[:-2]).sum(1) + 1e-5)
    return np.clip(x - np.median(x), -2, 2)


def best(x, fs):
    n = 8 * len(x)
    p = np.abs(np.fft.rfft((x - x.mean()) * np.hanning(len(x)), n)) ** 2
    f = np.fft.rfftfreq(n, 1 / fs) * 60
    w = max(1, int(.25 / f[1]))
    p = np.convolve(p, np.ones(2 * w + 1) / (2 * w + 1), "same")
    grid = np.arange(4, 24, .05)
    at = lambda k: np.interp(grid * k, f, p)
    score = (at(1) + .5 * at(2) + .33 * at(3)) / np.median(p[(f > 4) & (f < 72)])
    return grid[score.argmax()], score.max()


def beat(a, fs):
    x = strength(a)
    r, h = best(x, fs)
    k = int(3 * fs)
    q = x[:len(x) // k * k].reshape(-1, k)
    return r, h > max(best(q[rng.permutation(len(q))].ravel(), fs)[1] for _ in range(100))


total = hits = 0
for path in sorted(glob.glob(f"{sys.argv[1]}/sw*prh*.mat")):
    m = scipy.io.loadmat(path, variable_names=["Aw", "p", "fs"])
    fs, a, p = float(m["fs"][0][0]), np.nan_to_num(m["Aw"]), np.nan_to_num(m["p"].ravel())
    z = p[::int(fs)]
    up = [i for i in range(300, len(z) - 300) if z[i] <= 200 < z[i - 1]]
    if not up:
        continue
    i = up[-1]
    slow = (z[i - 200] - z[i]) / 200
    b = a[int((i - 120) * fs):int((i + 240) * fs)]
    if not .1 < slow < .5 or b.std(0).max() > .03:
        continue
    out = []
    for j in range(i - 600, i + 480, 240):
        w = a[int(j * fs):int((j + 240) * fs)]
        if j > 0 and len(w) == int(240 * fs) and w.std(0).max() < .03 and z[j:j + 240].min() > 5:
            r, yes = beat(w, fs)
            out.append(f"{r:.1f}{'*' if yes else ''}")
            total += 1
            hits += yes
    print(path.split("/")[-1][:9], "off the whale, rate of the best rhythm, * above 100 shuffled:", " ".join(out))
print(f"beats in {hits} of {total} windows off the whale")
