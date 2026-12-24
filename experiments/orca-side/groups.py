"""After review: files whose names end in m lean left. Does the difference between tags hold without them? Usage: groups.py DIR"""
import contextlib
import importlib.util
import io
import pathlib

import numpy as np

spec = importlib.util.spec_from_file_location("attack", pathlib.Path(__file__).with_name("attack.py"))
a = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(a)
rng = np.random.default_rng(11)


def halves(d):
    """every other dive against the rest, as in own.py"""
    h = []
    for e in d.values():
        v = [e[e[:, 0] == k, 1] for k in np.unique(e[:, 0])]
        if len(v) > 1:
            x, y = np.concatenate(v[::2]), np.concatenate(v[1::2])
            if min(len(x), len(y)) >= 3:
                h.append((x.mean(), y.mean()))
    h = np.array(h)
    r = np.corrcoef(h.T)[0, 1]
    return len(h), r, np.mean([np.corrcoef(h[:, 0], rng.permutation(h[:, 1]))[0, 1] >= r for _ in range(5000)])


for high in (135, 90):
    d = {t: a.sides(t, high=high) for t in a.T}
    d = {t: e for t, e in d.items() if len(e) >= 5}
    for word, pick in (("all", lambda t: True), ("names in m", lambda t: t.endswith("m")), ("the others", lambda t: not t.endswith("m"))):
        k = {t: e for t, e in d.items() if pick(t)}
        n, m, v, c, p = a.own(k)
        x = np.array([e[:, 1].mean() for e in k.values()])
        flips = np.array(np.meshgrid(*[[1, -1]] * len(x))).reshape(len(x), -1).T @ x if len(x) < 20 else None
        q, r, u = halves(k) if n > 5 else (0, np.nan, np.nan)
        print(f"beyond {high}, {word}: {n} tags, {m} rolls, by the left {50 + 50 * x.mean():.0f}% (exact p {np.mean(np.abs(flips) >= abs(x.sum()) - 1e-9):.3f}), spread {v:.1f} points, chance {c:.1f}, p {p:.4f}; every other dive against the rest r {r:+.2f} ({q} tags, p {u:.4f})")
