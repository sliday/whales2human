"""Exact local waiting-time reassignment, NOT a forecast or a retimed record."""

import sys
from collections import defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handoff as h


def margins(limits, gaps):
    n = len(limits)
    if len(gaps) != n:
        raise ValueError("different sizes")
    mat = [[F(0)] * n for _ in limits]
    free = [F(1)] * n
    for used, i in enumerate(sorted(range(n), key=lambda k: -limits[k])):
        eligible = [j for j, gap in enumerate(gaps) if gap > limits[i]]
        left = len(eligible) - used
        if left <= 0:
            raise ValueError("no assignment")
        for j in eligible:
            mat[i][j] = free[j] / left
            free[j] -= mat[i][j]
        assert sum(mat[i]) == 1
    assert not any(free)
    return mat


@dataclass(frozen=True)
class Window:
    case: h.Case
    pattern: str
    key: tuple
    rival: int | None
    prob: F | None = None

    @property
    def anchor(self):
        return self.case.q.c.i

    @property
    def age(self):
        return self.case.q.a.end - self.case.q.c.t

    @property
    def event(self):
        return self.case.result == "C"

    def hit(self, gap):
        t = self.case.q.c.t + gap
        a = self.case.q.a
        return a.end + 100000 <= t <= a.t + 8 * h.S and (
            self.rival is None or t < self.rival
        )


def reassign(blocks, waits):
    ids = sorted(blocks)
    limits = [max(w.age for w in blocks[k]) for k in ids]
    gaps = [waits[k] for k in ids]
    assert all(g > t for g, t in zip(gaps, limits, strict=True))
    for k, probs in zip(ids, margins(limits, gaps), strict=True):
        group = blocks[k]
        for gap, p in zip(gaps, probs, strict=True):
            if p:
                assert sum(w.hit(gap) for w in group) <= 1
        for w in group:
            assert w.hit(waits[k]) == w.event
            yield replace(
                w, prob=sum(p for gap, p in zip(gaps, probs, strict=True) if w.hit(gap))
            )


def build(recs):
    out = []
    for rec, seq in recs.items():
        for rows in h.split(seq):
            pos = {m.i: i for i, m in enumerate(rows)}
            assert len(pos) == len(rows)
            pools = defaultdict(lambda: defaultdict(list))
            waits = {}
            cases, _ = h.segment(rec, rows)
            for c in cases:
                q = c.q
                i = pos[q.a.i]
                roles = (q.a.role, q.b.role, q.c.role)
                pattern = "ABC"[roles.index(rows[i - 2].role)] + "BA"
                assert q.aba == (pattern == "ABA")
                key = (
                    rec,
                    rows[0].i,
                    roles,
                    i - pos[q.c.i] - 1,
                    (q.a.end - q.c.t) // h.S,
                )
                future = rows[i + 1 :]
                rival = next((m.t for m in future if m.role != q.c.role), None)
                w = Window(c, pattern, key, rival)
                times = [m.t for m in future if m.role == q.c.role]
                if not times:
                    assert not w.event
                    out.append(w)
                    continue
                if len(times) > 1 and times[0] == times[1] and w.hit(times[0] - q.c.t):
                    raise ValueError("ambiguous C")
                gap = times[0] - q.c.t
                assert waits.setdefault(w.anchor, gap) == gap
                pools[q.c.role][w.anchor].append(w)
            for blocks in pools.values():
                out.extend(reassign(blocks, waits))
    assert len(out) == len({w.case.q.a.i for w in out})
    return out


def paired(rows):
    bins = defaultdict(lambda: [[], []])
    for w in rows:
        if w.pattern != "CBA":
            bins[w.key][int(w.pattern == "BBA")].append(w)
    both = [(a, b) for a, b in bins.values() if a and b]
    dates = {a[0].case.group for a, _ in both}
    mass = sum(min(len(a), len(b)) for a, b in both)

    def rate(j):
        if not mass:
            return None
        return (
            sum(
                F(sum(w.event for w in pair[j]), len(pair[j])) * min(map(len, pair))
                for pair in both
            )
            / mass
        )

    return (
        len(both),
        len(dates),
        sum(len(a) for a, _ in both),
        sum(len(b) for _, b in both),
        mass,
        rate(0),
        rate(1),
    )


def tab(rows):
    ok = [w for w in rows if w.prob is not None]
    lost = [w for w in rows if w.prob is None]
    return (
        len(rows),
        sum(w.event for w in rows),
        len(lost),
        sum(w.event for w in lost),
        len(ok),
        len({w.anchor for w in ok}),
        sum(w.event for w in ok),
        sum(w.prob for w in ok),
        sum(0 < w.prob < 1 for w in ok),
    )


def display(rows):
    print("paired strata groups nABA nBBA mass rateABA rateBBA", *paired(rows))
    print("panel pattern n C lost lostC kept blocks actual expected flexible")
    panels = {
        "all": rows,
        "resolved": [w for w in rows if w.case.result not in h.UNRESOLVED],
        "spaced": [w for w in rows if w.case.spaced],
        "omit-061b": [w for w in rows if w.case.group != "061b"],
    }
    for g in sorted({w.case.group for w in rows}):
        panels[g] = [w for w in rows if w.case.group == g]
    for name, sel in panels.items():
        for pattern in ("total", "ABA", "BBA", "CBA"):
            part = [w for w in sel if pattern == "total" or w.pattern == pattern]
            *counts, e, m = tab(part)
            print(name, pattern, *counts, f"{float(e):.6f}", m)


if __name__ == "__main__":
    for path in h.inputs(sys.argv[1]):
        print(path.name)
        display(build(h.load(path)))
