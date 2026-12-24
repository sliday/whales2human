"""How large must unit differences be for 2014-2019 to show that they persisted?

    python -s -E power.py rsos211737_si_002.xlsx DominicaCodas.csv [JOIN_DAYS]
Sizes come from 2005-2010. Later years supply only their layout of units and encounters.
Dates of one unit up to JOIN_DAYS apart (3 unless given) are one encounter. With 0 every date counts, as first published.
Gaps are divided by their day-to-day spread, the best of the settings tried.
"""
import itertools
import sys

import numpy as np

import unit_drift as ud

RUNS = 1000


def spread(days):
    """Day-to-day covariance inside unit-years, and unit covariance after year shifts."""
    y = np.array(list(days.values()))
    cells = [(u, d[0]) for u, d in days]
    within = np.concatenate([y[[c == k for c in cells]] - y[[c == k for c in cells]].mean(0) for k in sorted(set(cells))])
    day = within.T @ within / (len(y) - len(set(cells)))
    units, years = sorted({c[0] for c in cells}), sorted({c[1] for c in cells})
    uy = np.array([[c[0] == u for u in units] for c in cells], float)
    yy = np.array([[c[1] == t for t in years] for c in cells], float)
    hat = lambda x: x @ np.linalg.pinv(x)
    extra = hat(np.hstack([yy, uy])) - hat(yy)
    unit = (y.T @ extra @ y - np.trace(extra) * day) / np.trace(uy.T @ extra @ uy)
    vals, vecs = np.linalg.eigh(unit)
    return day, vecs @ np.diag(vals.clip(0)) @ vecs.T


def linked(days):
    group = ud.linked(days)
    return {k: v for k, v in days.items() if k[0] in group}


def weights(days, units):
    """Matrix that turns date means into unit profiles, free of shifts shared by a year."""
    names, years = sorted({u for u, _ in days}), sorted({d[0] for _, d in days})
    x = np.zeros((len(days), len(names) + len(years)))
    for i, (u, d) in enumerate(days):
        x[i, names.index(u)] = x[i, len(names) + years.index(d[0])] = 1
    m = np.linalg.pinv(x)[[names.index(u) for u in units]]
    return m - m.mean(0)


def power(rng, early, late, day, unit, mult, kept):
    """Share of runs in which exact renaming of the units gives p <= .05."""
    units = sorted({u for u, _ in early} & {u for u, _ in late})
    names = sorted({u for u, _ in early} | {u for u, _ in late})
    fit = [weights(d, units) for d in (early, late)]
    sees = [np.array([[u == n for n in names] for u, _ in d], float) for d in (early, late)]
    vals, vecs = np.linalg.eigh(day)
    noise, white = vecs * np.sqrt(vals), vecs / np.sqrt(vals)
    vals, vecs = np.linalg.eigh(unit)
    size = mult * vecs * np.sqrt(vals.clip(0))
    names_ = [list(p) for p in itertools.permutations(range(len(units)))]
    hits = 0
    for _ in range(RUNS):
        old = rng.standard_normal((len(names), 4)) @ size.T
        new = old if kept else rng.standard_normal((len(names), 4)) @ size.T
        a, b = (f @ (s @ e + rng.standard_normal((len(s), 4)) @ noise.T) @ white
                for f, s, e in zip(fit, sees, (old, new)))
        grid = a @ b.T
        null = np.array([grid[p, range(len(units))].sum() for p in names_])
        hits += (null >= np.trace(grid) - 1e-9).mean() <= .05
    return "".join(units), hits / RUNS


def main():
    rng = np.random.default_rng(1)
    cents = ud.centroids(sys.argv[2])
    join = [int(d) for d in sys.argv[3:]]
    codas = [ud.load(sys.argv[1], y, *join) for y in (ud.EARLY, ud.LATE)]
    for kind in ("1+1+3", "5R1"):
        early, late = (linked(ud.day_means(c, kind, cents)) for c in codas)
        day, unit = spread(early)
        print(f"{kind}: day-to-day SD {np.trace(day) ** .5:.1f} ms, unit SD {np.trace(unit) ** .5:.1f} ms (four gaps together)")
        for mult in (1, 1.5, 2, 2.5, 3):
            units, kept = power(rng, early, late, day, unit, mult, True)
            _, lost = power(rng, early, late, day, unit, mult, False)
            print(f"  units {units}, differences x{mult}: found {kept:.2f} if kept, {lost:.2f} if replaced", flush=True)


if __name__ == "__main__":
    main()
