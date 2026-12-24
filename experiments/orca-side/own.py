"""Named in the plan without a vote: do tags differ more than chance? Usage: own.py DIR

Whole dives are dealt out to the tags anew, since rolls of one dive may go together. Then: does one half of a record foretell
the other, and does a tag keep its side for hours?
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import scipy.signal as sg

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(5)


def rolls(path, high=135):
    """(dive, second, side) of each roll over; a dive ends when the whale comes above 1 m"""
    f, r, q, z = s.read(path)
    c = sg.sosfiltfilt(sg.butter(2, .5, fs=f, output="sos"), np.exp(1j * r).view(float).reshape(-1, 2), axis=0)
    r, q = np.degrees(np.arctan2(c[:, 1], c[:, 0])), np.degrees(q)
    dive = np.cumsum(np.r_[0, np.diff((z > 1).astype(int)) == 1])
    out, state, side = [], None, 0
    for i, (a, b, d) in enumerate(zip(r, q, z)):
        if d < s.DEEP or abs(b) > 60:
            state = None
        elif abs(a) < 45:
            state, side = "up", 0
        elif state == "up" and abs(a) <= high:
            side = np.sign(a)
        elif state == "up":
            if side and np.sign(a) == side:
                out.append((dive[i], i / f, side))
            state = "over"
    return np.array(out).reshape(-1, 3)


def spread(sets):
    m, n = np.array([e[:, 2].mean() for e in sets]), np.array([len(e) for e in sets])
    return np.average((m - np.concatenate([e[:, 2] for e in sets]).mean()) ** 2, weights=n)


for high in (135, 90):
    data = {re.match(r"oo(\d\d_\d+[a-z])", f.name)[1]: rolls(f, high) for f in sorted(pathlib.Path(sys.argv[1]).glob("oo*.npz"))}
    data = {t: e for t, e in data.items() if len(e) >= 5}
    sets = list(data.values())
    dives = [[e[e[:, 0] == d] for d in np.unique(e[:, 0])] for e in sets]
    flat, size = [d for x in dives for d in x], [len(x) for x in dives]
    real, null = spread(sets), []
    for _ in range(4000):
        o = [flat[i] for i in rng.permutation(len(flat))]
        null.append(spread([np.concatenate(o[a:b]) for a, b in zip(np.r_[0, np.cumsum(size)[:-1]], np.cumsum(size))]))
    null = np.array(null)
    print(f"beyond {high} degrees: {len(sets)} tags, {sum(map(len, sets))} rolls in {len(flat)} dives; spread of the tags {50 * np.sqrt(real):.1f} points, dives dealt at random {50 * np.sqrt(null.mean()):.1f}, p {(1 + (null >= real).sum()) / 4001:.4f}")
    h = [(np.concatenate(x[::2]), np.concatenate(x[1::2])) for x in dives if len(x) >= 2]
    h = np.array([[a[:, 2].mean(), b[:, 2].mean(), min(len(a), len(b))] for a, b in h if min(len(a), len(b)) >= 3])
    r = np.corrcoef(h[:, 0], h[:, 1])[0, 1]
    z = np.array([np.corrcoef(h[:, 0], rng.permutation(h[:, 1]))[0, 1] for _ in range(5000)])
    print(f"   every other dive against the rest, {len(h)} tags: r {r:+.2f}, one-sided p {np.mean(z >= r):.4f}")
    e = [(x[x[:, 1] < np.median(x[:, 1]), 2].mean(), x[x[:, 1] >= np.median(x[:, 1]), 2].mean()) for x in sets if len(x) >= 8]
    e = np.array(e)
    r = np.corrcoef(e.T)[0, 1]
    z = np.array([np.corrcoef(e[:, 0], rng.permutation(e[:, 1]))[0, 1] for _ in range(5000)])
    print(f"   first half of the rolls against the second, {len(e)} tags: r {r:+.2f}, one-sided p {np.mean(z >= r):.4f}")
