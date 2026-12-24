"""Second program: events instead of moments, no code shared. recount.py S06 clall.txt   needs NumPy, SciPy and pandas

A companion falls silent: 60 s without a click after at least 60 clicks in two minutes. How much nearer does the other whale's course
of the next three minutes come to the course the silent one had in its last minute? Compared with the same pair at the times when the
silences of the same caller are moved by 10 to 40 minutes. Also: how alike the two courses are at all, as a cosine."""
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat

START = {"14_106a": 0, "14_106b": 12898, "14_114a": 0, "14_114b": 4286, "15_100a": 0, "15_100b": 2751}
STOP = {"14_106a": 30625, "14_106b": 32120, "14_114b": 23360, "15_100b": 33920}
FLIP = {"14_106b", "14_114b"}
table = pd.read_csv(sys.argv[2], sep=" ", usecols=["sss", "tag"])
V, E, Z = {}, {}, {}
for t, add in START.items():
    m = loadmat(f"{sys.argv[1]}/sw{t}prh10.mat")
    f, n = float(m["fs"].item()), len(m["p"])
    sec = np.arange(int(min((n - 1) / f, STOP.get(t, 1e9))))
    i = (sec * f).astype(int)
    if t in FLIP:                                                      # east and north by hand, once a second: down from the mirrored accelerometer
        A, M, Aw, Mw = (m[k][i] for k in ("A", "M", "Aw", "Mw"))
        def axes(a, b):
            x = a / np.linalg.norm(a, axis=1)[:, None]
            y = np.cross(x, b); y /= np.linalg.norm(y, axis=1)[:, None]
            return x, y, np.cross(x, y)
        u, w = axes(A, M), axes(Aw, Mw)
        body = lambda q: sum(np.sum(q * a, 1)[:, None] * b for a, b in zip(u, w))
        field, down = body(M * [-1, 1, 1]) * [1, -1, 1], Aw * [1, -1, 1]
        down = down / np.linalg.norm(down, axis=1)[:, None]
        north = field - np.sum(field * down, 1)[:, None] * down
        north /= np.linalg.norm(north, axis=1)[:, None]
        east = np.cross(down, north)                                   # the sense of turning that the sound tags show below
        v = north[:, 0] + 1j * east[:, 0]
        q = np.cos(np.arcsin(np.clip((Aw / np.linalg.norm(Aw, axis=1)[:, None])[:, 0], -1, 1)))
        v = v / np.maximum(abs(v), 1e-9) * q
    else:
        v = (np.cos(m["pitch"].ravel()) * np.exp(1j * m["head"].ravel()))[i]
        A = m["Aw"][i] / np.linalg.norm(m["Aw"][i], axis=1)[:, None]   # the same construction on a sound compass tells the sense of turning
        N = m["Mw"][i] - np.sum(m["Mw"][i] * A, 1)[:, None] * A
        N /= np.linalg.norm(N, axis=1)[:, None]
        w = N[:, 0] + 1j * np.cross(A, N)[:, 0]
        ok = np.isfinite(w) & np.isfinite(v)
        print(f"{t}: north and east by hand against the published heading: same sense {abs(np.nanmean((w / abs(w) * np.conj(v / abs(v)))[ok])):.3f}, mirrored {abs(np.nanmean((np.conj(w) / abs(w) * np.conj(v / abs(v)))[ok])):.3f}")
    V[t], Z[t] = v, m["p"].ravel()[i]
    c = np.sort(table[table.tag == "sw" + t].sss.unique())
    g = np.r_[np.diff(c), 1e9]
    E[t] = np.array([x + 60 for j, (x, d) in enumerate(zip(c, g)) if d >= 60 and j - np.searchsorted(c, x - 120) >= 60])


def nearer(l, c, when):
    out = []
    for s in when:
        a, b = int(s), int(round(s + START[c] - START[l]))
        if a < 60 or a > len(V[c]) or b < 60 or b + 180 > len(V[l]):
            continue
        x, y, k = np.nanmean(V[l][b - 60:b]), np.nanmean(V[l][b:b + 180]), np.nanmean(V[c][a - 60:a])
        g = lambda p: np.degrees(abs(np.angle(p * np.conj(k))))
        out.append(g(x) - g(y))
    return out


rng, pairs = np.random.default_rng(4), [(l, c) for l in START for c in START if l != c and l[:6] == c[:6]]
real = [nearer(l, c, E[c]) for l, c in pairs]
null = np.array([np.mean(sum((nearer(l, c, E[c] + rng.choice([-1, 1]) * rng.uniform(600, 2400)) for l, c in pairs), [])) for _ in range(1999)])
all_ = sum(real, [])
print(f"{len(all_)} silences: {np.mean(all_):+.1f} degrees nearer, moved silences {null.mean():+.1f} (5% below {np.quantile(null, .05):+.1f}), one-sided p for moving away {(1 + (null <= np.mean(all_)).sum()) / 2000:.3f}")
print("by pair (listener, silent one): " + ", ".join(f"{l[3:]} {c[3:]} {np.mean(r):+.0f} ({len(r)})" for (l, c), r in zip(pairs, real) if r))
for a, b in (("14_106a", "14_106b"), ("14_114a", "14_114b"), ("15_100a", "15_100b")):
    o = START[b] - START[a]
    x, y = V[a][o:], V[b]
    n = min(len(x), len(y)) // 60
    x, y, z = (np.nanmean(q[:n * 60].reshape(-1, 60), 1) for q in (x, y, np.minimum(Z[a][o:][:len(V[b])], Z[b][:len(x)])[: n * 60]))
    far = lambda x, y: np.nanmean(np.real(x * np.conj(y)) / (abs(x) * abs(y)))
    d = z > 100
    print(f"{a[3:]}/{b[3:]}: courses alike minute by minute, both below 100 m {far(x[d], y[d]):+.2f} ({d.sum()} min), else {far(x[~d], y[~d]):+.2f}")
