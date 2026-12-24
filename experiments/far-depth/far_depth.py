"""Do whales kilometres apart also hunt at one depth in the same dive? python far_depth.py GOC [--plan]

Cases, score and chance are those of T-1566 (close companions, -.048 log units), on whales that were apart.
--plan counts cases and measures power; it prints no comparison of two whales' depths.
"""
import hashlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import numpy as np
import pandas as pd

from tags import dives, load

APRIL, MARCH = ["4400829", "4405883", "4405910", "4405922"], "4405963"
START, SHARE, CLOSE, CLOSE_SD = 1175558400.0, .5, -.048, .012          # 3 April 2007 00:00 UTC; overlap; score and chance spread of T-1566
ARMS = {"3 to 20 km apart": (3, 20), "over 20 km apart": (20, 1e9)}


def cases(D, share=SHARE):
    """dives of two whales that overlap for at least `share` of the shorter one, each the other's best"""
    out = []
    for x, y in combinations(sorted(D), 2):
        u, v = D[x], D[y]
        both = np.minimum(u[:, 1][:, None], v[:, 1]) - np.maximum(u[:, 0][:, None], v[:, 0])
        both = both / np.minimum((u[:, 1] - u[:, 0])[:, None], v[:, 1] - v[:, 0])
        for i in range(len(u)):
            j = both[i].argmax()
            if both[i, j] >= share and both[:, j].argmax() == i:
                out.append((x, i, y, j))
    return out


def places(d):
    f = os.path.join(d, "gps.csv")
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs.sha256")
    want = {l.split()[1].split("/")[-1]: l.split()[0] for l in open(here)}
    with open(f, "rb") as h:
        assert hashlib.file_digest(h, "sha256").hexdigest() == want["gps.csv"], "another version of gps.csv"
    g = pd.read_csv(f, dtype=str).dropna(subset=["location-lat", "location-long"])
    g["t"] = pd.to_datetime(g["timestamp"]).to_numpy().astype("datetime64[s]").astype("int64")
    return {k: q.sort_values("t")[["t", "location-lat", "location-long"]].astype(float).to_numpy() for k, q in g.groupby("individual-local-identifier")}


def km(P, x, y, t, gap=4 * 3600):
    """distance at time t between fixes at most four hours apart, NaN where unknown"""
    at = []
    for p in (P[x], P[y]):
        j = np.searchsorted(p[:, 0], t)
        if j == 0 or j == len(p) or p[j, 0] - p[j - 1, 0] > gap:
            return np.nan
        at.append((np.interp(t, p[:, 0], p[:, 1]), np.interp(t, p[:, 0], p[:, 2])))
    (a, b), (c, d) = at
    return float(np.hypot((a - c) * 111.2, (b - d) * 111.2 * np.cos(np.radians(a))))


def score(c, z):
    """mean over cases: distance now less the mean distance to the dives beside, log units; below zero means nearer now"""
    d = []
    for x, i, y, j in c:
        far = [abs(z[x][i + a] - z[y][j + b]) for a, b in ((0, -1), (0, 1), (-1, 0), (1, 0)) if 0 <= i + a < len(z[x]) and 0 <= j + b < len(z[y])]
        d.append(abs(z[x][i] - z[y][j]) - np.mean(far) if far else np.nan)
    return np.nanmean(d)


def turn(z, rng):
    """chance: each whale's depths move along its own dives by a random number of places, order kept"""
    return {w: np.roll(v, rng.integers(len(v))) for w, v in z.items()}


def test(c, z, rng, n=9999):
    real = score(c, z)
    null = np.array([score(c, turn(z, rng)) for _ in range(n)])
    return real, null, (1 + (null <= real + 1e-12).sum()) / (n + 1)


def verdict(real, null, p):
    if p <= .05:
        return "whales apart share the depth of a dive too"
    # as strong as for close companions? the score would then lie around CLOSE with the spread that chance gives here and there
    return "weaker than for close companions" if real > CLOSE + 1.645 * np.hypot(null.std(), CLOSE_SD) else "undecided"


def pick(d, P, lo, hi, deep=200., bottom=.8, share=SHARE, start=START):
    D = {w: dives(*d[w], deep=deep, bottom=bottom) for w in APRIL + [MARCH]}
    D = {w: v[v[:, 0] >= start] for w, v in D.items()}
    c = [q for q in cases(D, share) if lo <= km(P, q[0], q[2], (max(D[q[0]][q[1], 0], D[q[2]][q[3], 0]) + min(D[q[0]][q[1], 1], D[q[2]][q[3], 1])) / 2) < hi]
    return D, c


def world(a):
    c, z, pull, seed = a
    rng = np.random.default_rng(seed)
    new = turn(z, rng)
    for x, i, y, j in c:
        new[y][j] += pull * (new[x][i] - new[y][j])
    r = test(c, new, rng, 199)
    return r[0], verdict(*r)


def main():
    d, P, rng = load(sys.argv[1]), places(sys.argv[1]), np.random.default_rng(20261222)
    for name, (lo, hi) in ARMS.items():
        D, c = pick(d, P, lo, hi)
        z = {w: np.log(v[:, 2]) for w, v in D.items()}
        pairs = pd.Series([f"{q[0]}-{q[2]}" for q in c]).value_counts().to_dict()
        print(f"{name}: {len(c)} cases", pairs)
        if "--plan" in sys.argv:
            with ProcessPoolExecutor(8) as ex:
                for pull in (0, .1, .15, .2, .3):
                    w = list(ex.map(world, [(c, z, pull, s) for s in range(200)], chunksize=5))
                    v = [q[1] for q in w]
                    print(f"  one closes {pull:.0%} of the distance: score {np.mean([q[0] for q in w]):+.3f}; share too {np.mean([q.startswith('whales') for q in v]):.0%}, weaker {np.mean([q.startswith('weaker') for q in v]):.0%}, undecided {np.mean([q == 'undecided' for q in v]):.0%}")
            continue
        r, null, p = test(c, z, rng)
        print(f"  score {r:+.4f} log units, chance {null.mean():+.4f} ({np.percentile(null, 2.5):+.3f} to {np.percentile(null, 97.5):+.3f}), one-sided p {p:.4f}, close companions had {CLOSE} -> {verdict(r, null, p)}")


if __name__ == "__main__":
    main()
