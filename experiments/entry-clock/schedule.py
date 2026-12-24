"""Constrained lag exchanges in memory. No edited recordings or annotation exports."""

import sys
from collections import Counter
from dataclasses import replace
from itertools import pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import challenge as ch
from entry import r


def bits(d, u, l):
    return (abs(l - d) < l, abs(l - u) < l)


def shift(seq, moves):
    return [
        replace(m, t=tuple(t + moves[m.row] for t in m.t)) if m.row in moves else m
        for m in seq
    ]


def signature(seq):
    rows = sorted(seq, key=lambda v: (v.start, v.row))
    ties = {t for t, n in Counter(m.start for m in rows).items() if n > 1}
    order = [m.row for m in rows], [a.start == b.start for a, b in pairwise(rows)]
    edges = []
    for part in r.bins(rows, lambda v: v.role).values():
        for left, right in pairwise(part):
            edges.append((left.t[-1] < right.start, left.t[-1] == right.start))
    windows = []
    for i in range(3, len(rows)):
        w = rows[i - 3 : i + 1]
        a, b = w[-2:]
        h = r.decide(w, ties)
        if isinstance(h, str):
            windows.append(h)
            continue
        labels = (
            bits(h.pa - h.pb, a.duration - b.duration, h.lag)
            if a.usable and b.usable
            else None
        )
        windows.append((h.pa, h.pb, labels))
    return order, edges, windows


def objective(delta, n):
    return (n + 1) * int(abs(delta) >= 50000) + int(delta != 0)


def count(moves):
    return sum(abs(v) >= 50000 for v in moves.values()), len(moves)


def opt(mat, block):
    cols = ch.assignment(mat, True)
    assert all(mat[i][j] >= 0 for i, j in enumerate(cols))
    return {
        a.b.row: block[j].h.lag - a.h.lag
        for a, j in zip(block, cols, strict=True)
        if block[j].h.lag != a.h.lag
    }


def matrices(seq, block, base):
    n = len(block)
    raw = []
    screened = []
    for v in block:
        d = v.h.pa - v.h.pb
        u = v.a.duration - v.b.duration
        l = v.h.lag
        old = bits(d, u, l)
        values = []
        safe = []
        for donor in block:
            new = donor.h.lag
            diff = new - l
            value = objective(diff, n) if old == bits(d, u, new) else -((n + 2) ** 2)
            values.append(value)
            if value > 0 and signature(shift(seq, {v.b.row: diff})) != base:
                value = -((n + 2) ** 2)
            safe.append(value)
        raw.append(values)
        screened.append(safe)
    return raw, screened


def solve(seq):
    cases, _ = r.issue(seq)
    pairs = r.paired(cases)
    assert len({m.rec for m in seq}) == 1 and len({m.row for m in seq}) == len(seq)
    assert len({t.b.row for t in cases}) == len(cases)
    assert not {v.b.row for v in cases} & {v.a.row for v in cases}
    upper = {}
    moves = {}
    base = signature(seq)
    for block in r.bins(pairs, lambda t: t.block).values():
        raw, screened = matrices(seq, block, base)
        upper.update(opt(raw, block))
        moves.update(opt(screened, block))
    if signature(shift(seq, moves)) != base:
        return count(upper), {}, True
    return count(upper), moves, False


def replay(rows):
    after = []
    moves = {}
    upper = []
    failed = []
    for rec, seq in sorted(r.bins(rows, lambda m: m.rec).items()):
        bound, local, bad = solve(seq)
        upper.append(bound)
        if bad:
            failed.append(rec)
        moves.update({(rec, k): v for k, v in local.items()})
        changed = shift(seq, local)
        assert signature(changed) == signature(seq)
        for old, new in zip(seq, changed, strict=True):
            assert new.t == tuple(t + local.get(old.row, 0) for t in old.t)
        after.extend(changed)
    orig, reject = r.issue(rows)
    fresh, excluded = r.issue(after)
    assert reject == excluded and len(orig) == len(fresh)
    for a, b in zip(orig, fresh, strict=True):
        assert (a.key, a.disjoint, a.h.pa, a.h.pb, a.block, a.a.usable, a.b.usable) == (
            b.key,
            b.disjoint,
            b.h.pa,
            b.h.pb,
            b.block,
            b.a.usable,
            b.b.usable,
        )
        assert b.h.lag - a.h.lag == moves.get((a.b.rec, a.b.row), 0)
    pairs = r.paired(orig)
    new = r.paired(fresh)
    assert Counter((t.block, t.h.lag) for t in pairs) == Counter(
        (t.block, t.h.lag) for t in new
    )

    def labels(v):
        return bits(v.h.pa - v.h.pb, v.a.duration - v.b.duration, v.h.lag)

    assert list(map(labels, pairs)) == list(map(labels, new))
    alt = [v for v in pairs if (v.b.rec, v.b.row) in moves]
    assert len(alt) == len(moves)
    print(
        "upper",
        *map(sum, zip(*upper, strict=True)),
        "witness",
        *count(moves),
        "fallback",
        failed,
    )
    for label, part in [("all", pairs), ("disjoint", [v for v in pairs if v.disjoint])]:
        moved = [v for v in part if (v.b.rec, v.b.row) in moves]
        large = [v for v in moved if abs(moves[v.b.rec, v.b.row]) >= 50000]
        print(
            label,
            "n",
            len(part),
            "correct",
            sum(p == y for p, y in map(labels, part)),
            "large/any",
            len(large),
            len(moved),
            "groups",
            sorted({v.group for v in large}),
            sorted({v.group for v in moved}),
        )
    for tag, subset in [
        ("original", pairs),
        ("translated", new),
        ("changed only", alt),
    ]:
        print(
            tag,
            "TP FP FN TN",
            *(
                list(map(labels, subset)).count((a, b))
                for a in (True, False)
                for b in (True, False)
            ),
        )
    if alt:
        v = max(alt, key=lambda v: abs(moves[v.b.rec, v.b.row]))
        delta = moves[v.b.rec, v.b.row]
        print(
            "largest",
            v.key,
            "old/new",
            v.h.lag,
            v.h.lag + delta,
            "change",
            delta,
            "prior/current duration contrasts",
            v.h.pa - v.h.pb,
            v.a.duration - v.b.duration,
            "predicted/actual",
            *labels(v),
        )
    return moves


if __name__ == "__main__":
    for name, rows in r.load(sys.argv[1])[0].items():
        print(name)
        replay(rows)
