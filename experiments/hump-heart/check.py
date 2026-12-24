"""Second program, no shared code: the beat of still humpbacks from the spectrum of the jerk.

Usage: python3 -I experiments/hump-heart/check.py HUMP_DIR      (NumPy, SciPy)
Still: by pieces of 20 s, below 3 m, no change of depth above 3 m, spread of the slow acceleration (means of 1 s) around a
straight line below .02 g on every axis. (A first version did not take out the line and kept 7 stretches only.)
Strength of the shaking: size of the difference of neighbouring samples after a high pass at 1 Hz, its logarithm, slow changes over 12 s taken out.
Beat: the rate from 4 to 25 a minute with the most power against the mean of the same record cut into pieces of 3 s and dealt anew.

A first version added the power at the double of the rate and did not divide (results/check-first.txt: rate 10 to 16 in 17%). On resting sperm whales
with 11 to 16 a minute that version took half the rate in 11 of 31 rests. The rule here took half in 1 of 31. It was chosen on the sperm whales
and then applied to the humpbacks once.
"""
import glob
import re
import sys

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt

HP = butter(4, 1, "high", fs=5, output="sos")
R = np.arange(4, 25.01, .2) / 60
rng = np.random.default_rng(3)


def power(v):
    t = np.arange(len(v)) / 5
    w = (v - v.mean()) * np.hanning(len(v))
    return np.abs(np.exp(-2j * np.pi * np.outer(R, t)) @ w) ** 2 / (w @ w)


def dealt(v):
    c = np.array_split(v, len(v) // 15)
    return np.concatenate([c[k] for k in rng.permutation(len(c))])


res = []
for f in sorted(glob.glob(sys.argv[1] + "/mn*prh.mat")):
    m = loadmat(f)
    a = np.nan_to_num(np.asarray(m.get("Aw", m["A"] if "A" in m else None), float))
    z = np.nan_to_num(m["p"].astype(float).ravel())
    n = min(len(a), len(z)) // 100
    sec = a[:n * 100].reshape(n, 20, 5, 3).mean(2)
    d = z[:n * 100].reshape(n, 100)
    u = np.arange(20) - 9.5
    sec = sec - sec.mean(1, keepdims=True) - u[None, :, None] * ((sec * u[None, :, None]).sum(1, keepdims=True) / (u @ u))
    ok = (np.std(sec, axis=1).max(1) < .02) & (np.ptp(d, axis=1) < 3) & (d.mean(1) > 3)
    i = 0
    while i < n:
        j = i
        while j < n and ok[j]:
            j += 1
        if j - i >= 6:
            x = a[i * 100:j * 100]
            v = np.log(np.linalg.norm(np.diff(sosfiltfilt(HP, x, axis=0), axis=0), axis=1) + 1e-5)
            v = uniform_filter1d(v, 4)
            v = v - uniform_filter1d(v, 60)
            floor = np.mean([power(dealt(v)) for _ in range(100)], 0)
            q = power(v) / floor
            rate, top = 60 * R[q.argmax()], q.max()
            null = [power(dealt(v)) / floor for _ in range(200)]
            null = np.array([(60 * R[u.argmax()], u.max()) for u in null])
            res.append((re.search(r"mn\d\d_\d+[ab]", f)[0], rate, (1 + np.sum(null[:, 1] >= top)) / 201, np.mean((null[:, 0] >= 10) & (null[:, 0] <= 16))))
        i = j + 1
k = np.array([r[0] for r in res])
rate, p, luck = np.array([r[1:] for r in res]).T
inside = (rate >= 10) & (rate <= 16)
names = sorted(set(k))
excess = lambda who: np.mean(np.concatenate([(inside - luck)[k == u] for u in who]))
b = [excess(rng.choice(names, len(names))) for _ in range(4000)]
print(f"{len(res)} still stretches on {len(names)} whales: rate 10 to 16 in {inside.sum()} ({100 * inside.mean():.0f}%), the same records dealt anew {100 * luck.mean():.0f}%, difference {100 * excess(names):.0f} points (95% over whales {100 * np.quantile(b, .025):.0f} to {100 * np.quantile(b, .975):.0f})")
print(f"beat at p < .01 in {np.sum(p < .01)} ({100 * np.mean(p < .01):.0f}%, chance 1%), on {len(set(k[p < .01]))} whales; their rates {', '.join(f'{v:.1f}' for v in np.sort(rate[p < .01]))}")
q = k != "mn10_151a"
print(f"without the whale with most stretches: {inside[q].sum()} of {q.sum()} ({100 * inside[q].mean():.0f}%) against {100 * luck[q].mean():.0f}%, beat in {np.sum(p[q] < .01)}")
