"""Do companions swim the same way more closely with the new heading? Rule 17 of plan.md.

heading.py S06 CODAS.csv     CODAS.csv is the S19A table, for the times when the tags went on
Pairs, clocks and score come from ../compass-repair/companions.py by @ponikarovskii, after T-1614 by @abarsegov.
Needs NumPy and SciPy. Ten seconds.
"""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "compass-repair")]
from companions import BAD, CLOCK, PAIRS, STEP, unit  # noqa: E402
from frame import read  # noqa: E402


def way(A, M, x):
    """The horizontal part of the direction x against magnetic north, as a complex number."""
    up = unit(A)
    north = unit(M - (M * up).sum(1, keepdims=True) * up)
    ahead = x - (x * up).sum(1, keepdims=True) * up
    return (ahead * north).sum(1) - 1j * (ahead * np.cross(north, up)).sum(1)


def courses(folder, tag):
    """Per second: depth, course as published, course by the new nose. The three tags with a wrong sign get a repaired accelerometer in both."""
    d = loadmat(next(folder.rglob(tag + "prh1*.mat")), variable_names=["p", "fs", "A", "M", "Aw", "Mw"])
    p, (A, M, Aw, Mw), n = d["p"].ravel(), (d[k].astype(float) for k in ("A", "M", "Aw", "Mw")), len(d["p"]) // 10
    t, flip = np.arange(len(p)) / 10, np.array([-1, 1, 1]) if tag in BAD else np.ones(3)
    # the published first axis, seen in the tag's own frame: the row of the turn C = F(Aw, Mw) F(A, M)'
    f = lambda a, m: np.stack([unit(a), unit(np.cross(a, m)), np.cross(unit(a), unit(np.cross(a, m)))], -1)
    old = np.einsum("nj,nkj->nk", f(Aw, Mw)[:, 0], f(A, M))
    new = np.full_like(old, np.nan)
    for a, b, C in read(tag):
        new[(t >= a) & (t < b)] = C[0]
    second = lambda x: x[:n * 10].reshape(n, 10).mean(1)
    return second(p), second(way(A * flip, M, old * flip)), second(way(A * flip, M, new * flip))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    folder, on = Path(sys.argv[1]), {}
    with open(sys.argv[2], encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["TagOnTime"]:
                on[r["Tag"][2:]] = np.dot([3600, 60, 1], [int(x) for x in r["TagOnTime"].split(":")])
    all_, dives = [], []
    print("pair                     minutes  of these heading changed by 15 degrees or more:  minutes  score as published  new")
    for a, b in (p.split() for p in PAIRS):
        lag = int(round(CLOCK[b] - CLOCK[a] if a in CLOCK else on[b[5:]] - on[a[5:]]))
        x, y = ([w[max(k, 0):] for w in courses(folder, tag)] for tag, k in ((a, lag), (b, -lag)))
        n = min(len(x[0]), len(y[0])) // STEP
        x, y = ([w[:n * STEP].reshape(n, STEP) for w in c] for c in (x, y))
        deep = (x[0].min(1) >= 100) & (y[0].min(1) >= 100)
        X, Y = ([w.mean(1) for w in c[1:]] for c in (x, y))
        ok = deep & np.isfinite(X[0] * X[1] * Y[0] * Y[1])
        moved = np.maximum(*(np.abs(np.degrees(np.angle(c[1] * c[0].conj()))) for c in (X, Y))) >= 15
        k = ok & moved
        z = np.stack([X[0] * Y[0].conj(), X[1] * Y[1].conj()])
        score = lambda m: [float(q[m].real.sum() / np.abs(q[m]).sum()) for q in z]
        print(f"{a} {b} {ok.sum():8d} {k.sum():57d}" + ("".join(f"{s:+15.2f}" for s in score(k)) if k.any() else ""))
        all_.append(z[:, k])
        i = np.flatnonzero(ok)
        for run in np.split(i, np.flatnonzero(np.diff(i) > 15) + 1) if len(i) else []:   # a shared dive
            m = np.zeros(n, bool)
            m[run] = True
            if (m & k).sum() >= 5:
                dives.append((a, b, *score(m & k)))
    z = np.concatenate(all_, 1)
    total = [q.real.sum() / np.abs(q).sum() for q in z]
    up = sum(d[3] > d[2] for d in dives)
    print(f"together: {z.shape[1]} minutes, {total[0]:+.2f} as published, {total[1]:+.2f} with the new heading; higher in {up} of {len(dives)} shared dives ({up / len(dives):.0%})")
