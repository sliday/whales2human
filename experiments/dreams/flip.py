"""After the score: is it time asleep, or hanging head down? Usage: flip.py S06_DIR"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(9)
rows, pit = [], {}
for tag in s.RESTS:
    m = scipy.io.loadmat(next(pathlib.Path(sys.argv[1]).glob(f"{tag}prh*.mat")), variable_names=["pitch", "fs"])
    fs = float(m["fs"].squeeze())
    x = np.degrees(np.nan_to_num(m["pitch"].ravel()))
    pit[tag] = np.array([np.median(x[int(i * fs):int((i + 1) * fs)]) for i in range(int(len(x) / fs))])
for t, a, n, j in s.rests(sys.argv[1]):
    p = pit[t][a + 60:a + 60 + n]
    up = np.convolve(p > 0, np.ones(31) / 31, "same") > .5
    change = np.flatnonzero(np.diff(up.astype(int)))
    rows.append((t, a, n, j.astype(int), up, change))
    print(f"{t} {a}: head down {100 * np.mean(~up):3.0f}%, turns at {[int(c) + 60 for c in change]} s, jolts head down {(~up[j.astype(int)]).sum()}, head up {up[j.astype(int)].sum()}")
near = lambda n, c: np.array([len(c) > 0 and abs(c - i).min() < 60 for i in range(n)])


def table(pick):
    out = []
    for q in pick:
        k = h = 0
        for t, a, n, j, up, c in rows:
            m = q(t, n, up, near(n, c))
            k, h = k + m[j].sum(), h + m.sum()
        out.append(f"{k:.0f} jolts, {3600 * k / max(h, 1):.0f} an hour")
    return out


first = lambda n: np.arange(n) < n / 2
print("within a minute of a turn: " + table([lambda t, n, up, z: z])[0])
for w, f in (("head down", lambda up: ~up), ("head up", lambda up: up)):
    a, b = table([lambda t, n, up, z: f(up) & ~z & first(n), lambda t, n, up, z: f(up) & ~z & ~first(n)])
    print(f"{w}, away from a turn: first half {a}; second half {b}")
still = [r for r in rows if not len(r[5])]
place = lambda rs: np.concatenate([(j + .5) / n for _, _, n, j, _, _ in rs]).mean()
turned = lambda rs: [(t, a, n, (j + rng.integers(n)) % n, u, c) for t, a, n, j, u, c in rs]
z = np.array([place(turned(still)) for _ in range(4000)])
v = place(still)
print(f"rests without a turn: {len(still)}, jolts {sum(len(r[3]) for r in still)}, place {v:.3f}, two-sided p {(1 + (abs(z - .5) >= abs(v - .5)).sum()) / 4001:.3f}")


def pose(rs, by):
    """Mantel-Haenszel ratio of jolts: by='pose' head down to up with the half held, by='half' early to late with the pose held"""
    A = np.zeros((2, 2, 2))
    for t, a, n, j, up, c in rs:
        e, d, h = first(n).astype(int), (~up).astype(int), np.bincount(j, minlength=n)
        x, y = (d, e) if by == "pose" else (e, d)
        for g in (0, 1):
            for w in (0, 1):
                k = (x == g) & (y == w)
                A[w, g] += h[k].sum(), k.sum()
    up_ = sum(A[w, 1, 0] * A[w, 0, 1] / A[w, :, 1].sum() for w in (0, 1))
    dn_ = sum(A[w, 0, 0] * A[w, 1, 1] / A[w, :, 1].sum() for w in (0, 1))
    return up_ / dn_


for by, word in (("pose", "head down to head up, half of the rest held"), ("half", "early to late, pose held")):
    r = pose(rows, by)
    z = np.array([pose(turned(rows), by) for _ in range(1500)])
    print(f"{word}: {r:.2f} times, chance {np.quantile(z, .025):.2f} to {np.quantile(z, .975):.2f}, two-sided p {min(1, 2 * min(np.mean(z >= r), np.mean(z <= r))):.3f}")
