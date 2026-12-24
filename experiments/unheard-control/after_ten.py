"""After the score: attempts to break the bound on the ten dates of T-1369, and its control at the drift found there.

    python3 after_ten.py ten.csv [worlds]"""
import sys

import numpy as np

import control as c  # noqa: E402
import model as m  # noqa: E402

T, N = c.T, int(sys.argv[2]) if len(sys.argv) > 2 else 200


def test(g, y):
    s = y.std()
    lo, hi = np.log([s / 100, .5, s / 100, .5, s / 20]), np.log([s * 3, 96, s * 3, 96, s * 3])
    none = g.fit(y, 0)
    ends = [m.minimize(lambda v: g.nll(v[:5], v[5], y), np.r_[np.clip(x[:5], lo + 1e-3, hi - 1e-3), x[5]], method="L-BFGS-B",
                       bounds=[*zip(lo, hi), (-.95, .95)])
            for x in (np.r_[none.x[:5], 0], np.r_[np.log([s * .6, .6, s * .6, 1.4, s * .35]), .35])]
    free = min(ends, key=lambda r: r.fun)
    return free.x[5], none.x[:5]


def planted(job):
    p, b, seed = job
    return test(T, T.made(np.array(p), b, np.random.default_rng(seed)))[0]


def variant(k):
    rows = list(zip(T.day, T.who, T.leaves, T.back, T.y))
    days = list(np.unique(T.day))
    name, keep, done = [("companion's hunt finished", rows, True), ("without the two printed clocks", [r for r in rows if not r[0].startswith("2010")], False),
                        *[(f"without {d}", [r for r in rows if r[0] != d], False) for d in days]][k]
    g = m.Group(keep, finished=done)
    return name, g.cases, test(g, g.y)[0]


if __name__ == "__main__":
    est, p = test(T, T.y)
    print(f"real depths, wider search: pull {est:+.3f}")
    with m.mp.get_context("fork").Pool(8) as pool:
        for name, n, b in pool.map(variant, range(12), chunksize=1):
            print(f"  {name:32s} {n:3d} with a cue, pull {b:+.3f}")
        for b in 0, .1, .2, .3, .4:
            # the fitted drift belongs to b = 0; with a pull the drift is refitted so that the worlds stay like the real depths
            q = T.fit(T.y, b).x[:5]
            r = np.array(pool.map(planted, [(tuple(q), b, (5, int(b * 10), k)) for k in range(N)], chunksize=4))
            print(f"made-up pull {b:.1f}: mean estimate {r.mean():+.2f}, sd {r.std():.2f}, as low as the real one in {(r <= est).mean():.1%}")
        print("T-1369's control at this drift: pull | latest | next | next beats latest | range below zero | gap as large as the real one")
        for b in 0, .2, .4:
            q = T.fit(T.y, b).x[:5]
            r = np.array(pool.map(c.judged, [(q, b, (6, int(b * 10), k)) for k in range(N)], chunksize=4))
            print(f"  {b:.1f} | {r[:, 0].mean():+.2f} | {r[:, 1].mean():+.2f} | {(r[:, 1] > r[:, 0]).mean():.0%} | {r[:, 2].mean():.0%} | {r[:, 3].mean():.0%}")
