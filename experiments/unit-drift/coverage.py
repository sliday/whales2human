"""Can association in year t be compared with timing in year t+1? Counts, and one development test.

    python -s -E coverage.py rsos211737_si_002.xlsx DominicaCodas.csv
Later years are read for their unit-date layout only; no gap from them is printed.
"""
import collections
import itertools
import sys

import numpy as np

import unit_drift as ud


def pairs(days, apart):
    """Unit pairs by calendar years in which both units have a usable date."""
    dates = collections.defaultdict(set)
    for u, d in days:
        dates[u, d[0]].add(d)
    out = {}
    for u, v in itertools.combinations(sorted({u for u, _ in days}), 2):
        years = []
        for y in sorted({d[0] for _, d in days}):
            a, b = dates[u, y], dates[v, y]
            if apart:
                a, b = a - b, b - a
            if a and b:
                years.append(y)
        if len(years) > 1:
            out[u + v] = years
    return out


def premise(days, runs=9999):
    """Do units differ within a year at all? Unit names shuffled over dates of the same year."""
    keys = list(days)
    x = np.array([days[k] for k in keys])
    year = np.array([k[1][0] for k in keys])
    unit = np.array([k[0] for k in keys])
    x = x - np.array([x[year == y].mean(0) for y in year])

    def within(names):
        cells = [(names == u) & (year == y) for u, y in set(zip(names, year))]
        inside = np.concatenate([x[c] - x[c].mean(0) for c in cells])
        return np.linalg.slogdet(inside.T @ inside)[1]

    rng, seen, hits = np.random.default_rng(1), within(unit), 1
    for _ in range(runs):
        shuffled = unit.copy()
        for y in set(year):
            shuffled[year == y] = rng.permutation(unit[year == y])
        hits += within(shuffled) <= seen + 1e-9
    return hits / (runs + 1)


def main():
    cents = ud.centroids(sys.argv[2])
    early, late = (ud.load(sys.argv[1], y, 0) for y in (ud.EARLY, ud.LATE))
    for kind in ("1+1+3", "5R1"):
        old, new = (ud.day_means(c, kind, cents) for c in (early, late))
        both = {**old, **new}
        per = collections.Counter((u, d[0]) for u, d in both)
        ones, twos = (collections.Counter(u for (u, _), n in per.items() if n >= k) for k in (1, 2))
        print(f"\n{kind}: dates per unit-year {ud.counts(both)}")
        print(f"{len(old)} early and {len(new)} late unit-dates")
        print("units with two or more usable years:", sorted(u for u in ones if ones[u] > 1),
              "| with two or more dates in each:", sorted(u for u in twos if twos[u] > 1))
        for apart in (False, True):
            p = pairs(both, apart)
            step = {k: [y for y in v if y + 1 in v] for k, v in p.items()}
            print("dates apart only:" if apart else "all dates:", len(p), "pairs with two common years", p)
            print("   year t and t+1 both usable:", {k: v for k, v in step.items() if v})
        print("units differ within a year, 2005-2010: p", premise(old))
        old, new = (ud.day_means(ud.join(c, ud.JOIN_DAYS), kind, cents) for c in (early, late))
        print(f"dates of a unit up to {ud.JOIN_DAYS} days apart joined: {len(old)} early and {len(new)} late encounters, "
              f"units differ within a year p {premise(old)}; late {ud.counts(new)}")


if __name__ == "__main__":
    main()
