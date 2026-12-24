"""Exact ranges of weights admitting at least one inconsistent triangle."""

from fractions import Fraction as F
from itertools import pairwise


def interval(left, right, orient):
    # All four lines must be strictly positive.
    lines = list(zip(left[:3], right[:3], strict=True)) + [
        (-left[orient], -right[orient])
    ]
    lo, hi = F(0), F(1)
    for x, y in lines:
        if max(x, y) <= 0:
            return None
        if x <= 0:
            lo = max(lo, F(-x, y - x))
        if y <= 0:
            hi = min(hi, F(x, x - y))
    if lo >= hi:
        return None
    return lo, hi, all(x > 0 for x, _ in lines), all(y > 0 for _, y in lines)


def spans(rows):
    for i, (a, b) in enumerate(rows):
        assert sum(a[:3]) == sum(a[3:]) and sum(b[:3]) == sum(b[3:])
        for k in (3, 4):
            span = interval(a, b, k)
            if span is not None:
                yield i, k, span


def scan(rows, check):
    limits = list(spans(rows))
    boundaries = sorted(
        {F(0), F(1)} | {q for _, _, bounds in limits for q in bounds[:2]}
    )
    cells = sorted([(z, z) for z in boundaries] + list(pairwise(boundaries)))
    out = []
    for low, high in cells:
        t = (low + high) / 2
        ids = [
            i
            for i, _, (u, v, x, y) in limits
            if u < t < v or (t == u and x) or (t == v and y)
        ]
        assert len(ids) == len(set(ids))
        strict = 0
        found = []
        p = t.numerator
        q = t.denominator - p
        for i, (a, b) in enumerate(rows):
            z = [q * x + p * y for x, y in zip(a, b, strict=True)]
            if min(z[:3]) > 0:
                strict += 1
                if min(z[3:]) < 0:
                    found.append(i)
        if check:
            assert ids == found
        out.append((low, high, t, len(ids), strict))
    return out


def report(records, check):
    assert len({k for k, _, _ in records}) == len(records)
    rows = [(x, y) for _, x, y in records]
    cells = scan(rows, check)
    _, _, t, least, support = min(cells, key=lambda c: c[3])
    most = max(c[3] for c in cells)
    universal = sum(int(x and y) for _, _, (_, _, x, y) in spans(rows))
    print(
        "blend triangles min max t strict universal",
        len(rows),
        least,
        most,
        t,
        support,
        universal,
    )
    for low, high, _, n, _ in cells:
        if n == least:
            print("minimum", str(low) if low == high else f"({low},{high})")
    print("span group rank qA qB qC direction interval margins-mag margins-wave")
    for i, k, (low, high, x, y) in spans(rows):
        label = ("[" if x else "(") + str(low) + "," + str(high) + ("]" if y else ")")
        tag, a, b = records[i]
        print("span", *tag, "forward" if k == 3 else "backward", label, *a, *b)
