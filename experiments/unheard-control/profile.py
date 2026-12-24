"""Why do the two programs differ? The likelihood along the pull, from eight starting points for every value. After the score.

    python3 profile.py hunts.csv

ml fits the whale means (model.py). reml integrates them out (recount.py)."""
import sys

import numpy as np
from scipy.linalg import cho_factor, cho_solve

import model as m

g = m.gulf(sys.argv[1], m.MARCH)
STARTS = [(a, h, o, k) for a in (.8, .3) for h in (1.5, 12) for o, k in ((.5, 1), (.3, 12))]


def extra(p, b):
    """What integrating the means out adds to minus log likelihood."""
    L = np.eye(len(g.y)) - b * g.H
    LX = L @ g.X
    return .5 * np.linalg.slogdet(LX.T @ cho_solve(cho_factor(g.cov(p, np.arange(len(g.y))), lower=True), LX))[1]


def one(job):
    b, kind = job
    s, y, best = g.y.std(), g.y, None
    lo, hi = np.log([s / 100, .5, s / 100, .5, s / 20]), np.log([s * 3, 96, s * 3, 96, s * 3])
    f = (lambda p: g.nll(p, b, y)) if kind == "ml" else (lambda p: g.nll(p, b, y) + extra(p, b))
    for a, h, o, k in STARTS:
        r = m.minimize(f, np.clip(np.log([s * a, h, s * o, k, s * .5]), lo, hi), method="L-BFGS-B", bounds=[*zip(lo, hi)])
        if best is None or r.fun < best.fun:
            best = r
    return best.fun, np.exp(best.x)


if __name__ == "__main__":
    B = np.round(np.arange(-.3, .71, .1), 2)
    with m.mp.get_context("fork").Pool(8) as pool:
        out = pool.map(one, [(b, k) for k in ("ml", "reml") for b in B], chunksize=1)
    for k, part in zip(("ml", "reml"), (out[:len(B)], out[len(B):])):
        top = min(v for v, _ in part)
        print(k)
        for b, (v, p) in zip(B, part):
            print(f"  pull {b:+.1f}: {2 * (v - top):6.2f} below the best | shared {p[0]:4.0f} m, {p[1]:4.1f} h | own {p[2]:4.0f} m, {p[3]:4.1f} h | noise {p[4]:3.0f} m")
