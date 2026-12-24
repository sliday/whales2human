"""How often would the test of reach.py see that closer whales are more alike?    python3 reach_plants.py whales.csv [whales.csv ...]

Asked in review: reach-planted.txt shows one planted run, and it was a lucky one. Here are 200. Every run shuffles the values among the whales of
the season and gives a shared part of 40% back to whales within 1.5 km of each other only, as `reach.py --plant` does. Seen: the 97.5% interval of
near less far lies above 0. The same with nothing planted shows how often chance alone does it."""
import sys

import numpy as np

from reach import FAR, NEAR, distance, interval, pairs, products, read

RUNS = 200

for path in sys.argv[1:]:
    D = read(path)
    D["index"] = np.unique(D["day"], return_inverse=True)[1]
    ok, _ = pairs(D, False)
    d, n = distance(D), np.arange(len(D["index"]))
    same = D["file"][:, None] == D["file"]
    together, near = ok & same & (n[:, None] > n), same & (d < NEAR)
    first = np.array([np.flatnonzero(m)[0] if m.any() else i for i, m in enumerate(near)])
    truth = {q: D["y"][q].copy() for q in (0, 3)}
    print(path)
    for q, name in ((0, "course"), (3, "pace")):
        for part in (0.0, 0.4):
            out = []
            for run in range(RUNS):
                rng = np.random.default_rng([q, run])
                y = truth[q].copy()
                g = np.isfinite(y)
                y[g] = rng.permutation(y[g]) * (1 if q else rng.choice((-1, 1), g.sum()))
                s = np.where(g, rng.normal(size=len(y)), np.nan)
                lead = np.where(np.isfinite(s[first]), s[first], s)
                D["y"][q][:] = np.where(g, np.sqrt(1 - part) * y + np.sqrt(part) * lead, np.nan)
                out.append(interval([products(D, together & m, q) for m in (near, d >= FAR)], 97.5, 2000)[2])
            D["y"][q][:] = truth[q]
            v = np.array(out)
            print(f"  {name:6s} shared by close whales {part:.0%}: near less far {v[:, 0].mean():+.2f} on average, 90% of runs {np.percentile(v[:, 0], 5):+.2f} to "
                  f"{np.percentile(v[:, 0], 95):+.2f}, seen in {np.mean(v[:, 1] > 0):.0%}, the wrong way in {np.mean(v[:, 2] < 0):.1%} of {RUNS} runs")
