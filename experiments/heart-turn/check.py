"""Second calculation, no shared code. Usage: check.py S06_DIR  (NumPy, SciPy to read files)

No filter and no autocorrelation: absolute second differences, folded at trial periods; the period with the largest
contrast in 120 s before and after the turn, within 35% of the best for the whole rest.
"""
import glob
import sys

import numpy as np
import scipy.io

WITH = {"15_078a": [(4039, 1040, 499), (5667, 986, 378), (7292, 903, 292)], "15_085a": [(5839, 929, 335), (7282, 694, 219), (15190, 579, 197), (16251, 543, 196)],
        "15_090a": [(13494, 1130, 339), (15104, 987, 478), (16542, 964, 325), (18086, 1127, 442), (19728, 809, 450)]}
NONE = {"14_114a": [(6263, 1028)], "15_078b": [(4506, 1168), (6366, 1013), (8561, 603)], "15_100a": [(4065, 1176), (5741, 782), (13440, 1459), (15487, 1114), (17188, 1166), (19070, 1102)]}


def push(tag):
    m = scipy.io.loadmat(glob.glob(f"{sys.argv[1]}/sw{tag}prh*.mat")[0], variable_names=["Aw", "fs"])
    a, fs = np.nan_to_num(m["Aw"]), float(m["fs"][0][0])
    j = np.abs(np.diff(a, 2, axis=0)).sum(1)
    return np.log(j + 1e-4), fs


def fold(x, fs, periods):
    """Contrast of the first two harmonics at each trial period"""
    t = np.arange(len(x)) / fs
    x = x - np.convolve(x, np.ones(int(12 * fs)) / int(12 * fs), "same")
    x = x.clip(*np.quantile(x, [.01, .99]))
    return np.array([abs((x * np.exp(-2j * np.pi * t / p)).sum()) ** 2 + abs((x * np.exp(-4j * np.pi * t / p)).sum()) ** 2 for p in periods])


def rate(x, fs, usual=None):
    f = np.arange(6, 22, .05) if usual is None else np.arange(usual * .75, usual * 1.3, .02)
    return f[np.argmax(fold(x, fs, 60 / f))]


def usual(x, fs, a, d):
    v = [rate(x[int(s * fs):int((s + 120) * fs)], fs) for s in range(a + 60, a + d - 180, 60)]
    return np.median(v)


def step(x, fs, t, u):
    b, c = (rate(x[int(s * fs):int((s + 120) * fs)], fs, u) for s in (t - 150, t + 30))
    return np.log(c / b)


turned, calm = [], []
for tag, q in WITH.items():
    x, fs = push(tag)
    for a, d, t in q:
        turned.append((tag, t, step(x, fs, a + t, usual(x, fs, a, d))))
for tag, q in NONE.items():
    x, fs = push(tag)
    for a, d in q:
        u = usual(x, fs, a, d)
        calm += [(tag, t, step(x, fs, a + t, u)) for t in range(180, min(600, d - 180), 20)]
v, w = np.array([x[2] for x in turned]), np.array([x[2] for x in calm])
rng = np.random.default_rng(2)
near = [np.array([c[2] for c in calm if abs(c[1] - x[1]) <= 60]) for x in turned]
null = np.median([[rng.choice(n) for n in near] for _ in range(4000)], 1)
print("turns: " + ", ".join(f"{a[3:]} {100 * x:+.0f}%" for a, _, x in turned))
print(f"median change at the turn {100 * np.median(v):+.1f}%, rests without a turn {100 * np.median(w):+.1f}%, two-sided p {np.mean(np.abs(null - np.median(null)) >= abs(np.median(v) - np.median(null))):.4f}")
