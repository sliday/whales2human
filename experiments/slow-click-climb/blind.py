"""What was looked at on the 2019 pages before the plan: names, axes, depth, sound sessions and the legend. No call is printed or counted.

python3 -I blind.py HERE FOLDER_WITH_SVG"""
import sys

sys.path.insert(0, sys.argv[1])
import numpy as np
from plots import read, shapes
from rule import DEEP, dives, seconds
from test import PAGES

if __name__ == "__main__":
    print("page, tag, first and last hour, dives to 100 m, of these with a gap of over a minute, sound sessions, green shapes in the legend")
    for w, n in PAGES.items():
        path = f"{sys.argv[2]}/{n}.svg"
        p = read(path)
        t, z, k, hole = seconds(p)
        D = [(a, b) for a, b in dives(z) if z[a:b].max() >= DEEP]
        S = shapes(open(path).read())
        right = max(q[0, 0] for f, s, w_, c, q in S if s == "axis" and len(q) == 2 and abs(q[0, 0] - q[1, 0]) < 1e-3 and 60 < abs(q[0, 1] - q[1, 1]) < 80)
        legend = [(c, q) for f, s, w_, c, q in S if f == "green" and q[:, 0].min() > right + 3 and 380 < q[:, 1].min() < 556]
        print(n, w, f"{t[0] / 3600:.2f} {t[-1] / 3600:.2f}", len(D), sum(hole[a:b].any() for a, b in D), len(p["sonar"]) / 2,
              [(c, *np.ptp(q, axis=0).round(1).tolist()) for c, q in legend])
