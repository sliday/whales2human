"""Worst-case coupled margin under independent category ambiguity, no refitting."""

import argparse
import itertools
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import may, s19a, probabilities
from stress import interval_sets


def choices(p, first, allowed):
    """Enumerate <=6 witness assignments per set, independently of t in [0,1].

    Condition on the winning category. A nonwinner that admits E can be put in E:
    moving probability x from O to E raises e/(e+o) by x/(e+o)>=x, while
    moving it from G cannot reduce the fraction. For all other non-winners
    only G and O can trade. At fixed e the function e/(e+o) + t*o is convex
    in o (with zero convention for e=0), so an endpoint maximizes it.
    """
    out, early, ready = allowed
    rest = p.copy()
    rest[first] = 0

    def total(q):
        return np.add.reduceat(rest * q, first)

    e0 = total(early)
    o0 = total(~early & out & ~ready)
    flexible = total(~early & out & ready)
    nums, dens = [], []
    for k in range(3):
        for high in (False, True):
            e = e0 + p[first] * (k == 1)
            o = o0 + p[first] * (k == 0) + flexible * high
            den = (k != 0) - 1 + o
            upper = np.divide(e, e + o, out=np.zeros_like(e), where=(e + o) > 0)
            num = float(k == 1) - upper
            nums.append(np.where(allowed[k, first], num, np.inf))
            dens.append(den)
    return np.vstack(nums), np.vstack(dens)


def worst(ns, ds, t):
    return np.min(ns - t * ds, axis=0).sum()


def excess_bounds(p, first, allowed):
    """Exact extrema of observed C minus expected C in the per-position relaxation."""
    # A winner contributes (1-p)*C. Its observed and expected terms must
    # use the same C, even when the timing admits both membership decisions.
    forced = ~allowed[0]
    possible = allowed[1] | allowed[2]
    weight = -p
    weight[first] += 1
    positive = weight > 0
    low = np.sum(weight * np.where(positive, forced, possible))
    high = np.sum(weight * np.where(positive, possible, forced))
    return low, high


def report(cases, p, width):
    a = interval_sets(cases, width)
    ns, ds = choices(p, cases.first, a)
    low, high = excess_bounds(p, cases.first, a)
    z = worst(ns, ds, 0)
    h = worst(ns, ds, 0.5)
    t = None
    if low > 1.0e-9 and z >= 0:
        lft, rgt = 0.0, 1.0
        for _ in range(55):
            mid = (lft + rgt) / 2
            if worst(ns, ds, mid) >= 0:
                lft = mid
            else:
                rgt = mid
        t = lft
        if t < 1 - 1.0e-10:
            assert abs(worst(ns, ds, t)) < 1.0e-7
    return dict(
        width_ms=width,
        min_excess=low,
        max_excess=high,
        min_gap=z,
        min_half_margin=h,
        lower_ratio_capped_at_one=t,
        guarantee_half=bool(h >= 0 and low > 1e-9),
    )


def study(cases):
    p = probabilities(cases)
    table = {}

    def get(w):
        if w not in table:
            table[w] = report(cases, p, w)
        return table[w]["guarantee_half"]

    for w in (0, 2, 5, 10, 20, 50, 100):
        get(w)
    # Admissible assignments are nested as the tolerance widens.
    lo, hi = -1, 101
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if get(mid):
            lo = mid
        else:
            hi = mid
    return dict(
        last_pass_ms=lo, first_fail_ms=hi, table=[table[w] for w in sorted(table)]
    )


def exhaustive():
    masks = [x for x in itertools.product([False, True], repeat=3) if any(x)]
    checked = 0
    for n in (1, 2, 3, 4):
        for weighted in (False, True):
            w = np.arange(1, n + 1, dtype=float) if weighted else np.ones(n)
            w = w / w.sum()
            for row in itertools.product(masks, repeat=n):
                a = np.asarray(row).T
                params = choices(w, np.array([0]), a)
                brute = []
                for lab in itertools.product(*(np.flatnonzero(x) for x in row)):
                    e = w[np.asarray(lab) == 1].sum()
                    o = w[np.asarray(lab) == 0].sum()
                    brute.append(
                        (
                            float(lab[0] == 1) - (e / (e + o) if e + o > 0 else 0),
                            float(lab[0] != 0) - 1 + o,
                        )
                    )
                low, high = excess_bounds(w, np.array([0]), a)
                excess = [d for _, d in brute]
                assert abs(low - min(excess)) < 1e-12
                assert abs(high - max(excess)) < 1e-12
                for t in (0, 0.125, 0.5, 0.8, 1):
                    b = min(y - t * d for y, d in brute)
                    assert abs(b - worst(*params, t)) < 1.0e-12
                    checked += 1
    return checked


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    num = exhaustive()
    print("finite checks", num, flush=True)
    result = {"examples": num}
    for name, reader in [("S19A", s19a), ("S04", may)]:
        r = study(reader(args.data))
        result[name] = r
        print(
            name,
            r["last_pass_ms"],
            [(x["width_ms"], x["lower_ratio_capped_at_one"]) for x in r["table"]],
            flush=True,
        )
    (args.out / "joint.json").write_text(
        json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    )
