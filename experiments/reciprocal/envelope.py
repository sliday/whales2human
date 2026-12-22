"""Outer bounds on continuous clocks after the grid analysis."""
import numpy as np


def leftmost(starts, ends, lower, k):
    """First point at or above lower covered by at most k open intervals per row."""
    if k >= starts.shape[1]:
        return lower
    at_lower = ((starts < lower[:, None]) & (lower[:, None] < ends)).sum(1)
    # After j ends at most j+k starts may be strictly to the left.
    # At coincident ends, the last such j accounts for every tied end.
    s, t = np.sort(starts, axis=1), np.sort(ends, axis=1)
    possible = t >= lower[:, None]
    possible[:, :t.shape[1]-k-1] &= t[:, :t.shape[1]-k-1] <= s[:, k+1:]
    return np.where(at_lower <= k, lower, np.where(possible, t, np.inf).min(1))


def cover(x, y, speed=None, k=0, wide=1, c=1500, e=30):
    """Bound signed test delays in seconds. Widen every constraint within each drift strip."""
    if speed is not None and k:
        raise ValueError("speed constraints require uncontaminated data")
    h = 0.05e-6
    p = np.arange(-500*wide, 500*wide+1)[:, None]*1e-7
    t, d, z = x.T
    radius = (z-e)/c-h*abs(t)-1e-9
    a = d-p*t
    active = radius > 0
    start, end = (arr[:, active] for arr in (a-radius, a+radius))
    low = np.full(len(p), -float(wide))
    high = -low
    if speed is not None:
        for i, j in zip(*np.triu_indices(len(t), 1)):
            dt = abs(t[i]-t[j])
            w = (speed*dt + 2*e)/c+1e-9
            if abs(d[i]-d[j]) + wide*50e-6*dt <= w:
                continue
            force = abs(a[:, i]-a[:, j]) > w+h*dt
            mid = (a[force, i]+a[force, j])/2
            width = (w+h*abs(t[i]+t[j]))/2
            low[force] = np.maximum(low[force], mid-width)
            high[force] = np.minimum(high[force], mid+width)
    lo = leftmost(start, end, low, k)
    hi = -leftmost(-end, -start, -high, k)
    keep = lo <= hi
    if not keep.any():
        raise ValueError("no feasible strip")
    center = y[:, 1]-p[keep]*y[:, 0]
    pad = h*abs(y[:, 0])+1e-9
    return (center-hi[keep, None]).min(0)-pad, (center-lo[keep, None]).max(0)+pad


def checks(x, y, labels, groups):
    for speed, k, wide in [(None, k, 1) for k in range(4)] + [(10, 0, 1), (10, 0, 2)]:
        result = []
        for ix in groups:
            train = x[(x[:, 0] < y[ix[0], 0]-600) | (x[:, 0] > y[ix[-1], 0]+600)]
            lower, upper = cover(train, y[ix], speed, k, wide)
            votes = np.where(lower > .02, 1, np.where(upper < -.02, -1, 0))
            result.extend("-" if not lab else "?" if not v else "+" if lab == v else "x"
                          for lab, v in zip(labels[ix], votes))
        print("continuous", speed, k, wide, "".join(result), result.count("+"), result.count("x"))
