"""After the score, no vote: what carries the far pairs, and does the nearer of two companions tell more?

    python3 after.py"""
import numpy as np

import distance as D


def text(s, Q):
    return f"{s:+.2f} ({np.percentile(Q, 2.5):+.2f} to {np.percentile(Q, 97.5):+.2f})"


def inside(P, d, Dr):
    """in one recording: how much further apart in depth the far pairs are than the near pairs, in spreads"""
    f, n = np.unique(P.W.file[P.i], return_inverse=True)[1], P.day.max() + 1
    g, near, far = abs(d[P.i] - d[P.j]), P.apart < D.NEAR, P.apart >= D.FAR
    a, b = np.bincount(f, near), np.bincount(f, far)
    ga, gb = np.bincount(f, near * g), np.bincount(f, far * g)
    ok = (a > 0) & (b > 0)
    w = a[ok] * b[ok] / (a[ok] + b[ok])
    day = np.zeros(len(a), int)
    day[f] = P.day
    s, v = np.bincount(day[ok], w * (gb[ok] / b[ok] - ga[ok] / a[ok]), n), np.bincount(day[ok], w, n)
    return s.sum() / v.sum(), (Dr @ s) / (Dr @ v + 1e-12), ok.sum(), (v > 0).sum()


def two_days(P, d):
    """the two days of September 2018 hour by hour"""
    W = P.W
    for q in ("ble50820180910", "ble50820180911"):
        k = np.flatnonzero(W.day == q)
        h = np.array([int(W.file[e][15:17]) for e in k])
        print(f"  {q[6:]}: " + ", ".join(f"{e:02d}h {np.median(W.z[k[h // 3 * 3 == e]]):.0f} m ({(h // 3 * 3 == e).sum()})" for e in range(0, 24, 3) if (h // 3 * 3 == e).any()))


if __name__ == "__main__":
    for s in D.SEASONS:
        P = D.Pairs(s)
        d, Dr = P.W.plain(), P.draws(D.REPS)
        print(s)
        q = inside(P, d, Dr)
        print(f"  far pairs lie further apart in depth than near pairs of the same recording by {text(*q[:2])} spreads, {q[2]} recordings on {q[3]} days")
        big = np.isin(P.W.day[P.i], ["ble50820180910", "ble50820180911"])
        if big.any():
            for say, m in (("10 and 11 September 2018", big), ("all other days", ~big)):
                print(f"  {say}: near {text(*P.likeness(d, m & (P.apart < D.NEAR), Dr))}, {(m & (P.apart < D.NEAR)).sum()} pairs; far {text(*P.likeness(d, m & (P.apart >= D.FAR), Dr))}, {(m & (P.apart >= D.FAR)).sum()} pairs")
            two_days(P, d)
        # the hour of the day taken out
        W = P.W
        h = np.array([int(f[len(e) + 9:len(e) + 11]) for f, e in zip(W.file, W.dep)]) * np.pi / 12
        A = np.column_stack([np.ones(len(h)), np.cos(h), np.sin(h), np.cos(2 * h), np.sin(2 * h)])
        e = d - A @ np.linalg.lstsq(A, d, rcond=None)[0]
        print(f"  with the usual course of the day taken out: near {text(*P.likeness(e, P.apart < D.NEAR, Dr))}, far {text(*P.likeness(e, P.apart >= D.FAR, Dr))}")
    # every season together, days drawn within each part
    C = np.zeros((2, 2, D.REPS + 1))
    for s in D.SEASONS:
        P = D.Pairs(s)
        d, n = P.W.plain(), P.day.max() + 1
        Dr = np.vstack([np.ones(n), P.draws(D.REPS, 1)])
        for e, m in enumerate((P.apart < D.NEAR, P.apart >= D.FAR)):
            C[e, 0] += Dr @ np.bincount(P.day[m], P.w[m] * d[P.i[m]] * d[P.j[m]], n)
            C[e, 1] += Dr @ np.bincount(P.day[m], P.w[m] * (d[P.i[m]] ** 2 + d[P.j[m]] ** 2) / 2, n)
    a, b = C[0, 0] / C[0, 1], C[1, 0] / C[1, 1]
    print(f"all seasons together: near {text(a[0], a[1:])}, far {text(b[0], b[1:])}, difference {text(a[0] - b[0], (a - b)[1:])}")
