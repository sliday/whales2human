"""Attempts to break the result, made after the score.   python3 break.py NAME [...]"""
import sys

import numpy as np

import after as A
import who as W


def line(lab, T, week, c):
    m = np.isfinite(T[:, [2, 3]]).all(1)
    v, q, _, k = W.fit(T[m, 1], T[m][:, c], week[m])
    print(f"  {lab:58s} " + ", ".join(W.text(x, y) for x, y in zip(v, q.T)) + f"  {m.sum()} whales, {k} weeks")


def main(names):
    D = [W.load(n) for n in names]
    R = [W.relate(d) for d in D]
    T, week, _ = A.rows(D, R)
    print(" and ".join(names))
    line("the same whales: its own pace alone", T, week, [2])
    line("the same whales: another's pace alone", T, week, [3])
    line("both", T, week, [2, 3])
    U = T.copy()
    ok = np.isfinite(T[:, [2, 3]]).all(1)
    b = np.zeros(400)
    rng = np.random.default_rng(1)
    for n in range(400):                                                      # another's pace mixed among the foretold whales, then a true share of 0.25 planted
        U[ok, 3] = rng.permutation(T[ok, 3])
        y = T[ok, 1] + 0.25 * U[ok, 3]
        v, q, *_ = W.fit(y, U[ok][:, [2, 3]], week[ok], 200)
        b[n] = q[0, 1] > 0
    print(f"  if another whale added 0.25, the test would see it in {b.mean():.0%} of 400 trials")
    far = [(i, j, dt, one, np.where((kind == -1) & (abs((d["bearing"][i] - d["bearing"][j] + 180) % 360 - 180) < 25), 0, kind)) for d, (i, j, dt, one, kind) in zip(D, R)]
    F, w, _ = A.rows(D, far)
    line("another whale only from 25 degrees away or more, both", F, w, [2, 3])
    m = np.isfinite(F[:, 3])
    v, q, _, k = W.fit(F[m, 1], F[m][:, [3]], w[m])
    print(f"  {'the same, another whale alone':58s} {W.text(v[0], q[:, 0])}  {m.sum()} whales, {k} weeks")
    out, w, lag = [], [], []
    for d, (i, j, dt, one, kind) in zip(D, R):                                # both from one and the same earlier recording: equally old, heard under the same conditions
        early = ~one & (dt > W.EARLIER[0]) & (dt < W.EARLIER[1])
        for x in np.unique(i[early]):
            e = early & (i == x)
            a, b = j[e & (kind == 1)], j[e & (kind == -1)]
            lag.append((dt[e & (kind == 1)].mean() if len(a) else np.nan, dt[e & (kind == -1)].mean() if len(b) else np.nan))
            both = np.intersect1d(d["rec"][a], d["rec"][b])
            if len(both):
                out.append((x, d["z"][x], d["z"][a[np.isin(d["rec"][a], both)]].mean(), d["z"][b[np.isin(d["rec"][b], both)]].mean(), np.nan))
                w.append(d["week"][x])
    line("both from one and the same earlier recording", np.array(out), np.array(w), [2, 3])
    line("  another whale alone", np.array(out), np.array(w), [3])
    print("  hours between, middle: its own %.2f, another's %.2f" % tuple(np.nanmedian(np.array(lag), 0)))


if __name__ == "__main__":
    main(sys.argv[1:])
