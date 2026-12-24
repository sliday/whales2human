#!/usr/bin/env python3
"""Can the reader see a caller sink? Calls with a made-up depth line are planted in real sea noise.

    python3 planted.py CALLS_PER_CELL RECORDING.flac [RECORDING.flac ...]
"""
import sys, warnings
from multiprocessing import Pool
import numpy as np, soundfile as sf
import scan as m

QUIET = []                                                   # stretches of 150 s without loud clicks


def pulse():
    """A click: three pulses 3.4 ms apart, each a short burst at 3 kHz."""
    t = np.arange(-20, 21) / m.FS; b = np.sin(2 * np.pi * 3000 * t) * np.exp(-(t / 4e-4) ** 2); p = np.zeros(160)
    for k, a in enumerate((1, .45, .2)): p[20 + 34 * k - 20:20 + 34 * k + 21] += a * b
    return p


def plant(G, x, T, delay, v, level, echo_db):
    P = pulse(); y = x.copy(); tc = T[:7].mean()
    for u in T:
        for lag, a in ((0., level), ((delay + v * (u - tc)) / 1e3, -level * 10 ** (-echo_db / 20))):
            q = P * a * 10 ** (G.normal(0, 2) / 20)
            if lag: q = np.convolve(q, np.exp(-np.arange(30) / 8.) * G.normal(size=30) * .5 + (np.arange(30) == 0))    # a rough surface
            i = int(round((u + lag) * m.FS)); y[i:i + len(q)] += q[:max(0, len(y) - i)]
    return y


def cell(job):
    gap, v, n, seed = job; G = np.random.default_rng([20261224, seed]); got = []; warnings.simplefilter("ignore")
    for _ in range(n):
        x = QUIET[G.integers(len(QUIET))].astype("f8"); sd = np.std(m.sosfilt(m.BAND, x)); T = 75 + np.arange(7) * gap
        later = [T]; u = T[-1] + G.uniform(4, 8)              # more calls, then ordinary clicking
        while u < 134:
            c = u + np.arange(G.integers(5, 9)) * gap if u < 100 else u + np.arange(6) * .8
            later.append(c); u = c[-1] + G.uniform(2, 7)
        y = m.sosfilt(m.BAND, plant(G, x, np.concatenate(later), G.uniform(130, 400), v, sd * 14, G.uniform(6, 14))).astype("f4"); t, s = m.clicks(y)
        C = [q for q in m.codas(t, s) if abs(q[0][0] - 75) < .1]
        if not C: continue
        near = np.array([s[i] >= 14 and s[i] >= s[(t > t[i] - .03) & (t < t[i] + .03)].max() for i in range(len(t))])
        r = m.line(m.levels(y), t, s, t[near], s[near], t[near], C[0][0], C[0][1], C[0][0].mean(), 1).get("after", {})
        if r.get("z", 0) >= 6: got.append(r["v"])
    return np.array(got)


if __name__ == "__main__":
    m.warm(); n = int(sys.argv[1])
    for f in sys.argv[2:]:
        x, fs = sf.read(f, dtype="float32")
        for a in range(0, len(x) - 150 * fs, 300 * fs):
            z = x[a:a + 150 * fs]; t, s = m.clicks(m.sosfilt(m.BAND, z).astype("f4"))
            if (s > 14).sum() < 15: QUIET.append(z)
    print(len(QUIET), "quiet stretches")
    J = [(gap, v, n, 7 * i + j) for i, gap in enumerate((.08, .22)) for j, v in enumerate((-1.5, -1., -.5, 0., .5, 1., 1.5))]
    with Pool() as p:
        for (gap, v, _, _), got in zip(J, p.imap(cell, J)):
            print(f"{'fast' if gap < .1 else 'slower':6s} planted {v:+.1f} ms/s: read {len(got)} of {n}, within 0.2 of the truth {int((np.abs(got - v) <= .21).sum())}, called sinking {int((got >= .3).sum())}", flush=True)
