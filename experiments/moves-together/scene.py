"""Does the forecast of review.py tell whales of one recording apart, or only recordings? Asked by @lwroo in review of #2097.    python3 scene.py

Every whale of a recording gets the mean of the forecasts of its recording. If that is as good, the gain lies between recordings.
Course is left out: its forecast is turned to the line of sight of each whale."""
import numpy as np

from review import M, foretold, pairs, read

dev, test = read("development-whales.csv"), read("test-whales.csv")
rng = np.random.default_rng(0)
for other in (False, True):
    print("whales that are too far away to be the same one" if other else "all partners")
    for q in (1, 2, 3):
        got = []
        for D in (dev, test):
            ok, gap = pairs(D, other)
            got.append((D, *foretold(D, ok & (gap >= .2) & (gap <= 1.5), q)))
        _, _, f, y = got[0]
        w = (f * y).sum() / (f * f).sum()
        D, n, f, y = got[1]
        f = w * f
        scene = np.unique(D["file"][n], return_inverse=True)[1]
        size = np.bincount(scene)
        mean = lambda v: (np.bincount(scene, v) / size)[scene]
        day = np.unique(D["day"][n], return_inverse=True)[1]
        a, b, c = (np.bincount(day, v) for v in (y ** 2, (y - f) ** 2, (y - mean(f)) ** 2))
        k = rng.integers(len(a), size=(10000, len(a)))
        lo, hi = np.percentile((c[k].sum(1) - b[k].sum(1)) / a[k].sum(1), [2.5, 97.5])
        inside = ((f - mean(f)) * (y - mean(y))).sum()
        print(f"  {M[q]:15s} own forecast {b.sum() / a.sum() - 1:+.1%}, one for the recording {c.sum() / a.sum() - 1:+.1%}, difference {(c.sum() - b.sum()) / a.sum():+.1%} ({lo:+.1%} to {hi:+.1%})"
              f"   inside a recording {'agree' if inside > 0 else 'disagree'}   {len(n)} whales, {len(size)} recordings")
