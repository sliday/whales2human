"""Checks of length.py made after the score: each site, noise, a delay fixed to the recorder, error in the measured length.

    python3 length_after.py lengths.csv pace-table.csv [...]"""
import sys

import numpy as np

import length as L
import pace as P


def taken_out(d, v, k, covariates):
    r = v.copy()
    for s in np.unique(d["season"][k]):
        m = k[d["season"][k] == s]
        if len(m) >= 12:
            X = np.c_[np.ones(len(m)), *[c[m] - c[m].mean() for c in covariates]]
            r[m] = v[m] - X @ np.linalg.lstsq(X, v[m], rcond=None)[0]
    return r


def needed(d, q, x, y):
    """How good must the measured length be, at worst, for size not to carry the whole likeness of pace?
    With reliability r (true share of its spread) a slope shrinks by r, so length carries slope^2 * cov(length) / r^2."""
    k = np.unique(q)
    u, i = np.unique(d["station_day"][k], return_inverse=True)
    zx, zy = P.centred(d, q, x), P.centred(d, q, y)
    slope = np.polyfit(zx[k], zy[k], 1, w=np.sqrt(1 / np.bincount(i)[i]))[0]
    day, a, b = d["station_day"][q[:, 0]], q[:, 0], q[:, 1]
    _, N, M = P.score_of(day, zy[a], zy[b])[1:]
    _, C, V = P.score_of(day, zx[a], zx[b])[1:]
    part, like = slope ** 2 * C.sum() / M.sum(), N.sum() / M.sum()
    print(f"measured length carries {part:+.3f} of the likeness of pace {like:+.2f}. It would carry all of it if only {np.sqrt(max(part, 0) / like):.0%} of the spread in measured length were true. "
          f"At least {C.sum() / V.sum():.0%} is true, or two whales could not be that alike")


def main(path, tables):
    d = L.read(path, tables)
    p = P.pairs(d)
    x, y = np.log(d["spacing"]), np.log(d["pace"])
    clear = np.isfinite(x)
    q = p[clear[p].all(1)]
    k = np.unique(q)
    site = np.array([s[:3] for s in d["station_day"]])
    print(path)
    for s in np.unique(site[k]):
        m = k[site[k] == s]
        v = d["spacing"][m]
        width = 0.1
        most = max(np.mean(abs(v - c) < width / 2) for c in v)
        print(f"{s}: {len(m)} whales, spacing 10, 25, 50, 75, 90%: {' '.join(f'{a:.2f}' for a in np.percentile(v, [10, 25, 50, 75, 90]))} ms. Largest share within {width} ms: {most:.0%}")
        P.line("  length", d, P.centred(d, q, x), q[site[q[:, 0]] == s])
    noise, loud = d["noise"], d["snr"]
    P.line("length, noise and loudness taken out", d, P.centred(d, q, taken_out(d, x, k, [noise, loud])), q)
    P.line("pace, length, noise, loudness taken out", d, P.centred(d, q, taken_out(d, y, k, [x, x ** 2, noise, loud])), q)
    needed(d, q, x, y)
    a = d["bearing"]
    gap = abs(P.turn(a[q[:, 0]] - a[q[:, 1]]))
    for lo, hi in ((12, 45), (45, 181)):
        P.line(f"length, {lo} to {min(hi, 180)} degrees apart", d, P.centred(d, q, x), q[(gap >= lo) & (gap < hi)])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
