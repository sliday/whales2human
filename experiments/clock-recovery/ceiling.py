"""Post-score ceilings, not new forecasts. All internal gains are in microseconds."""

import sys
from collections import Counter
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recover as r


def knots(h, d, y):
    return {F(h - z, d) for z in (y, r.LO, r.HI) if d and 0 < F(h - z, d) < 1}


def saving(h, d, y, k):
    return abs(h - y) - abs(min(r.HI, max(r.LO, h - k * d)) - y)


def cross(u, v):
    if u[3] * v[3] >= 0:
        return None
    lam = F(u[3], u[3] - v[3])
    return tuple(x + lam * (y - x) for x, y in zip(u, v, strict=True))


def curve(data):
    ks = {F(0), F(1)}
    for a, b, w in data:
        ks.update(knots(*a), knots(*b))
    return [
        (
            k,
            sum((w * saving(*a, k) for a, b, w in data), F()),
            sum((w * saving(*b, k) for a, b, w in data), F()),
        )
        for k in sorted(ks)
    ]


def along(line):
    yield from line
    for u, v in pairwise(line):
        z = cross(u, v)
        if z:
            yield z


def vertices(data, two):
    if not two:
        yield from along([(k, k, e, s) for k, e, s in curve(data)])
        return
    early, late = [
        curve([row for row in data if (row[0][1] > 0) == positive])
        for positive in (False, True)
    ]
    for x, a, b in early:
        yield from along([(x, y, a + c, b + d) for y, c, d in late])
    for y, c, d in late:
        yield from along([(x, y, a + c, b + d) for x, a, b in early])


def best(data, two):
    points = list(vertices(data, two))

    def joint(p):
        return p[2] - max(p[3], 0)

    win = max(points, key=joint)
    return max(p[2] for p in points), max(p[2] - p[3] for p in points), joint(win), win


def weighted(pairs, ys):
    counts = Counter(a.c.group for a, b in pairs)

    def triple(q):
        return (q.H, q.d, ys[q.c.i])

    return [
        (triple(a), triple(b), F(1, len(counts) * counts[a.c.group])) for a, b in pairs
    ]


def state(q, y):
    return saving(q.H, q.d, y, F(1, 2)) > 0, abs(q.d + y - q.Y) < abs(q.d)


def details(label, q, y, w):
    g = saving(q.H, q.d, y, F(1, 2))
    print(
        label,
        q.arm,
        q.c.rec,
        q.c.i,
        q.d,
        q.d + y - q.Y,
        *q.guesses(),
        y,
        ms(g),
        ms(g * w),
    )


def ms(x):
    return f"{float(x / 1000):.6f}"


def examine(label, pairs, ys, example=False):
    data = weighted(pairs, ys)
    for two in (False, True):
        e, d, m, (x, y, g, c) = best(data, two)
        print(
            label,
            len(pairs),
            len({a.c.group for a, b in pairs}),
            "two" if two else "one",
            ms(e),
            ms(d),
            ms(m),
            x,
            y,
            ms(g),
            ms(g - c),
        )
    if label != "all":
        return
    for arm in (0, 1):
        tally = Counter()
        win_only = []
        impossible = 0
        for pair, (_, _, w) in zip(pairs, data, strict=True):
            q = pair[arm]
            y = ys[q.c.i]
            out = state(q, y)
            tally[out] += 1
            if out == (True, False):
                win_only.append((q.c.i, q, y, w))
            impossible += int(out[0] and (q.H - y) * q.d <= 0)
            if example and q.c.group == "091b":
                details("singleton", q, y, w)
        print(
            ("entry", "control")[arm],
            "win+recover win-only recover-only neither",
            *(
                tally[x]
                for x in [(True, True), (True, False), (False, True), (False, False)]
            ),
            "impossible wins",
            impossible,
        )
        if impossible:
            raise ArithmeticError("direction")
        if win_only:
            details("first win-only", *min(win_only)[1:])


if __name__ == "__main__":
    a, b = map(r.load, r.sources(sys.argv[1]))
    print(
        "subset pairs groups schedule maxE maxR maxJoint early_k late_k E_at_joint R_at_joint (ms)"
    )
    print(
        "example: arm REC line initial final H half reverse carry restore repeat y (us) gain weighted_gain (ms)"
    )
    for name, calls, earlier in [
        ("S01", a, False),
        ("S19A", b, False),
        ("later", a, True),
    ]:
        print(name)
        proposed = r.pair(r.build(calls, earlier)[0])
        ys = {q.i: r.follow(q) for q in calls}
        pairs = r.complete(proposed, ys)[0]
        if not pairs:
            print("no pairs")
            continue
        examine("all", pairs, ys, name == "S01")
        for group in sorted({x.c.group for x, y in pairs}):
            subset = [p for p in pairs if p[0].c.group != group]
            if subset:
                examine("omit-" + group, subset, ys)
