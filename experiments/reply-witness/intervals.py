"""Free point-start compatibility for one query role, one REC, one horizon.

No assumptions about a response being the next retained cue. Zero-length
intervals, changing role, and simultaneous constraints across roles are out
of scope. Return a sampler or a block certifying infeasibility.
"""
from itertools import product
from math import isfinite


def coupling(ends, q, horizon):
    """Sorted distinct window origins, hit probabilities and common width.

    Returns (deficit, block, sample). If deficit > 0 the indicated inclusive
    block is impossible. Otherwise sample(u) generates a feasible vector
    from one uniform u in (0,1]. Exact integer or Fraction inputs work too.
    """
    if not (len(ends) == len(q) > 0 and isfinite(horizon) and horizon > 0
            and all(isfinite(x) for x in ends)
            and all(a < b for a, b in zip(ends, ends[1:]))
            and all(0 <= p <= 1 for p in q)):
        raise ValueError("Require distinct sorted finite origins, H>0, one probability per origin")
    left = [0]
    for a, b in zip(q, q[1:]):
        left.append(left[-1] + max(0, a-b))
    right = [a+p for a, p in zip(left, q)]
    worst, block, k = 0, None, 0
    for i, t in enumerate(ends):
        while k+1 < len(q) and ends[k+1] <= t+horizon:
            k += 1
        if left[k] - right[i] > worst:
            worst, block = left[k] - right[i], (i, k)
    if block is not None:
        return worst, block, None

    def sample(u):
        if not 0 < u <= 1:
            raise ValueError("Require 0 < u <= 1")
        # Distance back from the right endpoint to the last lift of u.
        return [(r-u) % 1 < p for r, p in zip(right, q)]
    return 0, None, sample


def test():
    """Compare the exact construction to all feasible bit strings on small grids."""
    from fractions import Fraction
    count = 0
    for n in range(1, 6):
        for spacing in product((1, 2, 3), repeat=n-1):
            times = [sum(spacing[:i]) for i in range(n)]
            def feasible(bits):
                # Endpoint cells are (j,j+1] so each window contains two cells.
                empty = {j for t, b in zip(times, bits) if not b for j in (t, t+1)}
                return all(not b or t not in empty or t+1 not in empty for t, b in zip(times, bits))
            possible = [b for b in product((0,1), repeat=n) if feasible(b)]
            attainable = {tuple(x+y for x, y in zip(a,b)) for a in possible for b in possible}
            for nums in product(range(3), repeat=n):
                deficit, _, sample = coupling(times, [Fraction(a, 2) for a in nums], 2)
                assert (not deficit) == (nums in attainable)
                if sample:
                    x, y = sample(Fraction(1, 2)), sample(1)
                    assert feasible(x) and feasible(y)
                    assert tuple(a+b for a,b in zip(x,y)) == nums
                count += 1
    print(count, "exact grids passed")


def audit(path, split=False):
    """Post hoc. Fitted marginal law plus a sufficient three-window witness of failure."""
    import sys
    from hashlib import sha256
    from pathlib import Path
    import numpy as np
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from windows import IDS, TESTS, Test, geometry, draws, screen
    if split and sha256(path.read_bytes()).hexdigest() != "b7013c22dbb8baaf3d834ede29ca33bfa72933671dab76d5a277df52e5b1a1d2":
        raise ValueError("Expected T-2623 conversation split")
    print("track strict doubled cases triples failed_triples failed_groups max_deficit example fixed_worlds free_worlds".replace(" ","\t"))
    for track, name in zip(IDS, TESTS):
        m = __import__(name)
        for strict in (False, True):
            busy, pin = m.busy, m.SHA
            if strict:
                m.busy = lambda calls, c: any(o["start"] <= c["end"] and o["end"] > c["start"]
                                              for o in m.others_of(calls, c))
            if split:
                m.SHA = sha256(path.read_bytes()).hexdigest()
            try:
                t = Test(name, path)
                (forced, e, groups, h), _, _, _ = geometry(t.cs, m.read(path), m.H)
            finally:
                m.busy, m.SHA = busy, pin
            for effect in (0, 1):
                y, p = draws(t, 1, np.log(2)*effect)
                fixed, free, _ = screen(y ^ (h == 10), forced, e, groups, h)
                q = 1-p if h == 10 else p
                worst = bad = triples = failed = 0
                example = "-"
                for group in groups:
                    order = sorted(group, key=e.__getitem__)
                    deficit, block, _ = coupling(e[order], q[order], h)
                    if deficit > 1e-10:
                        failed += 1
                        worst = max(worst, deficit)
                    for a, i in enumerate(order):
                        for b in range(a+2, len(order)):
                            k = order[b]
                            if e[k] > e[i]+h:
                                break
                            for j in order[a+1:b]:
                                triples += 1
                                if q[j]-q[i]-q[k] > 1e-10:
                                    bad += 1
                                    example = ','.join(f"{t.cs[r]['row']}={q[r]:.6f}" for r in (i,j,k))
                print(track, int(strict), effect, len(q), triples, bad, failed, f"{worst:.8f}", example, fixed.any(1).sum(), free.any(1).sum(), sep='\t')


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    cli = argparse.ArgumentParser()
    cli.add_argument("csv", nargs="?", type=Path)
    cli.add_argument("--split", action="store_true")
    args = cli.parse_args()
    if args.csv:
        audit(args.csv, args.split)
    else:
        test()
