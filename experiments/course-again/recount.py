"""Second program, no code shared: chance from whales of other dates. recount.py S06

Complex numbers in place of vectors, a repair of the two compasses written anew, moments every five minutes from each pair's own start,
weights fitted on the whales of the five old dates only."""
import sys

import numpy as np
from scipy.io import loadmat

ON = {"14_106a": 0, "14_106b": 12898, "14_114a": 0, "14_114b": 4286, "15_100a": 0, "15_100b": 2751,
      "15_061b": 0, "15_061c": 3833.84, "15_078a": 0, "15_078b": 1224.22, "15_078c": 2466.84, "15_090a": 0, "15_090b": 1449.72, "15_091a": 0, "15_091b": 2011.47}
OFF = {"14_106a": 30625, "14_106b": 32120, "14_114b": 23360, "15_100b": 33920, "15_061b": 26800, "15_061c": 21860, "15_078a": 35570, "15_078c": 16346,
       "15_090b": 32480, "15_091a": 31520, "15_091b": 29540}
NEW = [("14_106a", "14_106b"), ("14_114a", "14_114b"), ("15_100a", "15_100b")]


def rows(a):
    return a / np.linalg.norm(a, axis=1)[:, None]


def course(t):
    """body direction along the surface, once a second"""
    m = loadmat(f"{sys.argv[1]}/sw{t}prh10.mat")
    f = float(m["fs"].item())
    i = (np.arange(int(min((len(m["p"]) - 1) / f, OFF.get(t, 1e9)))) * f).astype(int)
    if t in ("14_106b", "14_114b"):
        A, M, Aw, Mw = (m[k][i] for k in ("A", "M", "Aw", "Mw"))
        base = lambda a, b: (x := rows(a), y := rows(np.cross(x, b)), np.cross(x, y))
        field = sum(np.sum(M * [-1, 1, 1] * p, 1)[:, None] * q for p, q in zip(base(A, M), base(Aw, Mw))) * [1, -1, 1]
        down = rows(Aw * [1, -1, 1])
        north = rows(field - np.sum(field * down, 1)[:, None] * down)
        v = north[:, 0] + 1j * np.cross(down, north)[:, 0]             # its length is the cosine of pitch already
    else:
        v = (np.cos(m["pitch"].ravel()) * np.exp(1j * m["head"].ravel()))[i]
    if t == "15_091a":
        v = np.r_[v[:6432], np.zeros(11), v[6432:]]
    return np.nan_to_num(v)


V = {t: course(t) for t in ON}


def mean(t, a, b):
    z = V[t][a:b].sum()
    return z / max(abs(z), 1e-9)


def parts(t, s):
    return mean(t, s, s + 600), mean(t, s - 600, s), mean(t, s - 1800, s)


fit = np.array([parts(t, s) for t in ON if t not in sum(map(list, NEW), []) for s in range(1800, len(V[t]) - 600, 300)])
X = np.r_[fit[:, 1:].real, fit[:, 1:].imag]
w = np.linalg.lstsq(X, np.r_[fit[:, 0].real, fit[:, 0].imag], rcond=None)[0]


def news(t, s):
    y, a, b = parts(t, s)
    return y - w[0] * a - w[1] * b


def pair(a, b, lag):
    """news of a and b at the same second, b running `lag` seconds behind a's clock"""
    s = [s for s in range(1800, len(V[a]) - 600, 300) if 1800 <= s - lag < len(V[b]) - 600]
    return np.array([[news(a, x), news(b, int(round(x - lag)))] for x in s]).reshape(-1, 2)


def agree(P):
    P = np.concatenate(P)
    return np.sum((P[:, 0] * P[:, 1].conj()).real) / np.sqrt((abs(P[:, 0]) ** 2).sum() * (abs(P[:, 1]) ** 2).sum())


rng, real = np.random.default_rng(11), [pair(a, b, ON[b] - ON[a]) for a, b in NEW]
null = []
for _ in range(3000):
    q = []
    for (a, b), r in zip(NEW, real):
        c = rng.choice([t for t in ON if t[:6] != a[:6]])
        x = pair(a, c, (ON[b] - ON[a]) + rng.integers(-6, 7) * 300)
        q.append(x[:len(r)])
    null.append(agree(q))
null = np.array(null)
p = lambda x, n: (1 + (n >= x).sum()) / (len(n) + 1)
print(f"weights from the old whales {w.round(2)}; {sum(map(len, real))} moments")
print(f"agreement {agree(real):+.3f}, whales of other dates in place of the second {null.mean():+.3f} (to {np.quantile(null, .95):+.3f}), p {p(agree(real), null):.4f}")
for k, (a, b) in enumerate(NEW):
    print(f"  without {a[3:6]}: {agree([r for j, r in enumerate(real) if j != k]):+.3f}")
print("taken apart in time, minutes: " + ", ".join(f"{d // 60:+d} {agree([pair(a, b, ON[b] - ON[a] + d) for a, b in NEW]):+.2f}" for d in range(-3600, 3601, 600)))
