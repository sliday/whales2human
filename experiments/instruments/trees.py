"""Added after the score: do the instruments tell more to a forest of trees than to a line with a bend?    python3 trees.py HOURS.csv PACE.csv COURSE.csv

Needs scikit-learn. 500 trees, at least 10 whales in a leaf, whole weeks left out in ten folds. For course the forest learns the common course from the bearing too.
The last two rows are a check of the forest itself: a pace that follows the depth of the echo or the temperature, as in plan.md."""
import sys

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import GroupKFold

import forecast as f


def forest(T, X, w):
    e = np.empty(len(T["y"]))
    for a, b in GroupKFold(10).split(X, T["y"], T["week"]):
        m = RandomForestRegressor(500, min_samples_leaf=10, max_features=0.4, n_jobs=4, random_state=0).fit(X[a], T["y"][a], w[a])
        e[b] = T["y"][b] - m.predict(X[b])
    return e


def weight(T):
    i = np.unique(T["week"], return_inverse=True)[1]
    return 1 / np.sqrt(np.bincount(i))[i]


H = f.read(sys.argv[1])
jobs = [("pace", sys.argv[2], None), ("course", sys.argv[3], None)]
for k, (kind, j) in {"planted: pace after the depth of the echo": ("echosounder", 14), "planted: pace after the temperature": ("thermometer", 0)}.items():
    rng = np.random.default_rng(0)
    jobs.append((k, sys.argv[2], lambda F, d, kind=kind, j=j: np.sqrt(f.SHARE) * (F[kind][:, j] - F[kind][:, j].mean()) / F[kind][:, j].std() + np.sqrt(1 - f.SHARE) * rng.normal(size=len(d["hour"]))))
for name, path, make in jobs:
    T, F = f.table(path, H, "course" if name == "course" else "pace", make)
    X, w = np.concatenate(list(F.values()), 1), weight(T)
    e = {"usual": T["y"], "instruments": forest(T, X, w), "both": forest(T, np.c_[X, T["early"]], w)}
    print(name, "| instruments {:+.1%} ({:+.1%} to {:+.1%})".format(*f.against(e, "instruments", "usual", T["week"], 95)),
          "| earlier whales beyond them {:+.1%} ({:+.1%} to {:+.1%})".format(*f.against(e, "both", "instruments", T["week"], 95)))
