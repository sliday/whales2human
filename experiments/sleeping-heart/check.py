"""Second calculation, no shared code. Usage: check.py S06_DIR  (NumPy, SciPy to read the files)

Difference of samples in place of a filter, spectrum of its strength, sum over the first three harmonics.
"""
import glob
import sys

import numpy as np
import scipy.io

RESTS = """sw14_114a 6263 1028
sw15_078b 4506 1168
sw15_078b 6366 1013
sw15_078b 8561 603
sw15_085a 5839 929
sw15_085a 7282 694
sw15_085a 15190 579
sw15_085a 16251 543
sw15_090a 13494 1130
sw15_090a 15104 987
sw15_090a 16542 964
sw15_090a 18086 1127
sw15_090a 19728 809
sw15_090b 12053 1104
sw15_090b 13652 884
sw15_090b 15099 959
sw15_090b 16636 1126
sw15_090b 18272 796
sw15_100a 4065 1176
sw15_100a 5741 782
sw15_100a 13440 1459
sw15_100a 15487 1114
sw15_100a 17188 1166
sw15_100a 19070 1102
sw15_100b 10683 1472
sw15_100b 12748 1170
sw15_100b 14429 1131
sw15_100b 16324 1084"""
rng = np.random.default_rng(6)
hits = 0
for line in RESTS.splitlines():
    tag, s, d = line.split()
    m = scipy.io.loadmat(glob.glob(f"{sys.argv[1]}/{tag}prh*.mat")[0], variable_names=["Aw", "fs"])
    fs = float(m["fs"][0][0])
    a = np.nan_to_num(m["Aw"])[int((int(s) + 60) * fs):int((int(s) + int(d) - 60) * fs)]
    x = np.log(np.abs(a[2:] - 2 * a[1:-1] + a[:-2]).sum(1) + 1e-5)
    x = np.clip(x - np.median(x), -2, 2)

    def best(x):
        n = 8 * len(x)
        p = np.abs(np.fft.rfft((x - x.mean()) * np.hanning(len(x)), n)) ** 2
        f = np.fft.rfftfreq(n, 1 / fs) * 60
        w = max(1, int(.25 / f[1]))
        p = np.convolve(p, np.ones(2 * w + 1) / (2 * w + 1), "same")
        grid = np.arange(4, 24, .05)
        at = lambda k: np.interp(grid * k, f, p)
        floor = np.median(p[(f > 4) & (f < 72)])
        score = at(1) / floor + .5 * at(2) / floor + .33 * at(3) / floor
        return grid[score.argmax()], score.max()
    rate, height = best(x)
    k = int(3 * fs)
    null = []
    for _ in range(200):
        q = x[:len(x) // k * k].reshape(-1, k)
        null.append(best(q[rng.permutation(len(q))].ravel())[1])
    p = (1 + sum(v >= height for v in null)) / 201
    hits += p < .01
    print(f"{tag} rest at {s:>5}: {rate:5.1f} a minute, height {height:.0f} (shuffled 99% {np.quantile(null, .99):.0f}), p {p:.3f}")
print(f"a beat in {hits} of {len(RESTS.splitlines())} rests")
