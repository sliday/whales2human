"""After the score: does the answer hang on how the tilt of the nose is taken out? Usage: tilt.py clall.txt S06_DIR S06_NEW_DIR"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng = np.random.default_rng(3)
D = s.load()


def fit(w, cols, y=None):
    n = w[:, 0].astype(int)
    c = lambda v: v - np.bincount(n, v)[n] / np.bincount(n)[n]
    return np.linalg.lstsq(np.column_stack([c(v) for v in cols]), c(w[:, 6]), rcond=None)[0]


def say(word, b, f=200):
    b = np.array(b)
    z = (rng.choice([-1, 1], (40000, len(b))) * b).mean(1)
    k = b[rng.integers(len(b), size=(4000, len(b)))].mean(1)
    print(f"{word}: {f * b.mean():+.1f}% ({f * np.quantile(k, .025):+.1f} to {f * np.quantile(k, .975):+.1f}), plus on {(b > 0).sum()} of {len(b)}, two-sided p {np.mean(np.abs(z) >= abs(b.mean())):.4f}", flush=True)


base = lambda w: [w[:, 2], w[:, 1], w[:, 1] ** 2]
say("back up, only the mean of the dive taken out", [fit(w, [w[:, 4]])[0] for w in D.values()])
say("back up, depth and place too", [fit(w, [w[:, 4], *base(w)])[0] for w in D.values()])
say("back up, depth, place and tilt", [fit(w, [w[:, 4], *base(w), w[:, 3]])[0] for w in D.values()])
say("back up, depth, place, tilt and its square (as planned)", [fit(w, [w[:, 4], *base(w), w[:, 3], w[:, 3] ** 2])[0] for w in D.values()])
roll = lambda w: w[:, 4] / np.maximum(np.hypot(w[:, 4], w[:, 5]), .1)
say("cosine of the roll in place of back up, as planned otherwise", [fit(w, [roll(w), *base(w), w[:, 3], w[:, 3] ** 2])[0] for w in D.values()])
for a in (20, 30, 45):
    say(f"nose within {a} degrees of level, depth, place and tilt", [fit(w[k], [roll(w[k]), *base(w[k]), w[k, 3]])[0] for w in D.values() if (k := np.abs(w[:, 3]) < np.sin(np.radians(a))).sum() >= 50])
say("nose up against level, depth, place and roll taken out", [fit(w, [w[:, 3], *base(w), roll(w)])[0] for w in D.values()], 100)
print("correlation of back up with tilt %+.2f, with its square %+.2f" % tuple(np.mean([[np.corrcoef(w[:, 4], w[:, 3])[0, 1], np.corrcoef(w[:, 4], w[:, 3] ** 2)[0, 1]] for w in D.values()], 0)))
print("gap against the mean of the dive, by tilt of the nose and posture (windows):")
g = np.concatenate([w[:, 6] - np.bincount(w[:, 0].astype(int), w[:, 6])[w[:, 0].astype(int)] / np.bincount(w[:, 0].astype(int))[w[:, 0].astype(int)] for w in D.values()])
W = np.concatenate(list(D.values()))
for a, b in ((-60, -30), (-30, -10), (-10, 10), (10, 30), (30, 60)):
    k = (W[:, 3] > np.sin(np.radians(a))) & (W[:, 3] <= np.sin(np.radians(b)))
    r = roll(W)
    print(f"   nose {a:+d} to {b:+d} degrees: " + ", ".join(f"{n} {100 * g[k & j].mean():+.1f}% ({(k & j).sum()})" for n, j in (("back up", r > .5), ("on a side", np.abs(r) <= .5), ("belly up", r < -.5))))
