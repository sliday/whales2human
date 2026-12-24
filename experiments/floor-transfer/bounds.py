"""Sharp bounds conditional on the selected waiting opportunities."""

import sys
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handoff as h
import waits as w


def assign(cost):
    """Minimum cost by augmenting tight edges. None forbids the edge."""
    n = len(cost)
    left = [0] * n
    right = [0] * n
    owner = {}
    for start in range(n):
        i = start
        seen = set()
        prev = {}
        slack = {}
        while True:
            seen.add(i)
            for j, x in enumerate(cost[i]):
                if x is None or (j in owner and owner[j] in seen):
                    continue
                gap = x - left[i] - right[j]
                if j not in slack or gap < slack[j]:
                    slack[j], prev[j] = gap, i
            if not slack:
                raise ValueError("no complete matching")
            d, j = min((d, j) for j, d in slack.items())
            for row in seen:
                left[row] += d
            for col, row in owner.items():
                if row in seen:
                    right[col] -= d
            for col in slack:
                slack[col] -= d
            del slack[j]
            if j not in owner:
                break
            i = owner[j]
        before = {row: col for col, row in owner.items()}
        while True:
            i = prev[j]
            owner[j] = i
            if i == start:
                break
            j = before[i]
    result = [None] * n
    for j, i in owner.items():
        result[i] = j
    assert sorted(result) == list(range(n))
    assert all(
        left[i] + right[j] <= x
        for i, row in enumerate(cost)
        for j, x in enumerate(row)
        if x is not None
    )
    value = sum(cost[i][j] for i, j in enumerate(result))
    assert value == sum(left) + sum(right)
    return value, result


def prepare(recs):
    # Link to next occurrence of the same role, separately from waits.build.
    durations = {}
    for seq in recs.values():
        for part in h.split(seq):
            last = {}
            for m in part:
                if m.role in last:
                    old = last[m.role]
                    durations[old.i] = m.t - old.t
                last[m.role] = m
    by = defaultdict(lambda: defaultdict(list))
    for r in w.build(recs):
        assert (r.anchor in durations) == (r.prob is not None)
        if r.prob is not None:
            by[r.key[:2], r.case.q.c.role][r.anchor].append(r)
    return [
        [
            (sorted(rs, key=lambda x: x.case.q.a.t), durations[i])
            for i, rs in sorted(group.items())
        ]
        for group in by.values()
    ]


def solve(pool, value):
    matrix = []
    for rows, orig in pool:
        threshold = max(r.age for r in rows)
        assert threshold == rows[-1].age
        assert all(r.prob == 0 for r in rows[:-1])
        matrix.append(
            [value(rows, orig, gap) if gap > threshold else None for _, gap in pool]
        )
    return assign(matrix)


def replaceable(pools, fixed):
    def price(rows, orig, gap):
        if fixed and any(r.hit(gap) != r.event for r in rows):
            return None
        return -int(orig != gap)

    anchors = issues = hits = 0
    for pool in pools:
        optimum, p = solve(pool, price)
        anchors -= optimum
        for (rows, orig), j in zip(pool, p, strict=True):
            if orig != pool[j][1]:
                issues += len(rows)
                hits += sum(r.event for r in rows)
    return anchors, issues, hits


def retained(pools, final):
    return [
        r for pool in pools for rows, _ in pool for r in (rows[-1:] if final else rows)
    ]


def interval(pools, coef, final):
    def score(direction):
        def value(rows, _orig, gap):
            chosen = rows[-1:] if final else rows
            return direction * sum(coef.get(r.pattern, 0) * r.hit(gap) for r in chosen)

        return direction * sum(solve(pool, value)[0] for pool in pools)

    return score(1), score(-1)


def contrast(pools, final):
    rows = retained(pools, final)
    a = sum(r.pattern == "ABA" for r in rows)
    c = sum(r.pattern == "CBA" for r in rows)
    if a * c == 0:
        return None
    return tuple(F(v, a * c) for v in interval(pools, {"ABA": -c, "CBA": a}, final))


def report(pools):
    print("pools", len(pools), "blocks", sum(map(len, pools)))
    for final in (False, True):
        print("final-only" if final else "all-retained", "pattern n C minimum maximum")
        for pattern in ("ABA", "BBA", "CBA"):
            rows = [r for r in retained(pools, final) if r.pattern == pattern]
            print(
                pattern,
                len(rows),
                sum(r.event for r in rows),
                *interval(pools, {pattern: 1}, final),
            )
        span = contrast(pools, final)
        print(
            "CBA-ABA",
            span,
            None if span is None else [round(float(x), 6) for x in span],
        )
    print("different gap: anchors, issues, original hits touched")
    print("unrestricted", *replaceable(pools, False))
    print("same labels", *replaceable(pools, True))


if __name__ == "__main__":
    for path in h.inputs(sys.argv[1]):
        print(path.name)
        report(prepare(h.load(path)))
