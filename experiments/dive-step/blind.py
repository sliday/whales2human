"""After the score: is a whale missed more often when another leaves the surface at the same moment? Then chance would be set too high.

    python3 blind.py tracks.pkl WORK blind.csv

Real whales on their way down are laid into files of other days at the second at which they were heard, turned to a new bearing. Moments within 3 minutes are compared with 3 to 20."""
import sys
from multiprocessing import Pool

import numpy as np

import plant as P
import step as S

MANY = 4000


def one(a):
    """Is the guest found as a whale on its way down, and is the host still?"""
    host, guest, turn = a
    h, g = P.G["all"][host][2], P.G["all"][guest][2]
    return P.one((host, guest, g[0] - h[0], turn))


if __name__ == "__main__":
    P.start(*sys.argv[1:3])
    A, rng, jobs = P.G["all"], np.random.default_rng(3), []
    while len(jobs) < MANY:
        h, g = rng.integers(len(A), size=2)
        x, y = A[h][2], A[g][2]
        if A[h][0].split(".")[1][:8] != A[g][0].split(".")[1][:8] and min(x[9], y[9]) - max(x[8], y[8]) >= S.OVER and abs(x[0] - y[0]) < 60 * S.FAR:
            jobs.append((h, g, rng.uniform(30, 330)))
    with Pool(4, P.start, sys.argv[1:3]) as p:
        r = np.array(p.map(one, jobs, chunksize=10))
    lag = np.array([(A[g][2][0] - A[h][2][0]) / 60 for h, g, _ in jobs])
    with open(sys.argv[3], "w") as f:
        f.write("behind_min,off_s,host,guest\n" + "".join(f"{a:.2f},{b:.1f},{h},{g}\n" for a, b, (h, g, _) in zip(lag, r, jobs)))
    ok, l = np.isfinite(r), abs(lag)
    for a, b in ((0, 0.5), (0.5, 1), (1, 2), (2, 3), (3, 5), (5, 8), (8, 20), (0, 3), (3, 20)):
        m = (l >= a) & (l < b)
        print(f"  {a:4.1f} to {b:4.1f} min apart: {m.sum():5d} laid in, {ok[m].mean():.0%} found")
