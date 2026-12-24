"""Checks made after the review of #2022, from the tables.    python3 review.py

1. What the frozen weights of the forecast cost, with and without the neighbours, and the weights that fit these whales best.
2. One recording against other recordings of the same day, both with whales 12 degrees apart or more."""
import numpy as np

import aeon as A
import after as Z
import sides as B

P = A.P


def rows(d, p):
    """own late pace, own early pace and the neighbours' early pace, each minus the middle, with a day's weight capped as in the score"""
    early, late, near = np.log(d["early"]), np.log(d["late"]), {}
    for i, j in p:
        near.setdefault(i, []).append(j)
        near.setdefault(j, []).append(i)
    mean = np.log(d["pace"]) - P.centred(d, p, cut=9)
    k = [i for i, js in sorted(near.items()) if np.isfinite(late[i] + early[i]) and np.isfinite(early[js]).any()]
    x = np.clip([(late[i] - mean[i], early[i] - mean[i], np.nanmean(early[near[i]]) - mean[i]) for i in k], -P.CUT, P.CUT)
    i = np.unique(d["station_day"][k], return_inverse=True)[1]
    n = np.bincount(i)
    return x, (np.minimum(n, A.FULL) / n)[i]


def main():
    for year in Z.YEARS:
        d = P.read(Z.tables("pace", [year]))
        x, w = rows(d, P.pairs(d))
        e = lambda *b: (w * (x[:, 0] - x[:, 1:] @ np.array(b)) ** 2).sum()
        own = e(P.OWN, 0)
        r = np.sqrt(w)[:, None]
        one = np.linalg.lstsq(x[:, 1:2] * r, x[:, 0] * r[:, 0], rcond=None)[0]
        two = np.linalg.lstsq(x[:, 1:] * r, x[:, 0] * r[:, 0], rcond=None)[0]
        print(f"{year}: {len(x)} whales. Squared error less than with the own pace alone at the frozen weight {P.OWN:.2f}")
        print(f"  frozen weights {P.BOTH[0]:.2f} own and {P.BOTH[1]:.2f} neighbours {1 - e(*P.BOTH) / own:+.1%}, own weight {P.BOTH[0]:.2f} and no neighbours {1 - e(P.BOTH[0], 0) / own:+.1%}")
        print(f"  fitted to these whales: own alone {one[0]:.2f}, own {two[0]:.2f} and neighbours {two[1]:+.2f}. The neighbours take off {1 - e(*two) / e(one[0], 0):+.1%}")
    d = P.read(Z.tables("pace"))
    p = P.pairs(d)
    z, at, c, q = P.centred(d, p), d["station_day"], np.unique(p), []
    for v in np.unique(at[c]):
        i = c[at[c] == v]
        a, b = (i[k] for k in np.triu_indices(len(i), 1))
        q.append(np.c_[a, b][d["recording"][a] != d["recording"][b]])
    q = np.vstack(q)
    h = abs(d["hour"][q[:, 0]] - d["hour"][q[:, 1]])
    gap = abs(P.turn(d["bearing"][q[:, 0]] - d["bearing"][q[:, 1]]))
    near = h <= 1.5
    A.alike("other recording, 1.5 h, under 12 degrees", d, z, q[near & (gap < 12)])
    A.alike("other recording, 1.5 h, 12 degrees or more", d, z, q[near & (gap >= 12)])
    A.alike("other recording, 1.5 to 6 h, 12 or more", d, z, q[(h > 1.5) & (h <= 6) & (gap >= 12)])
    A.alike("other recording, over 6 h, 12 or more", d, z, q[(h > 6) & (gap >= 12)])
    B.contrast("one recording minus 1.5 h, 12 or more", d, z, p, q[near & (gap >= 12)])
    B.contrast("one recording minus same day, 12 or more", d, z, p, q[gap >= 12])


if __name__ == "__main__":
    main()
