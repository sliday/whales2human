"""After the score: tags whose roll at the surface is far from zero left out, each tag left out in turn, and full turns. Usage: drop.py DIR"""
import contextlib
import importlib.util
import io
import pathlib

import numpy as np

spec = importlib.util.spec_from_file_location("attack", pathlib.Path(__file__).with_name("attack.py"))
a = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(a)
odd = [t for t, z in a.zero.items() if abs(z) > 30]
print("roll at the surface beyond 30 degrees:", ", ".join(odd))
for high in (135, 90):
    d = {t: a.sides(t, high=high) for t in a.T}
    k = {t: e for t, e in d.items() if len(e) >= 5}
    n, m, v, c, p = a.own({t: e for t, e in k.items() if t not in odd})
    x = [50 + 50 * e[:, 1].mean() for t, e in k.items() if t not in odd]
    print(f"beyond {high} degrees without them: {n} tags, {m} rolls, by the left side {np.mean(x):.0f}%, spread {v:.1f} points, chance {c:.1f}, p {p:.4f}")
    one = {t: a.own({u: e for u, e in k.items() if u != t}) for t in k}
    w = max(one, key=lambda t: one[t][4])
    print(f"   one tag left out in turn: the largest p is {one[w][4]:.4f}, without {w}")
    f = {t: a.sides(t, full=True) for t in k}
    s = np.array([(k[t][:, 1].mean(), f[t][:, 1].mean()) for t in k if len(f[t]) >= 3])
    r = np.corrcoef(s.T)[0, 1]
    z = np.array([np.corrcoef(s[:, 0], a.rng.permutation(s[:, 1]))[0, 1] for _ in range(5000)])
    print(f"   rolls against full turns of the same tag, {len(s)} tags: r {r:+.2f}, one-sided p {np.mean(z >= r):.3f}")
