"""Retrospective robustness to annotation, one missed link and the time gate."""

import itertools
import sys
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import turns as t


def allclips(panel):
    return (c for cs in panel.values() for c in cs)


def value(panel):
    return t.combine([t.aggregate(cs) for cs in panel.values()])


def change(c, links, data):
    answer = t.solve(links, data)
    scores = {
        "local": t.summary(data, None),
        "greedy": t.summary(data, t.greedy(links)),
        "whole": t.summary(data, answer.path),
    }
    return replace(c, links=links, data=data, answer=answer, scores=scores)


def bands(panel):
    all_edges = {
        c.rec: {
            (i, j): abs(u.t - v.t)
            for i, u in enumerate(c.a)
            for j, v in enumerate(c.b)
            if 20000 < abs(u.t - v.t) <= 3000000
        }
        for c in allclips(panel)
    }
    widths = {1500000, 3000000} | {
        d for links in all_edges.values() for d in links.values() if d > 1500000
    }
    cache = {}
    for w in sorted(widths):
        now = {k: [] for k in panel}
        for k, cs in panel.items():
            for c in cs:
                links = {e: d for e, d in all_edges[c.rec].items() if d <= w}
                if c.rec not in cache or cache[c.rec].links != links:
                    cache[c.rec] = change(c, links, t.steps(c.a, c.b, links))
                now[k].append(cache[c.rec])
        yield w, now, value(now)


def drops(panel):
    base = value(panel)[2]
    mass = {k: t.aggregate(cs).size for k, cs in panel.items()}
    ng = sum(n > 0 for n in mass.values())
    gains = []
    after = []
    for k, cs in panel.items():
        for c in cs:
            assert set(c.answer.path) == set(c.links)
            losses = Counter()
            for e, s in c.data.items():
                z = s.gain / (ng * mass[k])
                gains.append(z)
                losses[e] += z
                losses[t.pred(e)] += z
            after.extend(base - losses[e] for e in c.links)
    return (
        sum(min(x, 0) for x in gains),
        sum(max(x, 0) for x in gains),
        min(after),
        max(after),
    )


def parts(a, b):
    # Record = observed, expected, original panel weight.
    shared = a.keys() & b.keys()

    def net(x):
        return (x[0] - x[1]) * x[2]

    return (
        -sum(net(a[k]) for k in a.keys() - shared),
        sum(net(b[k]) for k in b.keys() - shared),
        sum((b[k][0] - a[k][0]) * a[k][2] for k in shared),
        sum((a[k][1] - b[k][1]) * a[k][2] for k in shared),
        sum((b[k][0] - b[k][1]) * (b[k][2] - a[k][2]) for k in shared),
    )


def ledger(panel):
    a = {}
    b = {}
    counts = {k: t.aggregate(cs).size for k, cs in panel.items()}
    ng = sum(n > 0 for n in counts.values())
    for day, cs in panel.items():
        for c in cs:
            for (i, j), s in c.data.items():
                calls = (c.a[i - 1], c.b[j - 1], c.a[i], c.b[j])
                key = (c.rec[:6], c.roles, *(u.t for u in calls))
                if key in a:
                    raise ValueError("ambiguous step")
                a[key] = (s.obs, s.ref, F(1, counts[day] * ng))
                b[key] = (
                    c.rec,
                    tuple(x.gaps for x in calls),
                    tuple(x.row for x in calls),
                )
    return a, b


def cut(rows):
    out = {}
    for rec, items in rows.items():
        ordered = sorted(items, key=lambda v: v[1].t)
        prev = ordered[0][1].t
        seq = 0
        for r, x in ordered:
            if x.t - prev > 8 * t.S:
                seq += 1
            name = rec + (":" + str(seq) if seq else "")
            out.setdefault(name, []).append((r, x))
            prev = x.t
    return out


def freeze(panel, original):
    # Reproduce the original sign pools even on tracks not selected originally.
    ref = {}
    for seq in original.values():
        for r in sorted({r for r, _ in seq}):
            track = sorted([x for k, x in seq if k == r], key=lambda x: x.t)
            for i, (s, v) in t.pools(track).items():
                ref[track[i].row] = (s, F(sum(v), len(v)), set(v), track[i - 1].row)
    out = {k: [] for k in panel}
    for k, cs in panel.items():
        for c in cs:
            data = {}
            for (i, j), step in c.data.items():
                a, x, u, p = ref[c.a[i].row]
                b, y, v, q = ref[c.b[j].row]
                assert (p, q, a * b) == (c.a[i - 1].row, c.b[j - 1].row, step.obs)
                data[i, j] = t.Step(
                    step.obs, x * y, len({r * s for r in u for s in v}) > 1
                )
            out[k].append(change(c, c.links, data))
    return out


LONG = "sw100b003"
SHORT = ("sw100b001_18335", "sw100b001_19048", "sw100b001_19092")


def exchange(main, retag):
    def table(items):
        keys = {(x.t, k, x.gaps): (k, x) for k, x in items}
        if len(keys) != len(items):
            raise ValueError("ambiguous section")
        return keys

    together = [item for rec in SHORT for item in retag[rec]]
    lookup = table(main[LONG])
    if lookup.keys() != table(together).keys():
        raise ValueError("not identical")
    gaps = [
        min(x.t for _, x in retag[y]) - max(x.t for _, x in retag[z])
        for z, y in itertools.pairwise(SHORT)
    ]
    if min(gaps) <= 8 * t.S:
        raise ValueError("spanning link possible")
    split = main.copy()
    del split[LONG]
    join = retag.copy()
    for rec in SHORT:
        if rec in split:
            raise ValueError("duplicate name")
        split[rec] = [lookup[key] for key in table(join.pop(rec))]
    if LONG in join:
        raise ValueError("duplicate name")
    join[LONG] = together
    return split, join, gaps


def pieces(rows, group):
    names = {"sw" + k for k in group.split("+")}
    return {
        rec: list(cut({rec: seq}).values())
        for rec, seq in sorted(rows.items())
        if rec[:6] in names
    }


def alternatives(rows, group):
    by = pieces(rows, group)
    n = sum(len(chunks) - 1 for chunks in by.values())
    choices = []
    for mask in range(1 << n):
        bit = 0
        new = {}
        for rec, chunks in by.items():
            seq = 0
            for i, chunk in enumerate(chunks):
                if i:
                    seq += int(bool(mask & (1 << bit)))
                    bit += 1
                new.setdefault(f"{rec}/{seq}", []).extend(chunk)
        assert list(cut(new).values()) == [p for chunks in by.values() for p in chunks]
        panel, _ = t.panel(new, (group,))
        a = value(panel)
        choices.append(a[2] if a else None)
    return choices


def envelope(rows):
    scores = {0: F()}
    for g in t.LATE:
        v = alternatives(rows, g)
        scores = {
            i * len(v) + j: val + x / len(t.LATE)
            for i, val in scores.items()
            for j, x in enumerate(v)
            if x is not None
        }
    return scores


def margin(a, b):
    return 10 * max(a, b) - 11 * min(a, b)


def trace(panel, other, other_panel):
    lookup = {c.rec: c.roles for c in allclips(other_panel)}
    entries, details = ledger(panel)
    for key, (obs, ref, w) in entries.items():
        if not obs:
            continue
        rec, gaps, ids = details[key]
        day, roles, *times = key
        print("nonzero", rec, roles, ids, obs, "ref", t.fmt(ref), "weight", w)
        spans = list(map(sum, gaps))
        print(
            "spans us",
            *spans,
            "signs",
            *[t.sign(spans[i], spans[i + 2]) for i in range(2)],
            "threshold slack x10 us",
            *[margin(spans[i], spans[i + 2]) for i in range(2)],
        )
        for role, onset, gap in zip(roles * 2, times, gaps, strict=True):
            hits = [
                (r, k, u)
                for r, seq in other.items()
                if r[:6] == day
                for k, u in seq
                if u.t == onset
            ]
            same = [(r, u.row, u.gaps, lookup.get(r)) for r, k, u in hits if k == role]
            print(
                "other view",
                role,
                onset,
                gap,
                "matching role/row/gaps/selected",
                same,
                "onset hits",
                len(hits),
            )


def range_summary(values):
    one = [x for k, x in values.items() if k.bit_count() == 1]
    seq = list(values.values())
    return (
        len(seq),
        sum(x < 0 for x in seq),
        seq.count(0),
        sum(x > 0 for x in seq),
        min(seq),
        max(seq),
        min(one),
        max(one),
    )


def nums(values):
    return " ".join(map(t.fmt, values))


def report(main, retag):
    p, q = [t.panel(rows, t.LATE)[0] for rows in (main, retag)]
    a, aa = ledger(p)
    b, bb = ledger(q)
    common = a.keys() & b.keys()
    print("common lost new", len(common), len(a) - len(common), len(b) - len(common))
    print(
        "among common: equal gaps, REC, reference, observed",
        sum(aa[k][1] == bb[k][1] for k in common),
        sum(aa[k][0] == bb[k][0] for k in common),
        sum(a[k][1] == b[k][1] for k in common),
        sum(a[k][0] == b[k][0] for k in common),
    )
    delta = parts(a, b)
    assert sum(delta) == value(q)[2] - value(p)[2]
    print(
        "delta lost new observed reference reweight | total",
        nums(delta),
        "|",
        t.fmt(sum(delta)),
    )
    opp = [(x - y) * w for x, y, w in b.values() if x < 0]
    assert len(opp) == 1
    print(
        "S19A zero opposing contribution",
        t.fmt(value(q)[2] - opp[0]),
        "omit 100b",
        t.fmt(value({g: cs for g, cs in q.items() if g != "100b"})[2]),
    )
    split, join, gaps = exchange(main, retag)
    print("100b exact bijection", len(main[LONG]), "onset gaps us", *gaps)
    for name, rows, base, cross, other, op in [
        ("S01", main, p, split, retag, q),
        ("S19A", retag, q, join, main, p),
    ]:
        print(name)
        trace(base, other, op)
        for label, data in [
            ("native", rows),
            ("exchange", cross),
            ("all-cuts", cut(rows)),
        ]:
            panel, _ = t.panel(data, t.LATE)
            print(
                label,
                "local greedy whole low high | original pools whole",
                nums(value(panel)),
                "|",
                t.fmt(value(freeze(panel, rows))[2]),
            )
            print("counts", t.line(t.aggregate(list(allclips(panel)))))
            if label != "all-cuts":
                for rec in (LONG, *SHORT):
                    if rec in data:
                        print(
                            rec,
                            "labels",
                            sorted(Counter(k for k, _ in data[rec]).items()),
                        )
        e = envelope(rows)
        summary = range_summary(e)
        n = sum(len(seq) - 1 for g in t.LATE for seq in pieces(rows, g).values())
        assert (
            e[0] == value(base)[2]
            and e[(1 << n) - 1] == value(t.panel(cut(rows), t.LATE)[0])[2]
        )
        print(
            "cuts total valid neg zero pos | all min max, one min max",
            n,
            1 << n,
            *summary[:4],
            "|",
            nums(summary[4:]),
        )
        print("delete any min max, drop one link min max", nums(drops(base)))
        print("gate us; local greedy whole min max; forced optional excluded")
        series = []
        for w, now, v in bands(base):
            g = t.aggregate(list(allclips(now)))
            print(w, nums(v), *g.support)
            series.append((w, v, g.support))
        print(
            "first nonforced",
            next((w for w, v, s in series if sum(s[1:])), None),
            "first both signs",
            next((w for w, v, s in series if v[3] < 0 < v[4]), None),
        )
        print(
            "overall extrema",
            nums([min(v[3] for _, v, _ in series), max(v[4] for _, v, _ in series)]),
        )


if __name__ == "__main__":
    report(*t.load(Path(sys.argv[1])))
