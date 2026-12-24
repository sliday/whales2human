"""One large set of slides for the whole map of T-1667, instead of many small ones. Asked for in review by @DenisSergeevitch.

many.py S06 clall.txt retag.csv [--gap] [SLIDES]        --gap: the version corrected for the gap in sw15_091a (experiments/listener-map/gap.py)

A slide moves the record of each caller by a whole number of seconds, 10 to 40 minutes either way: 3,602 values. The score of a slide needs only sums over
its pairs of whales, so the sums of each pair are stored for all 3,602 values, and a slide then is a look into a table. The first 999 slides
are the published ones and must give the published p. (NumPy, about two minutes)
"""
import sys
from itertools import permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "listener-map"))
import listener_map as m  # noqa: E402

args = [a for a in sys.argv[1:] if a != "--gap"]
if "--gap" in sys.argv:
    import gap  # noqa: E402,F401
COUNT = int(args[3]) if len(args) > 3 else 1_000_000
BY = np.r_[np.arange(-2400, -599), np.arange(600, 2401)]
C, K = 6, 9                                                            # columns: 1 and what the caller does; its cues


def sums(move, x, c, by):
    """What cells() needs of one ordered pair at one shift: N'WN, N'WX, diagonal of X'WX, X'r, N'r"""
    q, W = m.G["L"][move][x], m.G["W"]
    k = q["t"] + W[x].t0 - W[c].t0 + by
    ok = (k >= 330) & (k < len(W[c].z))
    k = np.where(ok, k, 0)
    ok &= FINE[c][k]
    r = q["r"]
    if move == 4:
        zc = W[c].z[k]
        ok &= zc >= 200
        r = r * np.sign(zc - W[x].z[q["t"]])
    M, w, r = BOTH[c][k[ok]], q["w"][ok], r[ok]
    A, b = (M * w[:, None]).T @ M, M.T @ r
    return np.concatenate([A[:C, :C].ravel(), A[:C, C:].ravel(), np.diag(A)[C:], b[C:], b[:C]])


def score(S):
    """U / sqrt(V) of each cue, as in cells() and summary(), for many slides at once"""
    n = len(S)
    H, B, xx, xr, nr = (S[:, a:b] for a, b in ((0, 36), (36, 90), (90, 99), (99, 108), (108, 114)))
    H, B = H.reshape(n, C, C), B.reshape(n, C, K)
    R = np.linalg.solve(H + np.eye(C) * 1e-6, np.concatenate([B, nr[:, :, None]], 2))
    P, a = R[:, :, :K], R[:, :, K]
    HP = H @ P
    U = xr - np.einsum("nck,nc->nk", P, nr) - np.einsum("nck,nc->nk", B - HP, a)
    V = xx - 2 * np.einsum("nck,nck->nk", P, B) + np.einsum("nck,nck->nk", P, HP)
    return U / np.sqrt(V + 1e-9)


m.load(*args[:3])
tags = sorted(m.d.ADD)
FINE = {c: m.G["fine"][c] & ~np.isnan(m.G["W"][c].doing).any(1) for c in m.G["cue"]}
BOTH = {c: np.nan_to_num(np.c_[np.ones(len(FINE[c])), m.G["W"][c].doing, m.G["cue"][c]].astype(float)) for c in m.G["cue"]}
pairs = [(x, c) for x, c in permutations(tags, 2) if x[:8] == c[:8] and c in m.G["cue"]]
order = {c: i for i, c in enumerate(m.d.ADD)}                          # slide() draws in this order
real = np.array([score(sum(sums(q, x, c, 0) for x, c in pairs if x in m.G["L"][q])[None])[0] for q in range(5)])
old = np.array([m.cells(q, None)[:2] for q in range(5)])
print("true timing, largest difference from listener_map.py: %.1e" % np.abs(real - old[:, 0] / np.sqrt(old[:, 1] + 1e-9)).max(), flush=True)
TABLE = {(q, x, c): np.array([sums(q, x, c, int(b)) for b in BY]) for q in range(5) for x, c in pairs if x in m.G["L"][q]}
print("tables ready", flush=True)


def draw(I):
    """I: for each slide and whale, which of the 3,602 values"""
    out = np.empty((len(I), 5, K), np.float32)
    for a in range(0, len(I), 20_000):
        J = I[a:a + 20_000]
        for q in range(5):
            out[a:a + 20_000, q] = score(sum(T[J[:, order[c]]] for (p, x, c), T in TABLE.items() if p == q))
    return out


def verdict(z0, word):
    mean, sd = z0.mean(0, dtype=float), z0.std(0, dtype=float)
    top = np.zeros(len(z0))
    for a in range(0, len(z0), 50_000):
        top[a:a + 50_000] = np.abs((z0[a:a + 50_000] - mean) / sd).reshape(-1, 45).max(1)
    z = np.abs((real - mean) / sd)
    n, k = len(z0), np.unravel_index(z.argmax(), z.shape)
    p = (1 + (top >= z.max()).sum()) / (n + 1)
    print(f"{word}: {m.d.CUES[k[1]]} / {m.MOVES[k[0]]}, |z| {z.max():.4f}, needed {np.quantile(top, .95):.4f}, p of the whole map {p:.5f}, 95% {p - 1.96 * np.sqrt(p * (1 - p) / n):.5f} to {p + 1.96 * np.sqrt(p * (1 - p) / n):.5f}", flush=True)


def as_index(by):
    return by + 2400 if by < 0 else by - 600 + 1801


first = np.array([[as_index(v) for v in m.slide(np.random.default_rng([1, s])).values()] for s in range(999)])
verdict(draw(first), "the published 999 slides")
rng = np.random.default_rng(2702)
z0 = draw(rng.integers(0, len(BY), (COUNT, len(order))))
verdict(z0, f"one set of {COUNT:,} slides")
for i in range(4):
    verdict(z0[i::4], f"   quarter {i + 1} of it")
