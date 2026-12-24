"""All possible caller lists in the timing test. Column 0 is A, column 1 is B."""
import numpy as np


def limits(lag, ms=1, depths=None):
    """For each choice A, q must be at least lo. For B, q must be at most hi."""
    near = 20 / (1 - 15/1400)
    far = 0
    if depths is not None:
        if np.min(depths) < -5:
            raise ValueError('Incompatible with nonnegative depth within 5 m')
        far = np.maximum(0, np.abs(depths[:, 0] - depths[:, 1]) - 10 - near) / 1600
    gap = far - near/1400 - 2*ms/1000
    return -lag + gap, -lag - gap


def conflicts(t, lo, hi, ppm=50):
    """bad[i,j] forbids A at i with B at j. Only differences of B times matter."""
    bad = lo[:, None] > hi[None, :] + ppm*1e-6*np.abs(t[:, None]-t[None, :])
    np.fill_diagonal(bad, False)
    return bad


def choices(bad):
    """Extend every legal prefix with A, with B, or with both in separate rows."""
    rows = np.empty((1, 0), dtype=bool)
    for i in range(len(bad)):
        # A here forbids a previous B named by row i. B forbids a previous A.
        a = rows[~rows[:, bad[i, :i]].any(axis=1)]
        b = rows[rows[:, bad[:i, i]].all(axis=1)]
        rows = np.vstack((np.column_stack((a, np.zeros(len(a), bool))),
                          np.column_stack((b, np.ones(len(b), bool)))))
    return rows


def slope_limits(rows, t, lo, hi, ppm=50):
    """Post-plan check. Intersect allowable slopes of a line with free intercept."""
    lower = np.full(len(rows), -ppm*1e-6)
    upper = np.full(len(rows), ppm*1e-6)
    for i, j in zip(*np.triu_indices(len(t), 1)):
        dt = t[j]-t[i]
        assert dt > 0
        # A later at j, B earlier at i: r*dt >= lo[j]-hi[i]. Reverse for B later.
        need = ~rows[:, j] & rows[:, i]
        lower[need] = np.maximum(lower[need], (lo[j]-hi[i])/dt)
        need = rows[:, j] & ~rows[:, i]
        upper[need] = np.minimum(upper[need], (hi[j]-lo[i])/dt)
    return lower, upper


def constant_rate(rows, t, lo, hi, ppm=50):
    lower, upper = slope_limits(rows, t, lo, hi, ppm)
    return rows[lower <= upper]


def required_ppm(row, t, lo, hi):
    # Every pair consisting of one A, one B must pass. The largest
    # violation at zero drift divided by its time gap is the required rate.
    if row.all() or not row.any():
        return 0.
    diff = lo[~row, None] - hi[row]
    dt = abs(t[~row, None] - t[row])
    return max(0., (diff/dt).max()*1e6)


def savings(rows, errors):
    """Rows select which recipient's two errors count. Both errors always move together."""
    gains = errors[:, :, 0] - errors[:, :, 1]
    return (rows @ (gains[:, 1]-gains[:, 0]) + gains[:, 0].sum()) / len(gains)


def selected(row, errors):
    return errors[np.arange(len(row)), np.asarray(row, int)].mean(axis=0)


def pair_text(base, away):
    return f'{base:.6f} -> {away:.6f} (saving {base-away:+.6f})'


def report(label, row, errors):
    print(label, pair_text(*selected(row, errors)))


def best_row(rows, errors, values=None):
    # First witness in enumeration order for a tie. Its two absolute errors
    # may differ from another tie's, while their difference stays the same.
    if values is None:
        values = savings(rows, errors)
    return rows[np.argmax(values)]


def describe(name, rows, errors, original, witness=False):
    values = savings(rows, errors)
    flips = np.count_nonzero(rows != original, axis=1)
    good = values >= 2
    k = int(flips[good].min()) if good.any() else None
    print(f'{name}: {len(errors)} cases, {len(rows)} choices, {good.sum()} reach 2 m,'
          f' fewest changes {k}')
    for which, i in [('lowest', values.argmin()), ('highest', values.argmax())]:
        x = rows[i]
        base, away = selected(x, errors)
        assert abs((base-away)-values[i]) < 1e-8
        names = ''.join('ab'[int(j)] for j in x) if witness else ''
        print(' ', which, pair_text(base, away) + (' '+names if witness else ''))
    if witness:
        for k in np.unique(flips):
            use = flips == k
            print('  changes, choices, successes, best', k, sum(use), sum(good & use),
                  pair_text(*selected(best_row(rows[use], errors, values[use]), errors)))
