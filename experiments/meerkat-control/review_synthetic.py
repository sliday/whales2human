"""Reviewer: which planted world do the real meerkats look like? Uses the author's synthetic groups from score.py.

    python3 -I experiments/meerkat-control/review_synthetic.py

Ratios at 15 m after two or more callers in the last 2 min, 2 to 4 min ago (placebo) and in the next 2 min.
The last two columns ask the same of moments with callers on one side only: in the last 2 min and at most one in the
next 2, or the other way round. Real data (review_check.txt): 1.49, 1.30, 1.30, one side only 1.85 and 1.87. Chosen after the results were known.
"""
import os
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import posthoc  # noqa: E402
import score  # noqa: E402


def one(job):
    kind, seed = job
    days = score.world(kind, random.Random(5000 * seed + len(kind)))
    last = score.study(days, score.move)[0]
    old = score.study(days, score.move, placebo=True)[0]
    ahead = posthoc.variant(days, ahead=True)
    past = {id(d): score.masks(score.move(d), d["m"])[0] for d in days}
    coming = {id(d): score.masks(score.move(d), d["m"], -12)[0] for d in days}

    def few(side):
        return lambda d, x, new: (side[id(d)][x[1]] & ~(1 << x[0])).bit_count() <= 1
    before = posthoc.variant(days, keep=few(coming))
    after = posthoc.variant(days, ahead=True, keep=few(past))
    return [score.ratio(c, 0)[2] for c in (last, old, ahead, before, after)] + [score.says(last, old, 0)[0]]


if __name__ == "__main__":
    with ProcessPoolExecutor(2) as pool:
        for kind in ("none", "answer", "spells", "sight"):
            r = list(pool.map(one, [(kind, s) for s in range(20)]))
            print(f"{kind:7s} last {statistics.median(x[0] for x in r):.2f}, 2 to 4 min ago {statistics.median(x[1] for x in r):.2f}, "
                  f"next {statistics.median(x[2] for x in r):.2f}; one side only: last {statistics.median(x[3] for x in r):.2f}, "
                  f"next {statistics.median(x[4] for x in r):.2f}; T-128 says shared timing in {sum(x[5] == 'shared' for x in r)} of 20")
