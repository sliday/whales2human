"""Separate a new feature from a new interaction between histories."""

from pathlib import Path
import sys
import numpy as np
from scipy.special import log_softmax

sys.path.insert(0, str(Path(__file__).resolve().parent))
import history as r


def test(data, clock):
    rows, x, h, d, slots = data
    mats = r.design(x, h, d, clock)
    y = np.array([z.y for z in rows])
    L, I = mats[4:6]
    z = d[:, 4] - d[:, 3]
    own = ((z[h[:, 0]] == z[h[:, 0, 0], None]) & (h[:, 0] > 0)).sum(1) / (h[:, 0] > 0).sum(1)
    other = h[:, 1, 0] > 0
    prior = np.where(d[h[:, 0, 0], 5] > 0, 3, 1 + z[h[:, 0, 0]]).astype(int)
    last = (z[h[:, 1, 0]] == z[h[:, 0, 0]]) & other
    fake = np.c_[L, own * other, own * own * other]
    if clock:
        fake = np.c_[fake, own * other * abs(x[:, 0] - d[h[:, 0, 0], 0])]
    tests = [L, np.c_[L, last], I[:, : L.shape[1] + 1], I[:, : L.shape[1] + 2], I, fake]
    pred = np.zeros((len(rows), len(tests) + 1))
    for day in sorted(set(z.day for z in rows)):
        te = np.flatnonzero([z.day == day for z in rows])
        ids = {rows[i].idn for i in te} - {""}
        tr = np.flatnonzero(
            [z.panel == "early" and abs((z.day - day).days) > 1 and z.idn not in ids for z in rows]
        )
        w = r.base["weights"]([rows[i] for i in tr])
        for j, X in enumerate(tests):
            b, i = r.solve(X, y, tr, w)
            pred[te, j] = -log_softmax(X[te] @ b + i, axis=1)[np.arange(len(te)), y[te]] / np.log(2)
        freq = (1 + w @ np.eye(4)[y[tr]]) / (w.sum() + 4)
        pred[te, -1] = -np.log2(0.75 * (prior[te] == y[te]) + 0.25 * freq[y[te]])
    for panel in r.base["panels"]:
        ix = np.array([z.panel == panel for z in rows])
        w = np.zeros(len(rows))
        w[ix] = r.base["weights"]([z for z, k in zip(rows, ix) if k]) / ix.sum()
        print(clock, panel, "L last agreement product I fake repeat", (w @ pred).round(6))
        for k, mask in [
            ("absent", ~other),
            ("latest", other & (h[:, 1, 1] == 0)),
            ("multiple", h[:, 1, 1] > 0),
        ] + [
            (day, np.array([z.day == day for z in rows]))
            for day in sorted(set(z.day for z, f in zip(rows, ix) if f))
        ]:
            sub = mask & ix
            avg = w[sub] @ pred[sub]
            print(
                k,
                sum(sub),
                "net L−I, L−agreement, agreement−product, L−fake",
                np.round([avg[0] - avg[4], avg[0] - avg[2], avg[2] - avg[3], avg[0] - avg[5]], 6),
            )


if __name__ == "__main__":
    data = r.collect(*r.base["inputs"](*map(Path, sys.argv[1:3])))
    for clock in range(3):
        test(data, clock)
