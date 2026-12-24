"""After review: does the side of a roll hang on the way the whale is heading, as it would with a shore or a current on one hand?

Usage: shore.py DIR   Rolls beyond 90 degrees. Heading (magnetic, from the raw axes) is the mean over 20 s before the roll begins.
"""
import contextlib
import importlib.util
import io
import pathlib

import numpy as np

here = pathlib.Path(__file__)
spec = importlib.util.spec_from_file_location("own", here.with_name("own.py"))
own = importlib.util.module_from_spec(spec)
import sys
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(own)
rng = np.random.default_rng(13)
D = {}
for f in sorted(pathlib.Path(sys.argv[1]).glob("oo*.npz")):
    t, m, e = f.name[2:9], np.load(f), own.rolls(f, 90)
    if len(e) < 5:
        continue
    a, b, fs = m["Aw"].astype(float), m["Mw"].astype(float), float(m["fs"])
    u = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    n = b - (b * u).sum(1, keepdims=True) * u
    h = np.exp(1j * np.arctan2(n[:, 2] * u[:, 1] - n[:, 1] * u[:, 2], n[:, 0]))
    ok = (np.abs(m["roll"]) < .8) & (np.abs(m["pitch"]) < .8)
    v = []
    for d, s, side in e:
        i = slice(max(0, int((s - 25) * fs)), int((s - 5) * fs))
        k = ok[i]
        v.append(h[i][k].mean() if k.sum() > 20 else np.nan)
    v = np.array(v)
    k = np.isfinite(v)
    D[t] = e[k, 0], e[k, 2], np.angle(v[k])


def pull(data):
    """length of the mean of side times direction, side less its mean: long if one side goes with one heading"""
    return np.sum([len(s) * abs(np.mean((s - s.mean()) * np.exp(1j * h))) ** 2 for _, s, h in data])


def deal(s, dive):
    """whole dives change their sides among each other"""
    v = [s[dive == d] for d in np.unique(dive)]
    return np.concatenate([v[i] for i in rng.permutation(len(v))])


for word, pick in (("all", lambda t: True), ("southern", lambda t: t.endswith("m")), ("northern", lambda t: not t.endswith("m"))):
    d = [v for t, v in D.items() if pick(t)]
    x = pull(d)
    z = np.array([pull([(c, deal(s, c), h) for c, s, h in d]) for _ in range(4000)])
    print(f"{word}: {len(d)} tags, {sum(len(s) for _, s, _ in d)} rolls; side with heading {x:.1f}, whole dives dealt anew {z.mean():.1f}, p {(1 + (z >= x).sum()) / 4001:.3f}")
print("by heading, share by the left side (rolls):")
for t, (c, s, h) in D.items():
    q = ((np.degrees(h) + 45) % 360 // 90).astype(int)
    print(f"   {t} {'southern' if t.endswith('m') else 'northern'}: " + ", ".join(f"{'NESW'[j]} {50 + 50 * s[q == j].mean():.0f} ({(q == j).sum()})" for j in range(4) if (q == j).any()))
# the second program's shares by population
own2 = dict(x.split() for x in "09_234a 56,09_235a 44,09_237d 12,09_239a 25,09_240a 25,09_244a 53,09_245b 67,10_256a 41,10_264m 90,10_265a 24,10_265m 45,11_224a 71,11_246a 32,14_263m 76,14_264m 71".split(","))
import itertools
x = np.array([float(v) for v in own2.values()]); s = np.array([t.endswith("m") for t in own2])
diff = x[s].mean() - x[~s].mean()
z = [x[list(c)].mean() - np.delete(x, c).mean() for c in itertools.combinations(range(len(x)), int(s.sum()))]
print(f"second program (own_check.py): southern {x[s].mean():.0f}%, northern {x[~s].mean():.0f}%, exact p {np.mean(np.abs(z) >= abs(diff) - 1e-9):.4f}")
