"""Fourth plan: does a whale unwind? Usage: unwind.py S06_DIR S06_NEW_DIR --planted | --real   (NumPy, SciPy)"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(8)
data = s.load()


def alike(sets, lag=1):
    """Share of rolls with the same side as the one `lag` before it in the same dive, less what the share of the tag gives"""
    hit = n = 0
    out = {}
    for t, e in sets.items():
        d, x = e[:, 0], e[:, 1]
        k = d[lag:] == d[:-lag]
        if k.sum():
            out[t] = (x[lag:][k] == x[:-lag][k]).sum(), k.sum()
    return sum(a for a, _ in out.values()) / sum(b for _, b in out.values()), out


def shuffled(sets):
    """Sides dealt anew within each tag: keeps the tag's own share"""
    return {t: np.c_[e[:, 0], rng.permutation(e[:, 1])] for t, e in sets.items()}


def within(sets):
    """Sides dealt anew within each dive: keeps the share of the dive"""
    out = {}
    for t, e in sets.items():
        y = e[:, 1].copy()
        for d in np.unique(e[:, 0]):
            k = np.flatnonzero(e[:, 0] == d)
            y[k] = rng.permutation(y[k])
        out[t] = np.c_[e[:, 0], y]
    return out


def test(sets, null, lag=1, n=2000):
    r = alike(sets, lag)[0]
    z = np.array([alike(null(sets), lag)[0] for _ in range(n)])
    return r, z.mean(), (1 + (np.abs(z - z.mean()) >= abs(r - z.mean())).sum()) / (1 + n)


if "--planted" in sys.argv:
    print(f"rolls {sum(map(len, data.values()))}, pairs in one dive {sum(b for _, b in alike(data)[1].values())}")
    for turn in (0, -.05, -.1, .1):  # so much more or less often the same side as the last
        hit = 0
        for _ in range(100):
            fake = {}
            for t, e in shuffled(data).items():
                y = e[:, 1].copy()
                for i in range(1, len(y)):
                    if e[i, 0] == e[i - 1, 0] and rng.random() < 2 * abs(turn):
                        y[i] = np.sign(turn) * y[i - 1]
                fake[t] = np.c_[e[:, 0], y]
            hit += test(fake, shuffled, 1, 200)[2] < .025
        print(f"same side {100 * turn:+.0f} points: found {hit / 100:.2f}")
if "--real" in sys.argv:
    for word, null in (("sides dealt within the tag, the vote", shuffled), ("sides dealt within the dive", within)):
        r, m, p = test(data, null, 1, 5000)
        print(f"next roll by the same side {100 * r:.1f}%, by chance {100 * m:.1f}%, two-sided p {p:.4f}  ({word})")
    for lag in (2, 3, 5):
        r, m, p = test(data, shuffled, lag)
        print(f"   {lag} rolls on: {100 * r:.1f}%, by chance {100 * m:.1f}%, p {p:.4f}")
    got = alike(data)[1]
    z = {t: [] for t in got}
    for _ in range(300):
        for t, (a, b) in alike(shuffled(data))[1].items():
            z[t].append(a / b)
    x = {}
    for t, (a, b) in got.items():
        x.setdefault(s.WHALE.get(t, t), []).append(a / b - np.mean(z[t]))
    v, p = s.crowd({k: np.mean(y) for k, y in x.items()})
    print(f"   by whale: {100 * v:+.1f} points, above chance in {sum(np.mean(y) > 0 for y in x.values())} of {len(x)}, p {p:.4f}")
