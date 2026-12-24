"""Recount with a separate candidate search and score. Shared sensor reader."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from statistics import median
from run import main, match, metric


def verify(a, centres):
    def peak(i):
        def squared(n):
            v = a[n]-a[n-1]
            return v @ v
        current = max(squared(i+k) for k in (-1, 0, 1))
        return all(current > squared(i+k) for k in (-11, -10, -9, 9, 10, 11))
    return np.array([[peak(c), peak(c-30)] for c in centres], dtype=int).reshape(-1, 2)


def audit(tag, times, valid, p, series):
    t = sorted(set(float(x) for x in times if np.isfinite(x)))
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
        idx = int(np.floor(10*at))
        if not (valid(t[i-3]-correction, t[i+4]-correction)
                and valid((idx-42)*.1, (idx+11)*.1)):
            continue
        if any(not np.isfinite(x[idx-42:idx+12]).all() for x in series) or not np.isfinite(p[idx]):
            continue
        if width > 1.5:
            doubles.append((at, period, idx))
        else:
            pool[at] = (period, idx)
    out = []
    for centre, h, idx in doubles:
        candidates = [(abs(time-centre), time) for time, (tempo, pos) in pool.items()
                      if 10 <= abs(time-centre) <= 180 and abs(tempo-h) <= .05
                      and abs(p[pos]-p[idx]) <= 25]
        if not candidates:
            continue
        _, near = min(candidates)
        _, other = pool.pop(near)
        out.extend([idx, other])
    indices = match(tag, times, valid, p, series)
    np.testing.assert_array_equal(out, indices)
    return out


def compare(a, indices):
    result = verify(a, indices)
    np.testing.assert_array_equal(result, metric(a, indices))
    return result


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), audit, compare)
    print("Pair indices and every peak agree.")
