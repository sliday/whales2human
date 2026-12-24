"""Can the single T-2126 candidate identify which tag led? See depth-audit.md."""

import sys
from itertools import combinations, product
from math import ceil
from pathlib import Path
from statistics import median

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
import depth_check as d
import movement as m
import score as s

DAY = "2003-09-10"
NOMINAL = m.NEW[DAY]
A, B, C = NOMINAL
U = s.SEC


def limits(tracks):
    # Pairs ab, ac and bc. Corrections to their clock differences are x, y and y-x.
    decision = tracks[C].opens[1].start / U + 180 + NOMINAL[C]
    data = []
    end = {}
    for p, q in combinations(NOMINAL, 2):
        left, right = tracks[p], tracks[q]
        starts = d.supporting(left, right)
        marks = sorted({(left.t[i + k], right.t[j + k]) for i, j in starts for k in range(6)})
        lag = np.array([(v - u) / U for u, v in marks]) + NOMINAL[q] - NOMINAL[p]
        travel = np.array([abs(left.z[u] - right.z[v]) / 1600 for u, v in marks])
        peak = median((left.t[i] - right.t[j]) / U for i, j in starts)
        last = max(max(u / U + NOMINAL[p], v / U + NOMINAL[q]) for u, v in marks)
        if p == A:
            end[q] = last
        print(
            p[-1] + q[-1],
            "starts marks peak before decision",
            len(starts),
            len(marks),
            round(peak, 2),
            last <= decision,
        )
        if (p, q) == (B, C):
            pair_lag = lag + 1780.98 - (NOMINAL[C] - NOMINAL[B])
            print(
                "b/c direct peak, greatest missed minimum in each direction (ms)",
                *(round(1000 * max(0, max(travel - sign * pair_lag)), 3) for sign in [1, -1]),
            )
        data.append((lag, travel))
    issues = m.combine(tracks, m.screen(tracks, {DAY: NOMINAL}))
    early = 0
    for (tag, j), pred in issues.items():
        needed = {tag, *(f.a for f in pred.legs)} - {A}
        cut = tracks[tag].opens[j].start / U + NOMINAL[tag] + 180
        early += cut < max(end[t] for t in needed)
    print("Mediterranean decisions before a required anchor ended", early, "of", len(issues))
    return data


def example(data, signs):
    # Intersect three intervals with a box, in seconds.
    ranges = []
    for (lag, travel), sign in zip(data, signs):
        lo, hi = max(travel - sign * lag), min(1 - sign * lag)
        ranges.append((lo, hi) if sign == 1 else (-hi, -lo))
    (a, b), (c, d0), (e, f) = ranges
    for ms in range(1001):
        radius = ms / 1000
        l1, h1 = max(-radius, a), min(radius, b)
        l2, h2 = max(-radius, c), min(radius, d0)
        low, high = max(e, l2 - h1), min(f, h2 - l1)
        if l1 <= h1 and l2 <= h2 and low <= high:
            diff = (low + high) / 2
            x = (max(l1, l2 - diff) + min(h1, h2 - diff)) / 2
            return ms, x, x + diff
    return None


def continuous(data, signs):
    # Direct constraint per mark. Variables x, y and max absolute correction.
    lhs = [[1, 0, -1], [-1, 0, -1], [0, 1, -1], [0, -1, -1]]
    rhs = [0.0] * 4
    for (lag, travel), sign, (a, b) in zip(data, signs, [(1, 0), (0, 1), (-1, 1)]):
        for t, z in zip(lag, travel):
            lhs.extend([[-a * sign, -b * sign, 0], [a * sign, b * sign, 0]])
            rhs.extend([sign * t - z, 1 - sign * t])
    result = linprog([0, 0, 1], A_ub=lhs, b_ub=rhs, bounds=[(-1, 1), (-1, 1), (0, 1)])
    if result.status == 2:
        return None
    if not result.success:
        raise ValueError(result.message)
    return result.fun * 1000


def reissue(tracks, x, y):
    group = {DAY: {A: 0, B: NOMINAL[B] + x, C: NOMINAL[C] + y}}

    def assignments(pred):
        return {(p.b, p.j): [(f.a, f.i, f.history) for f in p.legs] for p in pred.values()}

    orig = assignments(m.combine(tracks, m.screen(tracks, {DAY: NOMINAL})))
    pred = m.combine(tracks, m.screen(tracks, group))
    now = assignments(pred)
    changed = sum(orig.get(k) != now.get(k) for k in orig.keys() | now.keys())
    print("changed assignments", changed, "same hit assignment", orig[C, 1] == now.get((C, 1)))
    d.compare("Mediterranean", [r for r in m.evaluate(tracks, pred) if r[1] is not None])


def main(path):
    tracks = s.read(path, NOMINAL)
    data = limits(tracks)
    for order in [1, -1]:
        options = []
        for ab, ac in product([1, -1], repeat=2):
            signs = (ab, ac, order)
            sol = example(data, signs)
            exact = continuous(data, signs)
            if sol is None and exact is None:
                continue
            if sol is None or exact is None or sol[0] != ceil(exact - 1e-7):
                raise ValueError("intervals disagree with LP")
            options.append((sol, signs, exact))
        if not options:
            print("no solution for order", order)
            continue
        (ms, x, y), signs, exact = min(options, key=lambda item: item[0][0])
        print(
            "signs ab ac bc", signs, "grid and LP ms", ms, round(exact, 5), "changes s", round(x, 6), round(y, 6)
        )
        for (lag, travel), sign, shift in zip(data, signs, (x, y, y - x)):
            duration = sign * (lag + shift)
            if min(duration - travel) < -1e-9 or max(duration) > 1 + 1e-9:
                raise ValueError("infeasible direction")
        reissue(tracks, x, y)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
