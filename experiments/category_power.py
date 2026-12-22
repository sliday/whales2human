"""Exact randomized size-1/20 tests. No response data required."""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
import json
import runpy
import sys


@lru_cache(maxsize=None)
def counts(a, i, m):
    # Number of successful i calls is k. Removing a constant from k
    # does not change likelihood ratios or the order of the rejection set.
    return tuple(comb(i, k) * comb(a, m-k) for k in range(max(0, m-a), min(i, m)+1))


def joint(x, y):
    row = [0] * (len(x) + len(y) - 1)
    for i, u in enumerate(x):
        for j, v in enumerate(y):
            row[i+j] += u*v
    return tuple(row)


def laws(panel, h=(1,), margins=()):
    if not panel:
        yield h, margins
        return
    a, i = panel[0]
    for m in range(a+i+1):
        yield from laws(panel[1:], joint(h, counts(a, i, m)), margins + (m,))


def test_mass(h):
    # Twenty times rejected mass. An integer allocation randomizes one tie.
    remaining = sum(h)
    out = [0] * len(h)
    for j in reversed(range(len(h))):
        out[j] = min(remaining, 20*h[j])
        remaining -= out[j]
        if not remaining:
            return out
    raise AssertionError


def ratio(h, rejected, r):
    # Horner's rule, avoiding rounding when comparing two extreme tests.
    n, d = 0, 0
    for j in reversed(range(len(h))):
        n = r*n + rejected[j]
        d = r*d + h[j]
    return n, 20*d


def exact(panels, factors=(2, 3, 5)):
    best = {r: (0, 1, None, None) for r in factors}
    total = 0
    for panel in panels:
        for h, margins in laws(panel):
            total += 1
            q = test_mass(h)
            for r in factors:
                n, d = ratio(h, q, r)
                old, denom, _, _ = best[r]
                if n*denom > d*old:
                    best[r] = (n, d, panel, margins)
    return dict(cases=total, results={str(r): dict(maximum=float(n/d), fraction=str(Fraction(n,d)),
                panel=panel, totals=m) for r, (n,d,panel,m) in best.items()})


def sign(d, r):
    h = [comb(d,j) for j in range(d+1)]
    return Fraction(*ratio(h, test_mass(h), r))


def inputs(data):
    schedule = runpy.run_path(str(Path(__file__).with_name("category_spacing.py")))
    history = schedule["history"]
    calls = history["frame"](data)
    for fields in (["tags"], ["tags","age"], ["tags","rhythm"], ["tags","rhythm","age"]):
        for name in ("all", "spaced", "optimal"):
            if name == "optimal":
                states = schedule["possible"](calls, fields, 34)
                panels = sorted({tuple(sorted(x for s in choice for x in s))
                                 for choice in product(*states)})
                d = schedule["pairing"](states)
            else:
                rows = [r for r in calls if name == "all" or r["spaced"]]
                plan = history["design"](rows, fields)
                panels = [tuple((x["a"], x["i"]) for x in plan["cells"])]
                d = plan["pairs"]
            yield name, fields, panels, d


def run(data):
    for r in (2, 3, 5):
        d = next(k for k in range(100) if sign(k,r) >= Fraction(4,5))
        print(json.dumps(dict(factor=r, required=d, below=float(sign(d-1,r)),
                              power=float(sign(d,r)))), flush=True)
    for rule, fields, panels, d in inputs(data):
        result = exact(panels)
        print(json.dumps(dict(rule=rule, fields=fields, designs=len(panels),
                              pairs=d, paired={str(r):float(sign(d,r)) for r in (2,3,5)},
                              **result)), flush=True)


def test():
    # Build labeled subsets directly and select the best upper tail.
    for panel in ((), ((1,1),), ((2,1),(3,2)), ((2,3),(1,3),(2,2))):
        for h, totals in laws(panel):
            success = [[sum(x < i for x in idx) for idx in combinations(range(a+i),m)]
                       for (a,i),m in zip(panel, totals)]
            atoms = sorted((3**sum(z) for z in product(*success)), reverse=True)
            count, remainder = divmod(len(atoms), 20)
            p = Fraction(20*sum(atoms[:count]) + remainder*atoms[count], 20*sum(atoms))
            assert p == Fraction(*ratio(h,test_mass(h),3))
            assert Fraction(*ratio(h,test_mass(h),1)) == Fraction(1,20)
            assert prod(comb(a+i,m) for (a,i),m in zip(panel, totals)) == sum(h)
    assert sign(3,3) == Fraction(27,160)
    print("All labeled subsets and tie randomization agree")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Require assertions and --test or a data folder")
    if sys.argv[1] == "--test":
        test()
    else:
        run(Path(sys.argv[1]))
