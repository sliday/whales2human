"""After the second review: the clicks of the right tag, and rolled against upright. Usage: rolled.py clall.txt S06_DIR S06_NEW_DIR

In clall.txt the name sw16_134a stands for a male off Norway. The whale of Dominica with that name is sw16_134ad there.
A. Both votes with that list. B. Clear postures as groups (roll 0 to 60 degrees, 60 to 120, 120 to 180), the covariates as planned.
"""
import itertools
import pathlib
import sys

import numpy as np

src = pathlib.Path(__file__).with_name("score.py").read_text()
old = 'clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}'
assert old in src
g = {"__name__": "score"}
exec(compile(src.replace(old, old + '\n    clicks["sw16_134a"] = clicks.pop("sw16_134ad")'), "score.py", "exec"), g)
D, fit, moved = g["load"](), g["fit"], g["moved"]
rng = np.random.default_rng(3)
day = {}
for i, t in enumerate(D):
    day.setdefault(t[:-1], []).append(i)
day = list(day.values())


def band(b, f):
    k = [np.mean(b[np.concatenate([day[i] for i in rng.integers(len(day), size=len(day))])]) for _ in range(4000)]
    return f"{f * b.mean():+.2f}% (95% by date {f * np.quantile(k, .025):+.1f} to {f * np.quantile(k, .975):+.1f}), above zero on {(b > 0).sum()} of {len(b)}"


b = np.array([fit(w) for w in D.values()])
null = np.array([np.mean([fit(w, moved(w)) for w in D.values()], 0) for _ in range(500)])
for j, word in enumerate(("vote 1, back up against belly up", "vote 2, right side up against left side up")):
    c = null[:, j] - null[:, j].mean()
    print(f"{word}, clicks of sw16_134ad: {band(b[:, j], 200)}, two-sided p {(1 + (np.abs(c) >= abs(b[:, j].mean() - null[:, j].mean())).sum()) / 501:.3f}")


def groups(w):
    r = np.degrees(np.arccos(np.clip(w[:, 4] / np.maximum(np.hypot(w[:, 4], w[:, 5]), .1), -1, 1)))
    n = w[:, 0].astype(int)
    c = lambda v: v - np.bincount(n, v)[n] / np.bincount(n)[n]
    side, belly = ((r > 60) & (r < 120)).astype(float), (r >= 120).astype(float)
    if min(side.sum(), belly.sum(), (r <= 60).sum()) < 10:
        return None
    X = np.column_stack([c(v) for v in (side, belly, w[:, 2], w[:, 1], w[:, 1] ** 2, w[:, 3], w[:, 3] ** 2)])
    return np.linalg.lstsq(X, c(w[:, 6]), rcond=None)[0][:2]


v = {i: x for i, w in enumerate(D.values()) if (x := groups(w)) is not None}
keep = {k: n for n, k in enumerate(v)}
day = [[keep[i] for i in d if i in keep] for d in day]
day = [d for d in day if d]
x = np.array(list(v.values()))
for word, y in (("on a side against back up", x[:, 0]), ("belly up against back up", x[:, 1]), ("belly up against on a side", x[:, 1] - x[:, 0]), ("rolled, side or belly, against back up", x.mean(1))):
    e = np.array([y[d].mean() for d in day])  # tags of one date are flipped together
    z = (np.array(list(itertools.product((-1, 1), repeat=len(e)))) * e).mean(1)
    print(f"{word}: gap {band(y, 100)}, mean of dates {100 * e.mean():+.2f}%, below zero on {(e < 0).sum()} of {len(e)}, exact sign flips over dates two-sided p {np.mean(np.abs(z) >= abs(e.mean()) - 1e-12):.4f}")
