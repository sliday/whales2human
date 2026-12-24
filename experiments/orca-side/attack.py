"""After the score: is a side of its own made by a crooked zero of the roll? Usage: attack.py DIR

The zero moved by hand, the zero set by the surface, and full turns of 300 degrees one way, which need no zero.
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
rng = np.random.default_rng(6)
T = {}
for f in sorted(pathlib.Path(sys.argv[1]).glob("oo*.npz")):
    h, r, q, z = s.read(f)
    c = sg.sosfiltfilt(sg.butter(2, .5, fs=h, output="sos"), np.exp(1j * r).view(float).reshape(-1, 2), axis=0)
    T[re.match(r"oo(\d\d_\d+[a-z])", f.name)[1]] = np.degrees(np.arctan2(c[:, 1], c[:, 0])), np.degrees(q), z


def sides(t, shift=0., high=135, full=False):
    r, q, z = T[t]
    r = (r + shift + 180) % 360 - 180
    ok = (z >= s.DEEP) & (np.abs(q) < 60)
    dive = np.cumsum(np.r_[0, np.diff((z > 1).astype(int)) == 1])
    e = []
    if full:
        d = (np.diff(r) + 180) % 360 - 180
        total = back = 0.
        for i in range(len(d)):
            if not ok[i]:
                total = back = 0.
                continue
            total += d[i]
            if np.sign(d[i]) != np.sign(total):
                back += abs(d[i])
                if back > 40:
                    total = back = 0.
            else:
                back = max(0., back - abs(d[i]))
            if abs(total) > 300:
                e.append((dive[i], np.sign(total)))
                total = back = 0.
        return np.array(e).reshape(-1, 2)
    state, side = None, 0
    for i in range(len(r)):
        a = abs(r[i])
        if not ok[i]:
            state = None
        elif a < 45:
            state, side = "up", 0
        elif state == "up" and a <= high:
            side = np.sign(r[i])
        elif state == "up":
            if side and np.sign(r[i]) == side:
                e.append((dive[i], side))
            state = "over"
    return np.array(e).reshape(-1, 2)


def own(data, least=5):
    data = [e for e in data.values() if len(e) >= least]
    dives = [[e[e[:, 0] == d, 1] for d in np.unique(e[:, 0])] for e in data]
    flat, size = [d for x in dives for d in x], [len(x) for x in dives]
    cut = np.r_[0, np.cumsum(size)]
    f = lambda o: np.average([(np.concatenate(o[a:b]).mean() - np.concatenate(o).mean()) ** 2 for a, b in zip(cut, cut[1:])], weights=[sum(map(len, o[a:b])) for a, b in zip(cut, cut[1:])])
    v = f(flat)
    z = np.array([f([flat[i] for i in rng.permutation(len(flat))]) for _ in range(1500)])
    return len(data), sum(map(len, data)), 50 * np.sqrt(v), 50 * np.sqrt(z.mean()), (1 + (z >= v).sum()) / 1501


zero = {}
for t, (r, q, z) in T.items():
    k = (z < .5) & (np.abs(q) < 30)
    zero[t] = np.degrees(np.angle(np.exp(1j * np.radians(r[k])).mean())) if k.sum() > 50 else 0.
print("zero of the roll at the surface: " + ", ".join(f"{t} {x:+.0f}" for t, x in zero.items()))
for word, data in [("as scored", {t: sides(t) for t in T}), ("zero set by the surface", {t: sides(t, -zero[t]) for t in T})] + [(f"zero moved by {x:+d}", {t: sides(t, x) for t in T}) for x in (-20, 20)] + [("full turns of 300 degrees", {t: sides(t, full=True) for t in T})]:
    n, k, a, b, p = own(data, 3 if "full" in word else 5)
    print(f"{word}: {n} tags, {k} rolls, spread {a:.1f} points, chance {b:.1f}, p {p:.4f}; by tag " + ", ".join(f"{t} {50 + 50 * e[:, 1].mean():.0f} ({len(e)})" for t, e in data.items() if len(e) >= (3 if "full" in word else 5)))
