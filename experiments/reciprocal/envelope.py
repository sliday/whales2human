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


def at_centers(x, drifts, wide):
    """Solve at fixed drifts. Propagate depth floors to every observation before excluding offsets."""
    t, d, z = x.T
    dt = np.abs(t[:, None]-t)
    a = d-drifts[:, None]*t
    lo = np.full(len(drifts), -float(wide))
    hi = -lo
    i, j = np.triu_indices(len(t), 1)
    w = (10*dt[i, j]+60)/1500
    relevant = np.abs(d[i]-d[j])+wide*50e-6*dt[i, j] > w
    for u, v, limit in zip(i[relevant], j[relevant], w[relevant]):
        force = abs(a[:, u]-a[:, v]) > limit
        total = a[force, u]+a[force, v]
        lo[force] = np.maximum(lo[force], (total-limit)/2)
        hi[force] = np.minimum(hi[force], (total+limit)/2)
    radius = ((z-10*dt).max(1)-30)/1500
    use = radius > 0
    s, e = a[:, use]-radius[use], a[:, use]+radius[use]
    low = leftmost(s, e, lo, 0)
    high = -leftmost(-e, -s, -hi, 0)
    ok = low <= high
    low, high, p = low[ok], high[ok], drifts[ok]
    delta = np.minimum(1e-9, (high-low)/2)
    offsets = np.r_[low+delta, high-delta]
    return np.column_stack((offsets, np.tile(p, 2)))


def witnesses(x, y, labels, groups, fit, signed, wide=1, drop=False):
    """One clock can defeat a sign guarantee. Its lag need not explain other label disagreements."""
    p = np.arange(-500*wide, 500*wide+1)*1e-7
    worst = np.full(len(y), np.inf)
    seen, examples = {}, {}
    common = (0, None)
    for k in range(-1, len(x)) if drop else [-1]:
        retain = np.arange(len(x)) != k
        for ix in [np.arange(len(y)), *groups]:
            full = len(ix) == len(y)
            keep = retain if full else retain & ((x[:, 0] < y[ix[0], 0]-600) | (x[:, 0] > y[ix[-1], 0]+600))
            if k >= 0 and not full and y[ix[0], 0]-600 <= x[k, 0] <= y[ix[-1], 0]+600:
                continue
            key = keep.tobytes()
            if key not in seen:
                candidates = at_centers(x[keep], p, wide)
                valid = fit(x[keep], 30, 10, candidates)
                if not len(valid):
                    raise ValueError("no witnesses")
                seen[key] = valid
            clocks = seen[key]
            margin = signed(y[ix], clocks)*labels[ix, None]/1500
            if full:
                n = (margin < -.02).sum(0)
                if n.max() > common[0]:
                    common = (int(n.max()), (k+1, *clocks[n.argmax()].tolist()))
                continue
            for i, row in zip(ix, margin):
                if labels[i] and row.min() < worst[i]:
                    worst[i] = row.min()
                    if worst[i] <= .02:
                        examples[i] = (k+1, *clocks[row.argmin()].tolist())
    print("witness", wide, drop, "without an adverse witness", sum((worst > .02) & (labels != 0)),
          "reverse", sum(worst < -.02), "common", common)
    for i in np.flatnonzero(worst <= .02):
        print("adverse", i+1, *examples[i], "signed ms", round(1000*worst[i], 4))


def audit(x, y, labels, groups):
    for index, offset, drift in [(41, -0.3363, -26.70), (43, -0.3672, -7.79)]:
        def ranges(data, offset=offset, drift=drift):
            return 1500*(data[:, 1]-offset-data[:, 0]*drift*1e-6)
        dist = abs(ranges(x))
        gap = abs(x[:, None, 0]-x[:, 0])
        slack = dist+30+10*gap-np.maximum(x[:, 2], dist-30)[:, None]
        if slack.min() < 0:
            raise ValueError("infeasible witness")
        print("example", index, "label", labels[index-1], "min slack m", slack.min(),
              "signed m", ranges(y)[index-1])

    # Union of outer bounds: drop any one retained short stretch, then refit.
    result = []
    for ix in groups:
        rows = x[(x[:, 0] < y[ix[0], 0]-600) | (x[:, 0] > y[ix[-1], 0]+600)]
        bounds = [cover(np.delete(rows, i, 0), y[ix], speed=10) for i in range(len(rows))]
        lower = np.min([b[0] for b in bounds], axis=0)
        upper = np.max([b[1] for b in bounds], axis=0)
        votes = np.where(lower > .02, 1, np.where(upper < -.02, -1, 0))
        result.extend("-" if not lab else "?" if not v else "+" if lab == v else "x"
                      for lab, v in zip(labels[ix], votes))
    print("joint with one removal", "".join(result), result.count("+"), result.count("x"))
