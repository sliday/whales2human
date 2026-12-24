"""After review: the tilt of the nose in separate steps in place of a curve, and where such a fit and the matching part. Usage: flex.py clall.txt S06_DIR S06_NEW_DIR"""
import importlib.util
import pathlib

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(3)
D = s.load()
day = {}
for i, t in enumerate(D):
    day.setdefault(t[:-1], []).append(t)


def free(*keys):
    """one column for each group of windows"""
    _, g = np.unique(np.column_stack(keys), axis=0, return_inverse=True)
    return np.eye(g.max() + 1)[g.ravel()]


def fit(w, x, *cols):
    X = np.column_stack([x, *cols])
    return np.linalg.lstsq(X, w[:, 6], rcond=None)[0][0]


def say(word, b, f):
    t = list(b)
    g = [[b[k] for k in v if k in b] for v in day.values()]
    g = [k for k in g if k]
    v = np.array(list(b.values()))
    boot = [np.mean(np.concatenate([g[i] for i in rng.integers(len(g), size=len(g))])) for _ in range(4000)]
    z = (rng.choice([-1, 1], (20000, len(v))) * v).mean(1)
    print(f"{word}: {f * v.mean():+.1f}% (95% by date {f * np.quantile(boot, .025):+.1f} to {f * np.quantile(boot, .975):+.1f}), plus on {(v > 0).sum()} of {len(t)}, two-sided p {np.mean(np.abs(z) >= abs(v.mean())):.4f}", flush=True)


q = lambda w: np.degrees(np.arcsin(np.clip(w[:, 3], -1, 1)))
roll = lambda w: w[:, 4] / np.maximum(np.hypot(w[:, 4], w[:, 5]), .1)
print("minus: the gap is longer with the belly up; plus: longer with the back up")
say("back up, tilt in steps of 5 degrees, the rest as planned", {t: fit(w, w[:, 4], w[:, 5], free(w[:, 0]), w[:, 1], w[:, 1] ** 2, w[:, 2] / 1000, free(q(w) // 5)) for t, w in D.items()}, 200)
say("back up, tilt in steps of 10 degrees and depth of 50 m", {t: fit(w, w[:, 4], w[:, 5], free(w[:, 0]), w[:, 1], w[:, 1] ** 2, free(w[:, 2] // 50), free(q(w) // 10)) for t, w in D.items()}, 200)
for word, keep in (("all windows but those on a side", lambda r: np.abs(r) > .5), ("nose within 20 degrees of level, without those on a side", None)):
    b = {}
    for t, w in D.items():
        r = roll(w)
        k = np.abs(r) > .5 if keep else (np.abs(r) > .5) & (np.abs(q(w)) < 20)
        w, r = w[k], r[k]
        if (r < 0).sum() >= 10 and (r > 0).sum() >= 10:
            b[t] = fit(w, (r > 0).astype(float), free(w[:, 0]), w[:, 1], w[:, 1] ** 2, w[:, 2] / 1000, free(q(w) // 5))
    say(f"clear back up against clear belly up, tilt in steps of 5 degrees, {word}", b, 100)
for word, step in (("each dive with its own steps of 10 degrees", 10), ("each dive with its own steps of 5 degrees", 5)):
    b, n = {}, 0
    for t, w in D.items():
        r = roll(w)
        w, r = w[np.abs(r) > .5], r[np.abs(r) > .5]
        g = free(w[:, 0], q(w) // step)
        up, down = g[r > 0].sum(0), g[r < 0].sum(0)
        both = g[:, (up > 0) & (down > 0)].sum(1) > 0
        w, r = w[both], r[both]
        if (r < 0).sum() >= 10 and (r > 0).sum() >= 10:
            b[t] = fit(w, (r > 0).astype(float), free(w[:, 0], q(w) // step), w[:, 1], w[:, 1] ** 2, w[:, 2] / 1000)
            n += (r < 0).sum()
    say(f"clear back up against clear belly up, {word} ({n} windows belly up)", b, 100)
