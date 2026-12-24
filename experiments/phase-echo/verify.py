"""Independent prefix, fit, loss and slope checks plus full-vector sensitivity."""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import fields, replace
from fractions import Fraction as F
from heapq import nsmallest
from itertools import groupby, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import echo as e
import scope as sc

EARLY = ("106a", "114b", "119a", "061b", "078a", "085a", "090a")
LEVELS = ("inventory", "core", "screen", "order-only", "core+order", "screen+order")


def group(t):
    g = t.rec[2:6]
    return "133b" if g == "134a" else g


def diff(t):
    return [t[i] - t[i - 1] for i in range(1, len(t))]


def valid(x):
    return 20000 <= x <= 600000


def see(a, b, tied):
    if tied:
        return "tie"
    if a.role == b.role:
        return "role"
    lag = b.t[0] - a.t[0]
    if lag < 20000 or lag > 500000:
        return "lag"
    w = diff(b.t[:3])
    if len(w) != 2 or not all(map(valid, w)):
        return "B"
    end = b.t[2]
    k = bisect_right(a.t, end)
    g = diff(a.t[:k])
    if k < 3 or not all(map(valid, g)):
        return "A"
    if a.t[k - 1] < end - 300000 or a.t[k - 1] > end - 20000:
        return "age"
    close = (
        min(abs(u - v) for u in a.t[:k] for v in b.t[:3]) <= 2000
        or max(abs(g[i] - w[i]) for i in (0, 1)) <= 2000
    )
    return e.Cue(
        b.rec,
        a.row,
        b.row,
        (a.role, b.role),
        end,
        lag,
        end - a.t[k - 1],
        k,
        *w,
        *g[-2:],
        close,
    )


def future(b):
    if len(b.t) < 4:
        return "missing"
    gap = diff(b.t[:4])[-1]
    return gap if valid(gap) else "invalid"


def audit(panel):
    assert len({(t.rec, t.row) for t in panel}) == len(panel)
    rows = []
    rejections = Counter()
    n = 0
    for rec, m in groupby(
        sorted(panel, key=lambda t: (t.rec, t.t[0], t.row)), lambda t: t.rec
    ):
        marks = list(m)
        freq = Counter(t.t[0] for t in marks)
        ties = {k for k in freq if freq[k] != 1}
        for i in range(1, len(marks)):
            n += 1
            b = marks[i]
            a = marks[i - 1]
            t = see(a, b, max(freq[a.start], freq[b.start]) > 1)
            end = b.t[min(len(b.t) - 1, 2)]

            def crop(z, end=end):
                return replace(z, t=z.t[: bisect_right(z.t, end)], complete=False)

            assert (
                e.issue(a, b, ties)
                == t
                == e.issue(crop(a), crop(b), {x for x in ties if x <= end})
            )
            if isinstance(t, str):
                rejections[t] += 1
            else:
                assert e.outcome(b) == future(b)
                rows.append((t, future(b)))
    accepted, d = e.build(panel)
    assert d == rejections and len(accepted) == len(rows) == n - sum(d.values())
    assert (
        len({v.key for v in accepted}) == len(rows) and [t for t, y in rows] == accepted
    )
    return rows, n


def refit(t, train):
    def dist(z):
        q = z[0]
        lo, hi = sorted((t.u, t.v))
        u, v = sorted((q.u, q.v))
        own = abs(q.x - t.x) + abs(q.y - t.y)
        full = (
            own
            + F(abs(lo - u) + abs(hi - v), 2)
            + F(abs(t.age - q.age) + abs(t.lag - q.lag), 4)
            + 50000 * abs(q.k - t.k)
        )
        return own, full, q.rec, q.row

    d = [(dist(z), z) for z in train]

    def nearest(i):
        return [v for _, v in nsmallest(25, d, key=lambda a: (a[0][i], *a[0][2:]))]

    short = nearest(0)
    both = nearest(1)
    sign = sum((1 if q.u < q.v else -1 if q.u > q.v else 0) for q, _ in both)
    return e.Fit(
        sorted(y for _, y in short)[12],
        sorted(y for _, y in both)[12],
        F(sign, 25),
        F(min(abs(t.u - t.v), 80000), 8),
    )


def pred(v, sign):
    return min(max(v.p.base + (sign - v.p.mean) * v.p.scale, 20000), 600000)


def check_rows(test, train, results):
    fit = {t.key: refit(t, train) for t, y in test}
    assert len(fit) == len(test)
    for t, y in test:
        assert fit[t.key] == e.fit(t, train) and t.group == group(t)
    ordered = sorted(test, key=lambda v: (v[0].rec, v[0].end, v[0].row))
    ends = {}
    spaced = []
    for t, y in ordered:
        if t.rec in ends and ends[t.rec] > t.end:
            continue
        spaced.append((t, y))
        ends[t.rec] = t.end + 1000000
    for label, selection in [
        ("all", test),
        ("space", spaced),
        ("age", [(t, y) for t, y in test if t.age >= 100000]),
        ("clean", [(t, y) for t, y in test if not t.close]),
    ]:
        assert [t for t, y in selection] == e.screen([t for t, y in test], label)
        ready = [(t, y) for t, y in selection if type(y) is int]
        out = results[label]
        assert len(out) == len(ready) == len({v.t.key for v in out})
        for (t, y), v in zip(ready, out):
            assert v.t == t and v.truth == y and v.p == fit[t.key]
            p = v.p
            s = (t.v > t.u) - (t.v < t.u)
            assert t.s == s
            pool = [
                z.s
                for z, _ in ready
                if (z.rec, z.k, z.roles) == (t.rec, t.k, t.roles) and z.s and s
            ] or [0]
            assert v.move == (min(pool) < max(pool))
            errs = [
                abs(y - i)
                for i in [
                    p.own,
                    p.base,
                    pred(v, s),
                    t.y,
                    max(20000, min(600000, p.base - (s - p.mean) * p.scale)),
                    pred(v, -s),
                ]
            ]
            assert v.loss == (
                *errs,
                F(sum(abs(y - pred(v, h)) for h in pool), len(pool)),
            )
        for omit in {None} | {group(v.t) for v in out}:
            w = [v for v in out if group(v.t) != omit]
            counts = Counter(group(v.t) for v in w)
            if w:
                for j, x in enumerate(e.losses(w)):
                    assert x == sum(
                        F(v.loss[j], counts[group(v.t)] * len(counts)) for v in w
                    )
                    assert e.losses(w, False)[j] == F(sum(v.loss[j] for v in w), len(w))


def slope(cases):
    # Integrate the derivative of gain up to each exact kink.
    events = defaultdict(F)
    rate = F(0)
    for base, y, d, h in cases:
        if not d:
            continue
        wall = 600000 if d > 0 else 20000
        limit = F(wall - base, d)
        if not limit:
            continue
        k = F(y - base, d)
        speed = abs(d) * h
        if k > 0:
            rate += speed
            events[k] -= 2 * speed
        else:
            rate -= speed
        events[limit] += speed
    prev = gain = best = where = F(0)
    for k, delta in sorted(events.items()):
        gain += (k - prev) * rate
        rate += delta
        prev = k
        if gain > best:
            best = gain
            where = k
    assert rate == 0
    return best, where


def changes(marks, flips):
    positions = {q.first: q.k for q in flips}
    assert len(positions) == len(flips)
    out = []
    for m in marks:
        if m.row not in positions:
            out.append(m)
            continue
        k = positions[m.row]
        ts = list(m.t)
        ts[k - 2] = ts[k - 3] + diff(ts[:k])[-1]
        out.append(replace(m, t=tuple(ts)))
    return out


def signature(marks):
    order = sorted((t, m.row, j) for m in marks for j, t in enumerate(m.t))
    ranks = {
        (row, j): rank
        for rank, (_, g) in enumerate(groupby(order, lambda v: v[0]))
        for _, row, j in g
    }
    seq = sorted(marks, key=lambda t: (t.t[0], t.row))
    starts = [m.start for m in seq]
    rows = []
    for i, b in enumerate(seq[1:]):
        a = seq[i]
        t = see(a, b, starts.count(a.start) > 1 or starts.count(b.start) > 1)
        rows.append((b.row, t, None if isinstance(t, str) else future(b)))
    return ranks, rows


def compare(original, changed, flipped):
    ranks, old = original
    updated, new = changed
    detail = []
    core = screen = True
    for (i, x, y), (j, q, z) in zip(old, new, strict=True):
        assert i == j
        if type(x) is str or type(q) is str:
            if x != q:
                detail.append((i, "eligibility"))
                core = False
            continue
        if x.key in flipped:
            x = replace(x, u=x.v, v=x.u)
        if y != z:
            detail.append((i, "outcome"))
            core = False
        for f in fields(x):
            if getattr(x, f.name) != getattr(q, f.name):
                detail.append((i, f.name))
                if f.name == "close":
                    screen = False
                else:
                    core = False
    same = ranks == updated
    if not same:
        detail.append(("order", min(k for k in ranks if ranks[k] != updated[k])))
    return (
        True,
        core,
        core and screen,
        same,
        core and same,
        core and same and screen,
    ), detail


def alternatives(w, marks):
    # Independent global binary cube, not a product of per-excerpt counts.
    by = defaultdict(list)
    for m in marks:
        by[m.rec].append(m)
    ix = [v.t for v in w if v.move]
    assert len(ix) <= 16
    initial = {t.rec: signature(by[t.rec]) for t in ix}
    all_sets = []
    first = None
    for bits in product((False, True), repeat=len(ix)):
        edits = [t for t, b in zip(ix, bits) if b]
        if any(sum(q.s for q in edits if q.block == t.block) for t in edits):
            continue
        flags = [True] * len(LEVELS)
        flipped = {t.key for t in edits}
        for rec in sorted({t.rec for t in edits}):
            moves = [t for t in edits if t.rec == rec]
            altered = changes(by[rec], moves)
            ok, why = compare(initial[rec], signature(altered), flipped)
            flags = [i and j for i, j in zip(flags, ok)]
            if first is None and why:
                first = (rec, [(t.first, t.row) for t in moves], why)
        all_sets.append((flipped, flags))
    assert all_sets and not all_sets[0][0]
    return all_sets, first


def investigate(w, marks):
    candidates, first = alternatives(w, marks)
    reference = sc.arrangements(w, marks)[0]
    print("first constraint conflict", first)
    for omit in [None] + sorted({group(v.t) for v in w}):
        z = [v for v in w if group(v.t) != omit]
        if not z:
            continue
        counts = Counter(group(v.t) for v in z)
        wt = [F(1, len(counts) * counts[group(v.t)]) for v in z]
        cases = [
            (v.p.base, v.truth, (v.t.s - v.p.mean) * v.p.scale, h)
            for v, h in zip(z, wt)
        ]
        assert slope(cases) == sc.peak(z)
        keys = {v.t.key for v in z}
        observed = sum(h * v.gain for v, h in zip(z, wt))
        assert observed == e.saving(z)

        def contribution(v, h):
            a = pred(v, -v.t.s)
            b = pred(v, v.t.s)
            return h * (abs(v.truth - a) - abs(v.truth - b)), h * abs(a - b)

        diff_by = {v.t.key: contribution(v, h) for v, h in zip(z, wt)}
        for j, label in enumerate(LEVELS):
            # Each inventory block belongs to one group; projection drops whole factors.
            bags = {frozenset(u & keys) for u, ok in candidates if ok[j]}
            shifts = [sum(diff_by[key][0] for key in s) for s in bags]
            offset = F(sum(shifts), len(bags))
            cap = F(sum(diff_by[key][1] for s in bags for key in s), len(bags))
            assert abs(offset) <= cap
            lo = observed - max(shifts)
            hi = observed - min(shifts)
            if j == 0:
                assert (offset, cap) == sc.specific(z)
            if omit is None and j in (0, 2, 5):
                assert reference[{0: 0, 2: 1, 5: 2}[j]] == (
                    len(bags),
                    len(set().union(*bags)),
                    max(map(len, bags)),
                    lo,
                    hi,
                )
            print(
                omit or "all",
                label,
                len(bags),
                e.ms(observed, observed - offset, offset, cap, lo, hi),
            )


def verify(panels):
    all_rows = {}
    total = 0
    for name, marks in panels.items():
        rows, n = audit(marks)
        total += n
        all_rows[name] = rows
        print(name, "prefixes issued", n, len(rows))
    train = [
        (t, y) for t, y in all_rows["S01"] if t.rec[2:6] in EARLY and type(y) is int
    ]
    results = e.tables(panels)
    for name, raw in all_rows.items():
        test = [(t, y) for t, y in raw if t.rec[2:6] not in EARLY]
        check_rows(test, train, results[name])
        print(name, "test issues", len(test), "fits and screens match")
        print("omitted level vectors actual mean difference bound min max (ms)")
        investigate(results[name]["all"], panels[name])
    print(
        "checked",
        total,
        "prefixes including rejects; exact fits, losses, slopes and schedules agree",
    )


if __name__ == "__main__":
    verify(e.r.load(sys.argv[1])[0])
