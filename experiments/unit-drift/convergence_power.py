"""Could the open tables show that units which associate grow more alike in timing?

    python -s -E convergence_power.py rsos211737_si_002.xlsx DominicaCodas.csv association.csv [JOIN_DAYS]
Simulated codas only. Sizes come from 2005-2010. Later years supply only their layout of units and encounters.
Dates of one unit up to JOIN_DAYS apart (3 unless given) are one encounter. With 0 every date counts, as first published.
Score: association of a pair in 2005-2012 times the change of its distance from 2005-2010 to 2014-2019,
summed over pairs. Gaps are scaled by their day-to-day spread, and the squared distance that noise alone adds is
taken off. Chance: units renamed. "Closed" is the share of its gap that the closest pair loses: at 1 the two
units end with the same rhythm, and pairs with a lower index lose less. The form of the score was picked from five on simulated codas: in six settings it found
most, or within .08 of the most.
"""
import collections
import csv
import itertools
import sys

import numpy as np

import power as pw
import unit_drift as ud

RUNS, RENAMED = 1000, 999


def association(path):
    """Mean yearly index over 2005-2012, years with both units seen."""
    got = collections.defaultdict(list)
    with open(path) as f:
        for r in csv.DictReader(f):
            if int(r["year"]) <= 2012:
                index = 2 * int(r["days_together"]) / (int(r["days_1"]) + int(r["days_2"]))
                got[frozenset((r["unit_1"], r["unit_2"]))].append(index)
    return {k: np.mean(v) for k, v in got.items()}


def matrix(units, assoc):
    return np.array([[assoc.get(frozenset((u, v)), 0) if u != v else 0 for v in units] for u in units])


def found(rng, layouts, units, a, day, unit, mult, closed):
    """Share of runs with p <= .05. layouts: the early and the late (unit, encounter) lists."""
    names = sorted({u for layout in layouts for u, _ in layout})
    here = [names.index(u) for u in units]
    whole = np.zeros((len(names), len(names)))
    whole[np.ix_(here, here)] = a
    fit = [pw.weights({k: 0 for k in layout}, units) for layout in layouts]
    sees = [np.array([[u == n for n in names] for u, _ in layout], float) for layout in layouts]
    vals, vecs = np.linalg.eigh(day)
    noise, white = vecs * np.sqrt(vals), vecs / np.sqrt(vals)
    vals, vecs = np.linalg.eigh(unit)
    size = mult * vecs * np.sqrt(vals.clip(0))
    i, j = np.triu_indices(len(units), 1)
    blur = [4 * ((f[i] - f[j]) ** 2).sum(1) for f in fit]  # squared distance that noise alone adds
    orders = np.array(list(itertools.permutations(range(len(units))))) if len(units) < 7 else \
        np.array([range(len(units)), *(rng.permutation(len(units)) for _ in range(RENAMED))])
    renamed = a[orders[:, i], orders[:, j]]
    move = np.eye(len(names)) + whole / whole.max()
    move = (1 - closed) * np.eye(len(names)) + closed * move / move.sum(1, keepdims=True)
    hits = 0
    for _ in range(RUNS):
        old = rng.standard_normal((len(names), 4)) @ size.T
        far = []
        for f, s, true, extra in zip(fit, sees, (old, move @ old), blur):
            x = f @ (s @ true + rng.standard_normal((len(s), 4)) @ noise.T) @ white
            far.append(np.sqrt(np.maximum(((x[i] - x[j]) ** 2).sum(1) - extra, 0)))
        null = renamed @ (far[1] - far[0])
        hits += (null <= null[0] + 1e-9).mean() <= .05
    return hits / RUNS


def main():
    assoc, cents = association(sys.argv[3]), ud.centroids(sys.argv[2])
    join = [int(d) for d in sys.argv[4:]]
    word = "dates" if join == [0] else "encounters"
    codas = [ud.load(sys.argv[1], y, *join) for y in (ud.EARLY, ud.LATE)]
    for kind in ("1+1+3", "5R1"):
        days = [pw.linked(ud.day_means(c, kind, cents)) for c in codas]
        day, unit = pw.spread(days[0])
        units = sorted({u for u, _ in days[0]} & {u for u, _ in days[1]})
        a = matrix(units, assoc)
        near = {units[i] + units[j]: round(float(a[i, j]), 2) for i, j in zip(*np.triu_indices(len(units), 1)) if a[i, j]}
        print(f"{kind}: units {''.join(units)}, mean index 2005-2012 above zero {near}")
        for mult in (1, 2, 3):
            got = [found(np.random.default_rng(1), days, units, a, day, unit, mult, c) for c in (0, .5, 1)]
            print(f"  {word} as they are, differences x{mult}: found {got[0]:.2f} if none closed, "
                  f"{got[1]:.2f} if half, {got[2]:.2f} if all", flush=True)
        even = [np.eye(4) * np.trace(c) / 4 for c in (day, unit)]
        for n in (len(units), 8, 12, 16):
            us = units if n == len(units) else [f"u{k:02}" for k in range(n)]
            m = a if n == len(units) else matrix(us, {frozenset(us[k:k + 2]): .6 for k in range(0, n, 2)})
            label = "the same units" if n == len(units) else f"{n} units in {n // 2} pairs of index .6"
            for k in (5, 10, 20, 40):
                plan = [[(u, (y, d)) for u in us for d in range(k)] for y in (0, 1)]
                got = [found(np.random.default_rng(1), plan, us, m, day, unit, 1, c) for c in (0, .5, 1)]
                print(f"  {label}, {k} {word} each in both periods: found {got[0]:.2f} if none closed, "
                      f"{got[1]:.2f} if half, {got[2]:.2f} if all", flush=True)
                if n > len(units):
                    got = [found(np.random.default_rng(1), plan, us, m, *even, 1, c) for c in (0, .5, 1)]
                    print(f"    the same spreads, even over the four gaps: {got[0]:.2f}, {got[1]:.2f}, {got[2]:.2f}",
                          flush=True)


if __name__ == "__main__":
    main()
