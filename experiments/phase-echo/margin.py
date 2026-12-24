"""Post-score sensitivity to an edit of one interior timestamp."""

import sys
from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import echo as e
import scope as sc
import verify as v


def move(rows, key, d):
    ix = [i for i, x in enumerate(rows) if (x.rec, x.row) == key]
    if len(ix) != 1:
        raise ValueError("not unique")
    i = ix[0]
    x = rows[i]
    ts = list(x.t)
    ts[2] += d
    if not ts[1] < ts[2] < ts[3]:
        raise ValueError("noninterior edit")
    out = list(rows)
    out[i] = replace(x, t=tuple(ts))
    return out


def cross(before, after):
    def index(rows):
        return {(m.row, i): t for m in rows for i, t in enumerate(m.t, 1)}

    a = index(before)
    b = index(after)
    assert a.keys() == b.keys()

    def direction(x, y):
        return int(x > y) - int(x < y)

    changes = []
    for i, j in combinations(sorted(a), 2):
        u = direction(a[i], a[j])
        z = direction(b[i], b[j])
        if i[0] != j[0] and u != z:
            changes.append((i, j, u, z))
    return changes


def contrasts(rows, variants):
    wt = sc.weights(rows)
    original = e.saving(rows)
    out = []
    for j in (0, 4, 5):
        gains = [
            sum(
                h
                * (
                    v0.loss[1]
                    - abs(
                        v0.truth
                        - v.pred(v0, -v0.t.s if v0.t.key in altered else v0.t.s)
                    )
                )
                for v0, h in zip(rows, wt)
            )
            for altered, flags in variants
            if flags[j]
        ]
        val = original - F(sum(gains), len(gains))
        out.extend([len(gains), e.ms(val)])
        if j == 0:
            assert val == sc.specific(rows)[0]
    return out


def explain(w, variants, marks):
    bad = [u for u, f in variants if not f[3]]
    if not bad:
        print("no blocked vectors")
        return
    print(
        "order-blocked",
        len(bad),
        "intersection",
        sorted(set.intersection(*bad)),
        "union",
        sorted(set.union(*bad)),
    )
    for rec in sorted({k[0] for k in bad[0]}):
        old = [m for m in marks if m.rec == rec]
        moves = [x.t for x in w if x.t.key in bad[0] and x.t.rec == rec]
        print(
            "first blocked edit",
            rec,
            [(t.first, t.row) for t in moves],
            "pairs and before/after signs",
            cross(old, v.changes(old, moves)),
        )


def run(name, start, marks, train, reference):
    rec = "sw133b002_8905"
    key = (rec, start)

    def delta(m):
        series = {x.row: x.t for x in m if x.rec == rec}
        return series[start][2] - series[start + 1][1]

    assert delta(marks) == 35

    def reconstruct(current):
        tests = [t for t in e.build(current)[0] if t.rec[2:6] not in v.EARLY]
        lookup = {(z.rec, z.row): z for z in current}
        p = {t.key: e.fit(t, train) for t in tests}
        assert len(p) == len(tests)
        y = {t.key: e.outcome(lookup[t.key]) for t in tests}
        data = e.errors(
            [(t, p[t.key], y[t.key]) for t in tests if isinstance(y[t.key], int)]
        )
        return {
            t.key: (t.s, t.close, p[t.key].own, p[t.key].base, y[t.key]) for t in tests
        }, data

    zero, w = reconstruct(marks)
    assert w == reference["all"]
    scored = {x.t.key for x in w}
    print(
        name,
        "A3-B2 us",
        delta(marks),
        "clean rows, gain vs shared and vs rotation (ms)",
        len(reference["clean"]),
        e.ms(e.saving(reference["clean"]), sc.specific(reference["clean"])[0]),
    )
    print(
        "edit A3-B2; changes: issued sign scored near own shared truth; gain (ms); n and real-minus-mean vs inventory, core+order, screen+order"
    )
    for d in (-1000, -100, -36, -35, -34, 0, 34, 35, 36, 100, 1000):
        current = move(marks, key, d)
        z, rows = reconstruct(current)
        assert delta(current) == 35 + d
        n = [
            sum(z[k][j] != zero[k][j] for k in zero.keys() & z.keys()) for j in range(5)
        ]
        counts = [
            len(z.keys() ^ zero.keys()),
            n[0],
            len(scored ^ {x.t.key for x in rows}),
            *n[1:],
        ]
        variants, _ = v.alternatives(rows, current)
        print(
            d, delta(current), *counts, e.ms(e.saving(rows)), *contrasts(rows, variants)
        )
        if d == 0:
            explain(rows, variants, current)


if __name__ == "__main__":
    panels, _ = e.r.load(sys.argv[1])
    res = e.tables(panels)
    raw, _ = v.audit(panels["S01"])
    train = [(t, y) for t, y in raw if t.rec[2:6] in v.EARLY and type(y) is int]
    for name, idx in [("S01", 3758), ("S19A", 3851)]:
        run(name, idx, panels[name], train, res[name])
