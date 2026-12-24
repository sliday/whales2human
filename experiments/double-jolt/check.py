"""Recount with a separate candidate search and score. Shared sensor reader."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from statistics import median
from run import marks, panel, show


def verify(a, centres):
    def peak(i):
        def squared(n):
            v = a[n]-a[n-1]
            return v @ v
        current = max(squared(i+k) for k in (-1, 0, 1))
        return all(current > squared(i+k) for k in (-11, -10, -9, 9, 10, 11))
    return np.array([[peak(c), peak(c-30)] for c in centres], dtype=int).reshape(-1, 2)


def main(root, compute):
    # Share input readers and attachment bounds. Rebuild intervals, matching and scores.
    tables = marks(root)
    rows = []
    for tag, valid, (p, a) in panel(root, ["p", "A"]):
        t = sorted(set(time for time, _ in tables[tag]))
        doubles, pool = [], {}
        for i in range(3, len(t)-4):
            h = [t[k+1]-t[k] for k in range(i-3, i+4) if k != i]
            period = median(h)
            if not .4 <= period <= 1 or max(abs(x-period) for x in h) > period/10:
                continue
            width = (t[i+1]-t[i])/period
            if not (1.9 <= width <= 2.1 or .95 <= width <= 1.05):
                continue
            if tag == "091a" and t[i-3] <= 6432 <= t[i+4]:
                continue
            correction = 11.23 if tag == "091a" and t[i-3] > 6432 else 0.
            at = .5*(t[i]+t[i+1])-correction
            idx = int(10*at)
            if not (valid(t[i-3]-correction, t[i+4]-correction)
                    and valid((idx-42)*.1, (idx+11)*.1)):
                continue
            if not np.isfinite(a[idx-42:idx+12]).all() or not np.isfinite(p[idx]):
                continue
            if width > 1.5:
                doubles.append((at, period, idx))
            else:
                pool[at] = (period, idx)
        n = len(rows)
        for centre, h, idx in doubles:
            candidates = [(abs(time-centre), time) for time, (tempo, pos) in pool.items()
                          if 10 <= abs(time-centre) <= 180 and abs(tempo-h) <= .05
                          and abs(p[pos]-p[idx]) <= 25]
            if not candidates:
                continue
            _, near = min(candidates)
            _, other = pool.pop(near)
            (x, y), (u, v) = compute(a, [idx, other])
            rows.append((tag, [x, u, x-u, y, v, y-v]))
        print(tag, "doubles normal matched", len(doubles), len(pool)+len(rows)-n, len(rows)-n)
    print("double normal diff earlier_double earlier_normal earlier_diff")
    print("totals", np.sum([x for _, x in rows], axis=0))
    show(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]), verify)
