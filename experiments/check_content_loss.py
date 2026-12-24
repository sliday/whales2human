"""Check content_loss.py's optional CSV against the parent scorer on five draws per pool."""
import argparse
import csv
import math
from collections import Counter

import numpy as np

import content_test as ct
import content_test_review as review


def rebuild(records, omitted):
    """Use (file, side, position) instead of flat indices and scan backwards for a cue."""
    pairs, retained = {}, []
    for r, (day, a, b) in enumerate(records):
        sides = [[((r, s, k), v) for k, v in enumerate(calls) if (r, s, k) not in omitted]
                 for s, calls in enumerate((a, b))]
        before = len(pairs)
        for own, opposite in (sides, sides[::-1]):
            for (_, prev), (target, curr) in zip(own, own[1:]):
                if 0 < curr[0] - prev[1] <= 30:
                    for cue, call in reversed(opposite):
                        if prev[1] < call[1] < curr[0]:
                            pairs[target] = (cue, curr[0] - call[1])
                            break
        if len(pairs) > before:
            retained.append((day, *[[v for _, v in side] for side in sides]))
    return pairs, retained


def check_draw(source, i, rows):
    rng = np.random.default_rng([20261222, i])
    base = ct.unpaired(source, rng)
    planted = review.in_order(base, .125, rng)
    before, _ = rebuild(base, set())
    keys = {(r, s, k): rng.random() for r, (_, *sides) in enumerate(base)
            for s, calls in enumerate(sides) for k in range(len(calls))}
    ranked = sorted(keys, key=keys.get)
    m = sum(x < .11 for x in keys.values())
    files = list(range(len(base)))
    rng.shuffle(files)

    def concentrate(pool):
        goal = round(.67 * m)
        for n in range(math.ceil(len(files) / 10), len(files) + 1):
            inside = set(files[:n])
            front = [x for x in pool if x[0] in inside]
            if len(front) >= goal:
                rest = [x for x in pool if x[0] not in inside]
                count = max(goal, m - len(rest))
                return front[:count] + rest[:m - count]
        raise ValueError("insufficient calls")

    other = [x for x in ranked if x[1]]
    targets = [x for x in ranked if x in before]
    assert len(targets) >= m
    short = sorted(targets, key=lambda x: before[x][1])[:m]
    quota = Counter(x[:2] for x in short)
    matched = [x for group, n in quota.items() for x in [k for k in targets if k[:2] == group][:n]]
    for name, deleted in dict(Random=ranked[:m], Other=other[:m], Files=concentrate(ranked),
                              Both=concentrate(other), Short=short, Targets=targets[:m], Matched=matched).items():
        row = rows[i, name]
        assert len(set(deleted)) == m == int(row["drop"])
        after, control = rebuild(base, set(deleted))
        alt_pairs, alt = rebuild(planted, set(deleted))
        assert after == alt_pairs
        same = len(before.items() & after.items())
        counts = dict(calls=len(keys), other=sum(x[1] for x in deleted), before=len(before),
                      after=len(after), same=same, changed=len(before.keys() & after.keys()) - same,
                      new=len(after.keys() - before.keys()), lost=len(before.keys() - after.keys()))
        for field, value in counts.items():
            assert value == int(row[field]), (i, name, field)
        for field, table in (("plant_p100", alt), ("null_p100", control)):
            p, n, _ = ct.test(table, np.random.default_rng([20261223, i]), 99)
            assert n == len(after) and round(100 * p[ct.FROZEN]) == int(row[field]), (i, name, field)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True)
    parser.add_argument("--csv", required=True)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O so checks are enabled")
    rows = {"0": {}, "1": {}}
    with open(args.csv, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pool = rows[row["omit_march2"]]
            key = int(row["draw"]), row["arm"]
            assert key not in pool, ("duplicate row", row["omit_march2"], key)
            pool[key] = row
    source = ct.whales(args.data, "S19A")
    _, dates = review.joined(args.data, "S19A")
    reduced = [r for r in source if dates[r[0]] != "2015-03-02"]
    for omit, records, expected in (("0", source, 897), ("1", reduced, 518)):
        assert len(rebuild(records, set())[0]) == expected
        for i in range(10000, 10005):
            check_draw(records, i, rows[omit])
    print("Verified 897 and 518 original pairs, 70 sets of counts and 140 p values.")
