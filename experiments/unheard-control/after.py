"""After the score: the planned test again with a wider search, and what it could see at the drift found in the real depths.

    python3 after.py hunts.csv [worlds]

score.py starts its search at two points and stopped on the lower of two nearly equal peaks (profile.py). Here the free fit also
starts from a short shared drift with a pull of 0.35, for the real depths and for every made-up world alike."""
import sys

import numpy as np

import model as m

g = m.gulf(sys.argv[1], m.MARCH)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 120


def test(y):
    s = y.std()
    lo, hi = np.log([s / 100, .5, s / 100, .5, s / 20]), np.log([s * 3, 96, s * 3, 96, s * 3])
    none = g.fit(y, 0)
    ends = []
    for x in (np.r_[none.x[:5], 0], np.r_[np.log([s * .6, .6, s * .6, 1.4, s * .35]), .35]):
        ends.append(m.minimize(lambda v: g.nll(v[:5], v[5], y), np.r_[np.clip(x[:5], lo + 1e-3, hi - 1e-3), x[5]],
                               method="L-BFGS-B", bounds=[*zip(lo, hi), (-.95, .95)]))
    free = min(ends, key=lambda r: r.fun)
    return free.x[5], np.sign(free.x[5]) * np.sqrt(max(0, 2 * (none.fun - free.fun))), none.x


def one(job):
    p, b, seed = job
    return test(g.made(np.array(p), b, np.random.default_rng(seed)))[:2]


if __name__ == "__main__":
    est, root, p = test(g.y)
    pulls = 0, .2, .4
    with m.mp.get_context("fork").Pool(8) as pool:
        r = np.array(pool.map(one, [(tuple(p), b, (4, int(b * 10), k)) for b in pulls for k in range(N)], chunksize=2)).reshape(3, N, 2)
    line = np.quantile(r[0, :, 1], .95)
    print(f"real depths: pull {est:+.3f}, root {root:+.2f}, p {(1 + (r[0, :, 1] >= root).sum()) / (1 + N):.3f} ({N} worlds without listening)")
    print(f"drift and noise of the real depths, 5% line of the root at {line:.2f}")
    for b, x in zip(pulls, r):
        print(f"  pull {b:.1f}: mean estimate {x[:, 0].mean():+.2f}, sd {x[:, 0].std():.2f}, says yes {(x[:, 1] > line).mean():.0%}")
