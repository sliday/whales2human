"""Lag specificity and shared-threshold diagnostics. Not additional forecasts."""

import sys
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import pairwise
from math import fsum, log
from pathlib import Path

from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))
import entry as e


def timing(p, d, y):
    if not y:
        return (0, 0, 0, 0, False)
    w = [2 ** (1.5 * max(0, 1 - abs(c - d) / 120000) - 0.5) for c in e.CENTERS]

    def term(f):
        mass = [v * k for v, k in zip(p[1:], f, strict=True)]
        return -log(mass[y - 1] / fsum(mass))

    early = sorted(w, reverse=True)
    return term([1] * 4), term(w), term(early), term(sorted(w)), early != w


@dataclass(frozen=True)
class Pair:
    group: str
    block: tuple
    d: int
    u: int | None
    lag: int


def metrics(d, u, lag):
    predicted = 0 < d < 2 * lag
    actual = 0 < u < 2 * lag
    return (
        int(actual),
        int(predicted == actual),
        int(predicted == actual) - int((d > 0) == actual),
    )


def free(d, u):
    # Both indicators are step functions of lag. Only the first lag after each cut matters.
    cuts = {20000, 500000, d // 2 + 1, u // 2 + 1}
    correct = [metrics(d, u, j)[1] for j in cuts if 20000 <= j <= 500000]
    return min(correct), max(correct)


def assignment(mat, maximize):
    rows, cols = linear_sum_assignment(mat, maximize=maximize)
    assert list(rows) == list(range(len(mat)))
    return list(map(int, cols))


def bounds(mat):
    n = len(mat)

    def total(cols):
        return sum(row[j] for row, j in zip(mat, cols, strict=True))

    return (
        total(range(n)),
        total(assignment(mat, False)),
        F(sum(map(sum, mat)), n),
        total(assignment(mat, True)),
    )


@dataclass(frozen=True)
class Summary:
    vary: int
    move: int
    span: int
    total: tuple
    weighted: tuple


def matrix(block, key):
    def cell(a, b):
        if key == "distance":
            return abs(a.d - b.lag)
        return metrics(a.d, a.u, b.lag)[("outcome", "correct", "net").index(key)]

    return [[cell(a, b) for b in block] for a in block]


def audit(rows, key, relax=False):
    groups = e.r.bins(rows, lambda p: p.group)
    total = [0] * 4
    weighted = [F(0)] * 4
    vary = move = span = 0
    for group in groups.values():
        parts = [group] if relax else e.r.bins(group, lambda p: p.block).values()
        for block in parts:
            mat = matrix(block, key)
            values = bounds(mat)
            vary += len(block) if len({p.lag for p in block}) > 1 else 0
            move += sum(len(set(row)) > 1 for row in mat)
            span += len(block) if values[1] != values[3] else 0
            for i, s in enumerate(values):
                total[i] += s
                weighted[i] += F(s, len(group) * len(groups))
    return Summary(vary, move, span, tuple(total), tuple(weighted))


def delays(rows, marks):
    lag = {}
    for name, seq in e.r.bins(marks, lambda m: m.rec).items():
        seq.sort(key=lambda t: (t.start, t.row))
        for left, right in pairwise(seq):
            key = (name, left.row)
            assert key not in lag
            lag[key] = right.start - left.start
    return [
        Pair(t.c.x.group, t.c.x.block, t.c.x.d, None, lag[t.c.x.rec, t.c.x.row])
        for t in rows
        if t.c.y
    ]


def parent(marks, spaced):
    issued, _ = e.r.issue(marks)
    return [
        Pair(t.group, t.block, t.h.pa - t.h.pb, t.a.duration - t.b.duration, t.h.lag)
        for t in e.r.paired(issued)
        if not spaced or t.disjoint
    ]


def timing_stats(rows):
    data = {t.c: timing(t.pred["shared"], t.c.x.d, t.c.y) for t in rows}
    assert len(data) == len(rows)
    changes = [a[2] - a[1] for a in data.values()]
    return (
        len(rows),
        e.joins(rows),
        len(e.by_group(rows)),
        sum(z[4] for z in data.values()),
        sum(v > 0 for v in changes),
        sum(v < 0 for v in changes),
        *(e.avg(rows, lambda t, j=j: data[t.c][j]) for j in range(4)),
    )


def fmt(vals):
    return " ".join(f"{float(z):.7f}" for z in vals)


def line(name, rows, key, relax=False):
    if not rows:
        print(name, "empty")
        return
    a = audit(rows, key, relax)
    n = len({p.group for p in rows})
    div = 1000 if key == "distance" else 1
    print(
        name,
        key,
        len(rows),
        n,
        a.vary,
        a.move,
        a.span,
        *a.total,
        fmt(v / div for v in a.weighted),
    )


def report(panels):
    pool = e.build(panels)
    print(
        "timing panel screen group n join groups sortChanges win lose shared finish early late"
    )
    for panel, views in pool.items():
        for screen in ("all", "spaced"):
            for g, rows in e.slices(views[screen]):
                if g.startswith("-") or not rows:
                    continue
                v = timing_stats(rows)
                print("timing", panel, screen, g, *v[:6], fmt(v[6:]))
    print(
        "scope metric n groups vary movable span | total actual min mean max | group actual min mean max"
    )
    for panel, views in pool.items():
        for screen in ("all", "spaced"):
            name = panel + "/" + screen
            line(name, delays(views[screen], panels[panel]), "distance")
            old = parent(panels[panel], screen == "spaced")
            for key in ("outcome", "correct", "net"):
                for relax in (False, True):
                    line(name + ("/group" if relax else "/local"), old, key, relax)
            print(
                name,
                "free correct min max",
                *(sum(z) for z in zip(*(free(p.d, p.u) for p in old), strict=True)),
            )


if __name__ == "__main__":
    report(e.r.load(sys.argv[1])[0])
