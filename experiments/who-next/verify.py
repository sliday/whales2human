"""Rebuild recorded decisions and controls from both source files; no outcome fitting."""

import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import comb
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import choose as c
import streak as s


class Row(NamedTuple):
    i: int
    t: int
    role: int
    x: int
    y: int


def index(xs, key):
    d = {}
    for x in xs:
        k = key(x)
        if k in d:
            raise ValueError("duplicate identifier")
        d[k] = x
    return d


def clip(r, t):
    if r.t + r.x > t:
        return r._replace(x=0, y=0)
    if r.t + r.x + r.y > t:
        return r._replace(y=0)
    return r


def raw(path):
    recs = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        head = next(reader)
        cols = [head.index(k) for k in ("REC", "Whale", "TsTo", "ICI1", "ICI2")]
        for i, values in enumerate(reader, 2):
            rec, role, *rest = [values[k] for k in cols]
            if rec[2:6] in c.TAGS:
                t, x, y = [round(F(u) * 1000000) for u in rest]
                recs[rec].append(Row(i, t, int(role), x, y))
    for name, group in recs.items():
        segment = []
        for r in sorted(group, key=lambda a: (a.t, a.i)):
            if segment and r.t > segment[-1].t + 8000000:
                yield name, segment
                segment = []
            segment.append(r)
        yield name, segment


def valid(r):
    return min(r.x, r.y) >= 20000 and max(r.x, r.y) <= 600000


def sign(r):
    return 0 if r.x == r.y else (1 if r.x > r.y else -1)


def rebuild(rows, k):
    a = rows[k]
    if not valid(a):
        return "opening"
    if any(r.i != a.i and a.t <= r.t <= a.t + a.x + a.y for r in rows):
        return "busy"
    old = [r for r in rows if 0 < a.t - r.t <= 30000000]
    if any(count > 1 for count in Counter(r.t for r in old).values()):
        return "tie"
    last = {r.role: r for r in old if r.role != a.role}
    if len(last) < 2:
        return "short"
    b, d = sorted(last.values(), key=lambda r: -r.t)[:2]
    if not all(valid(clip(r, a.t - 1)) for r in (b, d)):
        return "reference"
    ids = (b.role, d.role)
    sizes = [2, 1]
    offsets = [0, 0]
    previous = recent = None
    for r in old:
        if r.role in ids:
            j = ids.index(r.role)
            sizes[j] += 1
            if previous == a.role:
                offsets[j] += 1
                recent = j
        previous = r.role
    if recent is not None:
        offsets[recent] += 2
    weights = (sizes[0] + offsets[0], sizes[1] + offsets[1])
    direction = 0
    if sign(b) * sign(d) == -1 and sign(a):
        direction = 1 if sign(a) == sign(b) else -1
    return b, d, direction, weights, tuple(sizes), recent == 1


def label(rows, k, b, d):
    a = rows[k]
    times = [r.t for r in rows if 0 < r.t - a.t <= 8000000]
    if not times:
        return "end", None
    time = min(times)
    next_rows = [r for r in rows if r.t == time]
    n = next_rows[0]
    if len(next_rows) > 1:
        return "tie", n.i
    if time < a.t + a.x + a.y + 100000:
        return "soon", n.i
    return {b.role: "B", d.role: "C", a.role: "self"}.get(n.role, "other"), n.i


def tilt(p, v):
    odds = p / (1 - p) * F(2) ** v
    return odds / (1 + odds)


def rebuild_all(path):
    audit = defaultdict(Counter)
    rebuilt = []
    cropped = 0
    for rec, rows in raw(path):
        tag = rec[2:6]
        count = audit[tag]
        count["total"] += len(rows)
        until = None
        pools = defaultdict(list)
        part = []
        marks = [c.Mark(r.i, r.role, r.t, r.x, r.y) for r in rows]
        for k, a in enumerate(rows):
            trial = rebuild(rows, k)
            # The scorer must not need any click history beyond the issue clock.
            stop = a.t + a.x + a.y if valid(a) else a.t
            prefix = [clip(r, stop) for r in rows if r.t <= stop]
            trimmed = [c.Mark(r.i, r.role, r.t, r.x, r.y) for r in prefix]
            full = c.issue(marks, k)
            assert full == c.issue(trimmed, k)
            cropped += 1
            if isinstance(trial, str):
                assert trial == full
                count[trial] += 1
                continue
            b, d, v, w, n, lc = trial
            count["issued"] += 1
            keep = until is None or a.t > until
            if keep:
                until = a.t + 8000000
            key = (a.role, b.role, d.role)
            pools[key].append(sign(a))
            part.append((k, b, d, v, w, n, lc, keep, key))
        for k, b, d, v, w, n, lc, keep, key in part:
            a = rows[k]
            result, target = label(rows, k, b, d)
            base = F(w[0], sum(w))
            pp = (
                F(2, 3),
                F(1 if lc else 2, 3),
                F(n[0], sum(n)),
                base,
                tilt(base, v),
                tilt(base, -v),
            )
            variants = [
                tilt(base, sign(b) * u if sign(b) * sign(d) == -1 else 0)
                for u in pools[key]
            ]
            loss = ()
            if result in ("B", "C"):
                y = int(result == "B")
                loss = (
                    *((y - p) ** 2 for p in pp),
                    sum((y - h) ** 2 for h in variants) / len(variants),
                )
            rebuilt.append(
                (
                    a.i,
                    (
                        rec,
                        (a.i, b.i, d.i),
                        key,
                        (sign(a), sign(b), sign(d)),
                        v,
                        w,
                        n,
                        lc,
                        keep,
                        pp,
                        target,
                        result,
                        len(set(variants)) > 1,
                        loss,
                    ),
                )
            )
    return rebuilt, audit, cropped


def path_hist(n):
    # A length-n binary word with k ones in r runs contains k-r adjacent pairs.
    h = Counter({0: 2})
    for k in range(1, n + 1):
        for r in range(1, min(k, n - k + 1) + 1):
            h[k - r] += 2 * comb(k - 1, r - 1) * comb(n - k + 1, r)
    return h


def verify_paths(data):
    seq = s.paths(data)
    lengths = list(map(len, seq))
    ref = {0: 1}
    for n in lengths:
        merged = Counter()
        for k, u in ref.items():
            for j, v in path_hist(n).items():
                merged[j + k] += u * v
        ref = merged
    assert ref == s.distribution(lengths)
    # Construct actual sign assignments that attain each predicted ceiling.
    for rule in (1, -1):
        want = {}
        for path in seq:
            for k, t in enumerate(path):
                a, b, d = t.q.marks
                for vertex, older, switch in [
                    (b, d, k % 2 == 0),
                    (a, d if t.result == "B" else b, k % 2 != 0),
                ]:
                    spec = (older, rule == 1 or switch)
                    assert want.setdefault(vertex, spec) == spec
        bits = {}
        for m in sorted(want, key=lambda x: x.t):
            base, flip = want[m]
            bits[m] = bits.get(base, 1) * (-1 if flip else 1)
        hits = 0
        for t in s.edges(data):
            a, b, d = [bits.get(m, 1) for m in t.q.marks]
            hits += b != d and rule * a == (b if t.result == "B" else d)
        assert hits == s.bounds(data)[0 if rule == 1 else 1]
    return len(seq)


def check(path):
    data, audit = c.panel(path)
    other, counts, cropped = rebuild_all(path)
    assert audit == counts and len(other) == len(data)
    index(data, lambda t: t.q.a.i)
    independent = index(other, lambda t: t[0])
    for t in data:
        q = t.q
        actual = (
            t.rec,
            tuple(m.i for m in q.marks),
            q.roles,
            q.signs,
            q.vote,
            q.weights,
            q.counts,
            q.last_c,
            q.spaced,
            q.probs(),
            t.target,
            t.result,
            t.movable,
            t.loss,
        )
        assert actual == independent[q.a.i][1], q.a.i
    checks = 0
    for items in (
        data,
        [t for t in data if t.tag in c.EARLY],
        [t for t in data if t.tag in c.LATE],
        [t for t in data if t.q.spaced],
        [t for t in data if all(abs(m.x - m.y) >= 2000 for m in t.q.marks)],
    ):
        for skip in (None, *sorted({t.group for t in items})):
            selected = [t for t in items if t.group != skip and t.loss]
            if not selected:
                continue
            group_n = Counter(t.group for t in selected)
            table = [F(0)] * 9
            for t in selected:
                w = F(1, len(group_n) * group_n[t.group])
                for j, e in enumerate(t.loss):
                    table[j] += w * e
                p, r = t.q.probs()[3:5]
                table[8] += w * (p - r) ** 2
            table[7] = (table[3] - table[4] + table[8]) / 2
            assert tuple(table) == c.metrics(selected)
            checks += 1
    n = verify_paths(data)
    verify_paths([t for t in data if t.tag != "061b"])
    print(
        path.name,
        "prefixes",
        cropped,
        "issues",
        len(data),
        "scored",
        sum(bool(t.loss) for t in data),
        "weight checks",
        checks,
        "paths",
        n,
        "ok",
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use standard Python, not optimized mode")
    for file in c.inputs(sys.argv[1]):
        check(file)
