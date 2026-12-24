"""After review: what the two chance levels do with gusty noise that has no beat, and the excess tag by tag. Usage: gusts.py DIR"""
import itertools
import pathlib
import sys

import numpy as np

here = pathlib.Path(__file__)
g = {"__file__": __file__, "__name__": "attack"}
exec(here.with_name("attack.py").read_text().split("sets = {")[0], g)  # only its functions
s, D, rng = g["s"], g["D"], np.random.default_rng(17)
curve = lambda h, fs: g["curve"](g["envelope"](h, fs)).max()


def heights(h, fs, n):
    c = curve(h, fs)
    out = []
    for how in (lambda: s.copy(h), lambda: g["shuffled"](h, fs, 1, 2)):
        z = np.array([curve(how(), fs) for _ in range(n)])
        out += [(c - z.mean()) / z.std(), (1 + (z >= c).sum()) / (n + 1)]
    return out


print("noise without a beat, 45 s, gusts of random length: mean height over chance in spreads, share with p < .05")
for slow in (1, 2, 4, 8):
    r = []
    for _ in range(120):
        fs, n = 50., 2250
        w = s.band(1, 5, fs, rng.standard_normal((n, 3)))
        k = np.exp(s.sg.sosfiltfilt(s.sg.butter(2, 1 / slow, fs=fs, output="sos"), rng.standard_normal(n + 1000))[500:-500])
        k = np.exp(.6 * (np.log(k) - np.log(k).mean()) / np.log(k).std())
        r.append(heights(w * k[:, None], fs, 60))
    r = np.array(r)
    print(f"   gusts slower than {slow} s: random phases {r[:, 0].mean():+.2f}, {100 * np.mean(r[:, 1] < .05):.0f}%; pieces dealt anew {r[:, 2].mean():+.2f}, {100 * np.mean(r[:, 3] < .05):.0f}%", flush=True)
z = {t: [heights(w[4], w[5], 200)[2] for w in s.windows(D / f"oo{t}.npz") if not w[3]] for t in s.HELD}
x = np.concatenate(list(z.values()))
m = np.array([np.mean(v) for v in z.values()])
f = np.array(list(itertools.product((1, -1), repeat=len(m)))) @ m
print(f"pieces of 1 to 2 s dealt anew, {len(x)} stretches: mean {x.mean():+.2f}, scatter {x.std(ddof=1):.2f}, error {x.std(ddof=1) / len(x) ** .5:.2f}, median {np.median(x):+.2f}")
print(f"by tag, {len(m)}: mean {m.mean():+.2f}, error {m.std(ddof=1) / len(m) ** .5:.2f}, exact one-sided p {np.mean(f >= m.sum() - 1e-9):.2f}; " + ", ".join(f"{t} {v:+.2f}" for t, v in zip(z, m)))
