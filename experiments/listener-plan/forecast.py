"""Forecast of a whale's next movement from its own past. Reads no call file. Step 2 of plan.md.

python3 -s forecast.py MOVEDIR MODELDIR     trains the depth helpers and the seven folds (about 10 minutes)
At moment t nothing later than t-5 is read: the depth at t-5 itself, else whole seconds before it. Needs scikit-learn 1.10.0.
"""
import pathlib
import pickle
import sys

import numpy as np

# Suspected release of the tag (W02, experiments/dive.py). Training stops 30 s earlier.
RELEASE = {"14_106a": 30655, "14_106b": 32175, "14_114b": 23390, "14_119a": 33470, "14_119b": 31620,
           "15_061b": 26830, "15_078a": 35600, "15_085a": 34260, "15_090b": 32485}
# Dates that share a known wearer stay in one fold.
FOLD = {"15_061": 0, "14_106": 1, "14_119": 2, "15_091": 2, "15_097": 2, "15_078": 3, "15_085": 3, "15_090": 3,
        "15_100": 4, "14_114": 4, "16_133": 4, "16_134": 4, "16_103": 5, "16_115": 6}


def total(v):
    return np.concatenate([np.zeros(1, v.dtype), np.cumsum(v)])


def load(path):
    z = np.load(path)
    r = {k: z[k] for k in z.files}
    r["until"] = min(int(r["until"]), RELEASE.get(pathlib.Path(path).stem, 10**9) - 30)
    return r


def angle(a, b):
    """Degrees between two axes, each (horizontal as a complex number, vertical)."""
    x = (a[0] * np.conj(b[0])).real + a[1] * b[1]
    y = np.sqrt((abs(a[0])**2 + a[1]**2) * (abs(b[0])**2 + b[1]**2) + 1e-12)
    return np.degrees(np.arccos(np.clip(x / y, -1, 1)))


def outcomes(rec, t):
    """Vertical speed 0-10 s, rotation 0-10 s, turn, vertical speed 0-60 s."""
    p, level, up, rate = rec["p"], total(rec["level"]), total(rec["up"]), total(rec["rate"])
    m = lambda c, a, b: (c[t + b] - c[t + a]) / (b - a)
    # rate of second s compares it with the second before, so 1 to 10 is the rotation from t to t+11
    turn = angle((m(level, -15, -5), m(up, -15, -5)), (m(level, 0, 10), m(up, 0, 10)))
    return np.column_stack([(p[t + 10] - p[t]) / 10, np.log(m(rate, 1, 11) + .1), np.log(turn + 1), (p[t + 60] - p[t]) / 60])


def dives(p):
    """For every second: time since depth was under 3 m and over 100 m, deepest point of this dive, the dive before."""
    n = len(p)
    i = np.arange(n)
    last = lambda c: np.maximum.accumulate(np.where(c, i, -3600))
    under = p > 20
    start = np.flatnonzero(under & ~np.r_[False, under[:-1]])
    end = np.flatnonzero(under & ~np.r_[under[1:], False])
    best, depth, length, since = np.zeros(n), np.zeros(n), np.zeros(n), np.full(n, 7200.)
    for a, b in zip(start, end):
        best[a:b + 1] = np.maximum.accumulate(p[a:b + 1])
        if b - a > 60:
            depth[b + 1:], length[b + 1:], since[b + 1:] = best[b], b - a, i[b + 1:] - b
    return np.stack([np.minimum(i - last(p < 3), 3600), np.minimum(i - last(p > 100), 7200), best, depth, length, np.minimum(since, 7200)], 1)


def depth_columns(p, t):
    """Columns 1 to 24: from depth alone."""
    h = t - 5
    c = total(p)
    back = lambda s: p[np.maximum(h - s, 0)]
    d = p[h]
    speed = [(d - back(s)) / s for s in (3, 6, 10, 20, 40, 60, 120, 300, 900)]
    mean = [(c[h + 1] - c[np.maximum(h - s, 0)]) / (h + 1 - np.maximum(h - s, 0)) for s in (60, 300, 1200, 3600)]
    dive = dives(p)[h]
    return np.column_stack([d, np.log1p(np.maximum(d, 0)), *speed, (back(10) - back(20)) / 10, (back(20) - back(30)) / 10,
                            *mean, dive, d / (dive[:, 2] + 10)])


def body_columns(rec, t):
    """Columns 25 to 84: rotation, acceleration, posture, turning."""
    h = t - 5

    def mean(c, a, b):                                  # mean over seconds h-b to h-a-1, cut at the start of the record
        hi, lo = np.maximum(h - a, 0), np.maximum(h - b, 0)
        return (c[hi] - c[lo]) / np.maximum(hi - lo, 1)

    f = []
    for k in ("rate", "odba", "jerk"):
        c, q = total(np.log(rec[k] + .01)), total(rec[k])
        f += [np.log(mean(q, 0, s) + .1) for s in (5, 10, 20, 60)] + [mean(c, 0, s) for s in (3, 10, 40, 120, 300, 900)]
        f += [np.log(mean(q, 10, 20) + .1)]
    level, up, up2, roll = total(rec["level"]), total(rec["up"]), total(rec["up"]**2), total(rec["roll"])
    f += [mean(up, 0, s) for s in (3, 10, 20, 60, 300)] + [mean(up, 10, 20)]
    f += [np.sqrt(np.maximum(mean(up2, 0, s) - mean(up, 0, s)**2, 0)) for s in (10, 20, 60, 300)]
    f += [mean(roll, 0, s) for s in (5, 10, 60, 300)]
    f += [np.sqrt(abs(mean(level, 0, s))**2 + mean(up, 0, s)**2) for s in (5, 10, 20, 60, 300)]
    turn = lambda a, b, c, d: np.log1p(angle((mean(level, a, b), mean(up, a, b)), (mean(level, c, d), mean(up, c, d))))
    f += [turn(*w) for w in ((0, 3, 3, 6), (0, 5, 5, 10), (0, 10, 10, 20), (10, 20, 20, 30), (0, 30, 30, 60), (0, 3, 0, 10), (0, 60, 60, 120))]
    return np.column_stack([*f, np.mean([turn(s, s + 10, s + 15, s + 25) for s in range(0, 120, 15)], 0)])


def coarse(p):
    return np.round(np.maximum(p, 0) / 2) * 2           # the satellite tags give depth in steps of 2 m


def columns(rec, t, helpers):
    """All 86 columns: 84 and the two depth helpers."""
    q = depth_columns(coarse(rec["p"]), t)
    return np.column_stack([depth_columns(rec["p"], t), body_columns(rec, t), *[m.predict(q) for m in helpers]])


def predict(model, rec, t):
    x = columns(rec, t, model["adb"])
    return np.column_stack([np.mean([m.predict(x) for m in pair], 0) for pair in model["models"]])


def trees(seed=0):
    from sklearn.ensemble import HistGradientBoostingRegressor
    return HistGradientBoostingRegressor(learning_rate=.05, max_iter=300, max_leaf_nodes=31, min_samples_leaf=200, l2_regularization=5.,
                                         max_features=.4, early_stopping=False, random_state=seed)


def helpers(folder):
    X, Y, W = [], [], []
    rng = np.random.default_rng(1)
    for f in sorted(pathlib.Path(folder).glob("adb_*.npz")):
        p = np.load(f)["p"].astype(float)
        t = np.arange(4000, len(p) - 72, 5)
        gaps = total((~np.isfinite(p)).astype(int))
        t = t[np.isfinite(p[t]) & (gaps[t + 61] == gaps[np.maximum(t - 1200, 0)])]
        t = np.sort(rng.choice(t, min(len(t), 60000), replace=False))
        p = coarse(np.nan_to_num(p))
        X.append(depth_columns(p, t).astype(np.float32))
        Y.append(np.column_stack([(p[t + 10] - p[t]) / 10, (p[t + 60] - p[t]) / 60]))
        W.append(np.full(len(t), len(t)**-.5))
    X, Y, W = map(np.concatenate, (X, Y, W))
    return [trees().fit(X, Y[:, j], W) for j in range(2)]


def train(folder, out):
    adb, D = helpers(folder), {}
    for f in sorted(pathlib.Path(folder).glob("1?_*.npz")):
        r = load(f)
        t = np.arange(60, min(len(r["p"]) - 72, r["until"] - 60), 5)
        bad = total((~r["fine"]).astype(int))
        t = t[bad[t + 60] == bad[t - 25]]
        # moments shallower than 30 m count four times; a tag weighs as the root of its moments
        D[f.stem] = columns(r, t, adb).astype(np.float32), outcomes(r, t), (1 + 3 * (r["p"][t - 5] < 30)) / len(t)**.5
    low, high = np.percentile(np.concatenate([d[1] for d in D.values()]), [.5, 99.5], 0)
    for fold in range(7):
        use = [k for k in D if FOLD[k[:6]] != fold]
        X, Y, W = (np.concatenate([D[k][i] for k in use]) for i in range(3))
        Y = np.clip(Y, low, high)
        models = [[trees(s).fit(X, Y[:, j], W) for s in (0, 1)] for j in range(4)]
        pickle.dump(dict(models=models, adb=adb), open(out / f"fold_{fold}.pkl", "wb"))
        print("fold", fold, "held out", *[k for k in D if k not in use], "moments", len(X), flush=True)


if __name__ == "__main__":
    models = pathlib.Path(sys.argv[2])
    models.mkdir(parents=True, exist_ok=True)
    train(sys.argv[1], models)
