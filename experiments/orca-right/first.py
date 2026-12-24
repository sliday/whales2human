"""The tags of 2009 to 2014, where the pattern was found. Usage: first.py DIR   (files made by experiments/orca-side/reduce.py of #1850)

Positive roll = right side up = the whale lies on its LEFT (Mark Johnson's a2pr.m). Share of time on the right side among all time on a side.
"""
import glob
import itertools
import re
import sys

import numpy as np

rng = np.random.default_rng(1)
T = {}
for f in sorted(glob.glob(sys.argv[1] + "/oo*.npz")):
    m = np.load(f)
    a = np.nan_to_num(m["Aw"].astype(float))
    T[re.search(r"oo(\d\d_\d+[a-z])", f)[1]] = m["p"].astype(float), np.degrees(m["roll"].astype(float)), np.r_[0, np.linalg.norm(np.diff(a, axis=0), axis=1)]


def flips(x):
    x = np.array(x) - .5
    z = (rng.choice([-1, 1], (40000, len(x))) if len(x) > 16 else np.array(list(itertools.product((1, -1), repeat=len(x))))) @ x
    return np.mean(np.abs(z) >= abs(x.sum()) - 1e-12)


def windows(t, dive=30):
    """(depth, roll at the peak of jerk) in steps of 2 s through dives deeper than 30 m, as the table of 2020 is made"""
    z, r, j = T[t]
    d = np.diff(np.r_[0, (z > .5).astype(int), 0])
    out = []
    for x, y in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
        if z[x:y].max() > dive:
            out += [(z[i:i + 10].mean(), r[i + j[i:i + 10].argmax()]) for i in range(x, y - 9, 10)]
    return np.array(out).reshape(-1, 2)


def share(w, lo=45, hi=135, deep=(30, 1e9), least=20):
    k = (w[:, 0] > deep[0]) & (w[:, 0] <= deep[1]) & (np.abs(w[:, 1]) > lo) & (np.abs(w[:, 1]) < hi)
    return (np.mean(w[k, 1] < 0), k.sum()) if k.sum() >= least else None


if __name__ == "__main__":
    W = {t: windows(t) for t in T}
    keep = None
    for word, kw in (("below 30 m", {}), ("below 30 m, 60 to 120 degrees", {"lo": 60, "hi": 120}), ("5 to 30 m of the same dives", {"deep": (5, 30)})):
        s = {t: v for t, w in W.items() if (v := share(w, **kw))}
        x = [v[0] for v in s.values()]
        print(f"{word}: {len(x)} tags, {sum(v[1] for v in s.values())} windows of 2 s on a side, on the RIGHT {100 * np.mean(x):.0f}%, over half in {sum(v > .5 for v in x)}, two-sided p {flips(x):.4f}; " + ", ".join(f"{t} {100 * v[0]:.0f} ({v[1]})" for t, v in s.items()))
        keep = x if keep is None else keep
    # power for the whales of 2020: shares drawn from those above
    for n in (8, 9, 10, 11):
        print(f"{n} whales like these would pass in {100 * np.mean([(lambda v: np.mean(v) > .5 and flips(v) < .05)(rng.choice(keep, n)) for _ in range(400)]):.0f}% of draws")
