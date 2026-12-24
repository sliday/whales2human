"""After review: three tags with an axis of the wrong sign (discoveries/compass-repair.md). Usage: mirrored.py S06_DIR S06_NEW_DIR

In sw14_106b, sw14_114b and sw14_119b either the acceleration or the compass is mirrored. If it is the acceleration, left and
right of the roll change places. So: as filed, with their side turned round, and without them.
"""
import importlib.util
import itertools
import pathlib
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
BAD = ("14_106b", "14_114b", "14_119b")
data = s.load()
ways = {"as filed": data, "side of the three turned round": {t: np.c_[e[:, 0], -e[:, 1]] if t in BAD else e for t, e in data.items()}, "without the three": {t: e for t, e in data.items() if t not in BAD}}


def exact(x):
    x = np.array(list(x.values()))
    z = np.array(list(itertools.product((1, -1), repeat=len(x))), np.int8) @ x
    return np.mean(np.abs(z) >= abs(x.sum()) - 1e-12)


for word, d in ways.items():
    w = s.whales(d)
    a, b, p = s.own(d)
    print(f"{word}: {len(d)} tags, {sum(map(len, d.values()))} rolls, by the left side {50 + 50 * np.mean(list(w.values())):.1f}%, {sum(x > 0 for x in w.values())} of {len(w)} whales, exact p {exact(w):.6f}; test 2, spread {50 * a:.1f} points against {50 * b:.1f}, p {p:.4f}")
    name = [s.WHALE.get(t, t) for t in d]
    x = np.array([e[:, 1].mean() for e in d.values()])
    same = np.array([[i < j and a == b for j, b in enumerate(name)] for i, a in enumerate(name)])
    gap, rng = np.abs(x[:, None] - x[None]), np.random.default_rng(2)
    null = [gap[np.ix_(o, o)][same].mean() for o in (rng.permutation(len(x)) for _ in range(5000))]
    print(f"   two tags of one whale ({same.sum()} pairs) differ by {50 * gap[same].mean():.1f} points, any two by {50 * np.mean(null):.1f}, p {np.mean(np.array(null) <= gap[same].mean()):.2f}")
# the second plan, turning while upright. The repair of discoveries/compass-repair.md: the first axis of the compass is turned in the
# frame of the tag, and carried into the frame of the whale by the rotation that the file used, found anew every five minutes
turn, dips = {}, {}
for t in data:
    f = [p for d in sys.argv[1:3] for p in pathlib.Path(d).glob(f"sw{t}prh*.mat")][0]
    m = scipy.io.loadmat(f, variable_names=["A", "M", "Aw", "Mw", "pitch", "roll", "p", "fs"])
    fs = float(m["fs"].squeeze())
    i = (np.arange(int(len(m["p"]) / fs)) * fs).astype(int)
    q, r, z = (np.nan_to_num(m[k].ravel())[i] for k in ("pitch", "roll", "p"))
    A, M, a, b0 = (np.nan_to_num(m[k])[i] for k in ("A", "M", "Aw", "Mw"))
    for word in ("filed", "repaired") if t in BAD else ("filed",):
        b = b0
        if word == "repaired":
            b = np.zeros_like(b0)
            for k in np.array_split(np.arange(len(i)), max(1, len(i) // 300)):
                u, _, v = np.linalg.svd(A[k].T @ a[k])
                b[k] = M[k] * [-1, 1, 1] @ (u @ v)
        up = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
        north = b - (b * up).sum(1, keepdims=True) * up
        east = np.cross(up, north)
        head = np.arctan2(east[:, 0], north[:, 0])
        dip = np.degrees(np.arcsin(np.clip((b * up).sum(1) / np.maximum(np.linalg.norm(b, axis=1), 1e-9), -1, 1)))
        d = np.degrees(np.angle(np.exp(1j * np.diff(head))))
        ok = (np.abs(r) < np.radians(45)) & (np.abs(q) < np.radians(45)) & (z > 100)
        ok = ok[1:] & ok[:-1] & (np.abs(d) < 45)
        turn[t, word] = 60 * d[ok].mean()
        dips[t, word] = np.median(dip[z > 20]), np.subtract(*np.quantile(dip[z > 20], [.75, .25]))
print("dip of the field and spread of its middle half, degrees: " + "; ".join(f"{t} {w} {a:+.0f}, {b:.0f}" for (t, w), (a, b) in dips.items() if t in BAD))
rng = np.random.default_rng(4)
for word, pick in (("as filed", lambda t: "filed"), ("the three with the compass repaired", lambda t: "repaired" if t in BAD else "filed"), ("the three repaired and mirrored, if the acceleration is at fault", lambda t: "mirror" if t in BAD else "filed"), ("without the three", lambda t: None if t in BAD else "filed")):
    w = {}
    for t in data:
        if pick(t):
            w.setdefault(s.WHALE.get(t, t), []).append(-turn[t, "repaired"] if pick(t) == "mirror" else turn[t, pick(t)])
    x = np.array([np.mean(v) for v in w.values()])
    b = x[rng.integers(len(x), size=(5000, len(x)))].mean(1)
    print(f"turning upright, {word}: {x.mean():+.1f} degrees a minute (95% {np.quantile(b, .025):+.1f} to {np.quantile(b, .975):+.1f}), to the right in {(x > 0).sum()} of {len(x)} whales, exact p {exact(dict(enumerate(x))):.2f}")
