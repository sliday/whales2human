"""Offline sign assignments; exact attainable schedule and scale ranges."""

import sys
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations, pairwise, product
from math import log2, prod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import echo as e


def weights(w):
    n = Counter(v.t.group for v in w)
    return [F(1, len(n) * n[v.t.group]) for v in w]


def specific(w):
    donors = defaultdict(list)
    for v in w:
        if v.t.s:
            donors[v.t.block].append(v.t.s)
    gain = bound = F(0)
    for v, h in zip(w, weights(w)):
        gain += h * (v.loss[-1] - v.loss[2])
        bound += h * e.avg(
            abs(v.p.guess(v.t.s) - v.p.guess(s))
            for s in (donors[v.t.block] if v.t.s else [0])
        )
    assert abs(gain) <= bound
    return gain, bound


def peak(w):
    knots = {F(0), F(1)}
    cases = []
    for v, h in zip(w, weights(w)):
        d = v.p.scale * (v.t.s - v.p.mean)
        b = v.p.base
        cases.append((h, v.truth, b, d))
        if d:
            knots.update(
                F(a - b, d) for a in [20000, 600000, v.truth] if (a - b) * d >= 0
            )

    def gain(k):
        return sum(
            h * (abs(y - b) - abs(y - max(20000, min(600000, b + k * d))))
            for h, y, b, d in cases
        )

    return max(((gain(k), k) for k in knots), key=lambda p: (p[0], -p[1]))


def edit(marks, cues, signs):
    edits = {}
    for q, s in zip(cues, signs, strict=True):
        if s != q.s:
            assert s == -q.s and q.first not in edits
            edits[q.first] = q.k - 2
    out = []
    for m in marks:
        if m.row not in edits:
            out.append(m)
            continue
        i = edits[m.row]
        t = list(m.t)
        t[i] = t[i - 1] + t[i + 1] - t[i]
        out.append(replace(m, t=tuple(t)))
    return out


def order(marks):
    times = defaultdict(list)
    for m in marks:
        for j, t in enumerate(m.t):
            times[t].append((m.row, j))
    return [sorted(times[t]) for t in sorted(times)]


def decisions(marks):
    tied = {t for t, n in Counter(a.start for a in marks).items() if n > 1}
    for a, b in pairwise(sorted(marks, key=lambda z: (z.start, z.row))):
        t = e.issue(a, b, tied)
        yield (t, None if isinstance(t, str) else e.outcome(b))


def level(marks, cues, signs):
    new = edit(marks, cues, signs)
    target = {t.key: s for t, s in zip(cues, signs)}
    for (old, y), (t, z) in zip(decisions(marks), decisions(new), strict=True):
        if not isinstance(old, str) and target.get(old.key, old.s) != old.s:
            old = replace(old, u=old.v, v=old.u)
        if t != old or y != z:
            return 0
    return 1 + int(order(marks) == order(new))


def vectors(cues):
    blocks = defaultdict(list)
    for i, t in enumerate(cues):
        if t.s:
            blocks[t.block].append(i)
    choices = [
        combinations(ix, sum(cues[i].s == 1 for i in ix)) for ix in blocks.values()
    ]
    for assignment in product(*choices):
        pos = {i for indices in assignment for i in indices}
        yield tuple(1 if i in pos else -abs(t.s) for i, t in enumerate(cues))


def arrangements(w, marks):
    by = defaultdict(list)
    record = defaultdict(list)
    for m in marks:
        record[m.rec].append(m)
    for v, h in zip(w, weights(w)):
        by[v.t.rec].append((v, h))
    summary = [[] for _ in range(3)]
    examples = []
    for rec, cases in sorted(by.items()):
        qs = [v.t for v, h in cases]
        assert len({t.first for t in qs}) == len(qs)
        original = tuple(t.s for t in qs)
        options = []
        for s in vectors(qs):
            change = tuple((t.first, t.row, t.s) for t, n in zip(qs, s) if t.s != n)
            score = sum(
                h * (v.loss[1] - abs(v.truth - v.p.guess(n)))
                for (v, h), n in zip(cases, s)
            )
            lev = level(record[rec], qs, s)
            options.append((lev, change, score))
            if change:
                examples.append((lev, len(change), rec, change))
            if s == original:
                assert lev == 2
        for j, bag in enumerate(summary):
            ok = [(changes, z) for lev, changes, z in options if lev >= j]
            assert ok
            bag.append(
                (
                    len(ok),
                    len({k for delta, z in ok for k in delta}),
                    max(len(delta) for delta, z in ok),
                    min(z for delta, z in ok),
                    max(z for delta, z in ok),
                )
            )
    out = []
    for bag in summary:
        sizes, *rest = zip(*bag)
        out.append((prod(sizes), *map(sum, rest)))
    return out, examples


def report(name, rows, marks):
    print(name, "n", len(rows))
    for g, w in [("all", rows), *e.omit(rows)]:
        if not w:
            continue
        real, bound = specific(w)
        mov = [v for v in w if v.move]
        top, k = peak(w)
        print(
            g,
            "movable/groups",
            len(mov),
            len(e.groups(mov)),
            "ms gain rotated specific bound peak; factor",
            e.ms(e.saving(w), e.saving(w) - real, real, bound, top),
            str(k),
            "specific on movable",
            e.ms(specific(mov)[0]) if mov else "NA",
        )
    results, examples = arrangements(rows, marks)
    for label, (count, ever, maximum, low, high) in zip(
        ["inventory", "replay", "order"], results
    ):
        assert low <= e.saving(rows) <= high
        print(
            label,
            "vectors log2 ever simultaneous gain range",
            count,
            f"{log2(count):.5f}",
            ever,
            maximum,
            e.ms(low, high),
        )
    if examples:
        print("highest level, n, REC, flips (A,B,old sign)", max(examples))
        if min(examples)[0] < 2:
            print("rejected", min(examples))


if __name__ == "__main__":
    panels, _ = e.r.load(sys.argv[1])
    res = e.tables(panels)
    for name, rows in res.items():
        report(name, rows["all"], panels[name])
