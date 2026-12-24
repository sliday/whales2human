"""Does a rolled whale click faster because it turns faster? Usage: through_turning.py clall.txt S06_DIR S06_NEW_DIR

T-1894 says that the gap shortens when the nose turns faster sideways. #1993 says that on a side the nose turns faster sideways. Then the 2.7% of
rolled.py should shrink when the turning is taken out. Exploratory, on the same windows, with the clicks of sw16_134ad for sw16_134a.
"""
import itertools
import pathlib
import sys

import numpy as np
import scipy.signal as sg

src = pathlib.Path(__file__).with_name("score.py").read_text()
a = 'clicks = {k: np.sort(v.sss.values) for k, v in pd.read_csv(sys.argv[1], sep=" ").groupby("tag")}'
b = 'variable_names=["Aw", "p", "fs"]'
c = 'np.log(np.median(np.diff(t[k])))))'
d = '        gap = np.diff(t)\n'
for x in (a, b, c, d):
    assert src.count(x) == 1, x
src = src.replace(a, a + '\n    clicks["sw16_134a"] = clicks.pop("sw16_134ad")').replace(b, 'variable_names=["Aw", "Mw", "p", "fs"]')
src = src.replace(c, 'np.log(np.median(np.diff(t[k]))), np.log(side[s:s + WIN].mean() + .02), np.log(climb[s:s + WIN].mean() + .02)))').replace(d, d + '        side, climb = turning(m, fs, i)\n')


def turning(m, fs, i):
    """turning of the nose sideways and up and down, degrees a second, as in experiments/scan-step"""
    lo = sg.butter(2, .08, fs=fs, output="sos")
    a, b = (sg.sosfiltfilt(lo, np.nan_to_num(m[k].astype(float)), axis=0) for k in ("Aw", "Mw"))
    up = a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    n = b - (b * up).sum(1, keepdims=True) * up
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    f = np.stack([n[:, 0], np.cross(n, up)[:, 0], up[:, 0]], 1)[i]
    tilt = np.arcsin(np.clip(f[:, 2], -1, 1))
    side = np.degrees(np.abs(np.angle(np.exp(1j * np.diff(np.arctan2(f[:, 1], f[:, 0])))))) * np.cos((tilt[1:] + tilt[:-1]) / 2)
    return np.append(side, 0), np.append(np.degrees(np.abs(np.diff(tilt))), 0)


g = {"__name__": "score", "turning": turning}
exec(compile(src, "score.py", "exec"), g)
D = g["load"]()
rng = np.random.default_rng(3)
day = {}
for i, t in enumerate(D):
    day.setdefault(t[:-1], []).append(i)
day = list(day.values())


def rolled(w, extra=()):
    r = np.degrees(np.arccos(np.clip(w[:, 4] / np.maximum(np.hypot(w[:, 4], w[:, 5]), .1), -1, 1)))
    n = w[:, 0].astype(int)
    c = lambda v: v - np.bincount(n, v)[n] / np.bincount(n)[n]
    X = np.column_stack([c(v) for v in ((r > 60).astype(float), w[:, 2], w[:, 1], w[:, 1] ** 2, w[:, 3], w[:, 3] ** 2, *(w[:, k] for k in extra))])
    return np.linalg.lstsq(X, c(w[:, 6]), rcond=None)[0][0]


def say(word, b):
    k = [np.mean(b[np.concatenate([day[i] for i in rng.integers(len(day), size=len(day))])]) for _ in range(4000)]
    e = np.array([b[d].mean() for d in day])  # tags of one date are flipped together
    z = (np.array(list(itertools.product((-1, 1), repeat=len(e)))) * e).mean(1)
    print(f"{word}: {100 * b.mean():+.2f}% (95% by date {100 * np.quantile(k, .025):+.1f} to {100 * np.quantile(k, .975):+.1f}), shorter on {(b < 0).sum()} of {len(b)} tags, exact sign flips over dates two-sided p {np.mean(np.abs(z) >= abs(e.mean()) - 1e-12):.4f}")


x = np.array([rolled(w) for w in D.values()])
y = np.array([rolled(w, (7,)) for w in D.values()])
z = np.array([rolled(w, (7, 8)) for w in D.values()])
say("rolled over 60 degrees against back up, gap between clicks", x)
say("   turning sideways taken out", y)
say("   turning up and down taken out too", z)
say("   what the turning sideways takes away", x - y)
