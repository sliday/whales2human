"""Added after the score: how safe is the claim that half the listeners stopping with their companion is unlikely?

SUPERSEDED by amended.py: its planted effects have fault 1 of amendment.md. Kept so that the first output can be repeated.

after.py clall.txt    planted effects against the slope seen, and how often the 95% range wrongly shuts out a real habit
"""
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import head_start as hs


def main():
    clicks = hs.read(sys.argv[1])
    near = {d: hs.Date(clicks, *v) for d, v in hs.NEAR.items()}
    rows, weight = {d: D.rows() for d, D in near.items()}, hs.weights(near)
    seen = hs.slope(rows, hs.lengths_of(near), weight)
    rng = np.random.default_rng(2528)
    print(f"slope seen {seen:+.3f}. 2,000 planted worlds a line")
    print("listeners that end 0 to 5 min after the companion   mean    sd   slope at or above the one seen   "
          f"95% range wholly above {hs.HALF}")
    for extend in (False, True):
        for share in (0, .25, .5, .75, 1):
            got, out = [], []
            for _ in range(2000):
                world = {d: [hs.deal(w, rng) for w in near[d].whales] for d in rows}
                world = hs.plant(near, rows, world, share, extend, rng)
                part = np.array([hs.moments(d, rows[d], world[d], weight) for d in rows])
                part = part[part[:, 1] > 0]
                got.append(part[:, 0].sum() / part[:, 1].sum())
                pick = part[rng.integers(0, len(part), (999, len(part)))].sum(1)
                out.append(np.quantile(pick[:, 0] / pick[:, 1], .025) > hs.HALF)
            got = np.array(got)
            print(f"  {'stop sooner or go on' if extend else 'stop sooner only    '} {share:4.0%}"
                  f"                         {got.mean():+.3f}  {got.std():.3f}   {np.mean(got >= seen):6.1%}"
                  f"                           {np.mean(out):6.1%}")


if __name__ == "__main__":
    main()
