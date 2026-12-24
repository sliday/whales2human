"""Second calculation from the shared, hash-verified marks. Run with assertions."""

import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction as F
from itertools import groupby, pairwise
from math import dist, exp, log
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import challenge as ch
import entry as e
import schedule as s


def certify(cost, cols, maximum):
    # Derive dual column prices by difference constraints for any proposed optimum.
    n = len(cost)
    assert sorted(cols) == list(range(n))
    sign = -1 if maximum else 1
    v = [0] * n
    for _ in range(n):
        last = v.copy()
        for row, j in zip(cost, cols, strict=True):
            for k, x in enumerate(row):
                v[k] = min(v[k], v[j] + sign * (x - row[j]))
        if last == v:
            break
    u = [min(sign * x - v[k] for k, x in enumerate(row)) for row in cost]
    value = sum(cost[i][j] for i, j in enumerate(cols))
    assert sum(u) + sum(v) == sign * value
    return value


def kernel(d):
    return tuple(
        max(0, 120000 - abs(d - j)) / 120000 for j in range(80000, 500000, 120000)
    )


def altbits(d, u, l):
    return 0 < d < 2 * l, 0 < u < 2 * l


def chronology(marks):
    assert len(marks) == len({(m.rec, m.row) for m in marks})
    for rec, g in groupby(
        sorted(marks, key=lambda m: (m.rec, m.t[0], m.row)), key=lambda m: m.rec
    ):
        seq = list(g)
        times = [m.t[0] for m in seq]
        yield (
            rec,
            seq,
            times,
            {t for t in times if bisect_right(times, t) - bisect_left(times, t) > 1},
        )


def span(m, now):
    t = m.t[: bisect_right(m.t, now)]
    if len(t) < 3 or t[-1] + 600000 > now:
        return None
    if not all(x + 20000 <= y <= x + 600000 for x, y in pairwise(t)):
        return None
    return t[-1] - t[0]


def history(p, q, a, now):
    if p.role == q.role or a.role not in {p.role, q.role}:
        return "roles"
    if not p.start + 20000 <= q.start <= p.start + 500000:
        return "lag"
    if not q.start + 1000000 <= a.start <= q.start + 8000000:
        return "between"
    u, v = sorted([p, q], key=lambda z: z.role != a.role)
    pa, pb = span(u, now), span(v, now)
    if None in (pa, pb):
        return "history"
    return e.X(
        a.rec, a.row, a.role, v.role, pa, pb, v.start - u.start, a.start - v.start
    )


def rebuild(marks):
    issues = []
    when = {}
    n = 0
    rejected = Counter()
    for _, seq, times, ties in chronology(marks):
        free = 0
        for i in range(len(seq) - 2):
            n += 1
            p, q, a = seq[i : i + 3]
            now = a.start
            x = "tie" if ties.intersection(times[i : i + 3]) else history(p, q, a, now)
            cropped = [
                replace(m, t=tuple(t for t in m.t if t <= now), complete=False)
                for m in (p, q, a)
            ]
            assert (
                e.decide(cropped, {t for t in ties if t <= now})
                == e.decide((p, q, a), ties)
                == x
            )
            if isinstance(x, str):
                rejected[x] += 1
                continue
            keep = i >= free
            if keep:
                free = i + 4
            j = bisect_right(times, now)
            y = 0
            if j == len(times):
                why = "end"
            elif times[j] in ties:
                why = "tie"
            elif seq[j].role != x.b:
                why = "other"
            elif times[j] < now + 20000:
                why = "early"
            elif times[j] > now + 500000:
                why = "late"
            else:
                why = "join"
                lag = times[j] - now
                y = 1 + min(3, (lag - 20000) // 120000)
                when[x.rec, x.row] = lag
            issues.append(e.Case(x, keep, y, why))
    out, bad = e.collect(marks)
    assert (
        n == len(out) + sum(bad.values())
        and bad == rejected
        and len(issues) == len(out) == len({(z.x.rec, z.x.row) for z in out})
    )
    assert issues == out and len(when) == sum(z.y > 0 for z in issues)
    return issues, when, n


def group(tag):
    if tag in ("078a", "085a"):
        return "078a"
    return "133b" if tag == "134a" else tag


def dual(marks):
    windows = []
    pairs = []
    edges = []
    starts = []
    for rec, seq, times, ties in chronology(marks):
        last = {}
        free = 0
        for i, m in enumerate(seq):
            starts.append(
                (rec, m.row, m.start in ties, i > 0 and times[i - 1] == m.start)
            )
            if m.role in last:
                end = last[m.role]
                edges.append((end > m.start) - (end < m.start))
            last[m.role] = m.t[-1]
        for i in range(len(seq) - 3):
            p, q, a, b = seq[i : i + 4]
            lag = b.start - a.start
            if ties.intersection(times[i : i + 4]):
                x = "tie"
            elif a.role == b.role or {a.role, b.role} != {p.role, q.role}:
                x = "roles"
            elif not 20000 <= lag <= 500000:
                x = "lag"
            else:
                x = history(p, q, a, b.start)
            if isinstance(x, str):
                windows.append(x)
                continue
            keep = i >= free
            if keep:
                free = i + 4
            flag = None
            if all(
                t.complete
                and len(t.t) >= 3
                and all(20000 <= j - k <= 600000 for k, j in pairwise(t.t))
                for t in (a, b)
            ):
                u = (a.t[-1] - b.t[-1]) + lag
                block = (rec, a.role, b.role, p.role == a.role)
                pairs.append(
                    (
                        (rec, b.row),
                        keep,
                        ch.Pair(group(rec[2:6]), block, x.pa - x.pb, u, lag),
                    )
                )
                flag = altbits(x.d, u, lag)
            windows.append((x.pa, x.pb, keep, flag))
    return (starts, edges, windows), pairs


def verify_schedule(marks, moves):
    signature, before = dual(marks)
    after = [
        replace(m, t=tuple(j + moves.get((m.rec, m.row), 0) for j in m.t))
        for m in marks
    ]
    check, new = dual(after)
    assert signature == check and len(new) == len(before)
    blocks = defaultdict(list)
    used = set()
    for (k, t, p), (j, tt, q) in zip(before, new, strict=True):
        assert k == j and tt == t and q == replace(p, lag=p.lag + moves.get(k, 0))
        blocks[p.block].append((p, q.lag))
        used.add(k)
    assert len(used) == len(before) and moves.keys() <= used
    for entries in blocks.values():
        n = len(entries)
        available = defaultdict(list)
        mat = []
        cols = []
        for i, (p, _) in enumerate(entries):
            available[p.lag].append(i)
        for p, changed in entries:
            assert available[changed]
            cols.append(available[changed].pop())
            scores = []
            for q, _ in entries:
                dist = abs(q.lag - p.lag)
                ok = altbits(p.d, p.u, p.lag) == altbits(p.d, p.u, q.lag)
                scores.append(
                    (n + 1) * (dist >= 50000) + (dist != 0) if ok else -((n + 2) ** 2)
                )
            assert scores[cols[-1]] >= 0
            mat.append(scores)
        certify(mat, cols, True)
    return sum(abs(v) >= 50000 for v in moves.values()), len(moves)


def probs(base, features):
    values = [
        base[0],
        *(p * exp(log(2) * f) for p, f in zip(base[1:], features, strict=True)),
    ]
    return tuple(v / sum(values) for v in values)


def reference(x, data, both):
    def rank(c):
        z = c.x
        d = F(abs(x.age - z.age), 1000000) + F(abs(x.pb - z.pb), 200000)
        if both:
            d += F(abs(x.h - z.h), 150000) + 2 * (x.h * z.h < 0)
        return d, z.rec, z.row

    neighbors = sorted(data, key=rank)[:36]
    return [
        (1 + sum(c.y == i for c in neighbors)) / (5 + len(neighbors)) for i in range(5)
    ]


def features(d):
    return [1.5 * z - 0.5 for z in kernel(d)]


def terms(p, y):
    return (
        -log(p[y]),
        -log(sum(p[1:]) if y else p[0]),
        -log(p[y] / sum(p[1:])) if y else 0.0,
    )


def verify_rows(rows, cases, train):
    assert [t.c for t in rows] == cases
    counts = Counter(group(z.x.rec[2:6]) for z in cases)
    total = 0
    ts = [0.0] * 4
    changes = []
    for t in rows:
        c = t.c
        x = c.x
        y = c.y
        assert x.group == group(x.rec[2:6])
        w = 1 / (len(counts) * counts[x.group])
        d = x.pa - x.pb
        base = reference(x, train, True)
        alts = {
            "shared": base,
            "target": reference(x, train, False),
            "finish": probs(base, features(d)),
            "reverse": probs(base, features(-d)),
            "rank": probs(base, [1 if d > 0 else -0.5] * 4),
            "lag": probs(base, features(abs(x.h))),
        }
        for k, p in alts.items():
            assert dist(t.pred[k], p) < 1e-12 and dist(t.losses[k], terms(p, y)) < 1e-12
        assert (
            abs(
                t.kl
                - sum(a * log(a / b) for a, b in zip(alts["finish"], base, strict=True))
            )
            < 1e-12
        )
        donors = [
            z.x.pa
            for z in cases
            if z.x.rec == x.rec and z.x.a == x.a and z.x.b == x.b and z.x.h * x.h > 0
        ]
        laws = [probs(base, features(u - x.pb)) for u in donors]
        assert t.vary == (min(donors) != max(donors)) and t.move == (
            min(laws) != max(laws)
        )
        rotated = [
            sum(v) / len(v) for v in zip(*(terms(p, y) for p in laws), strict=True)
        ]
        assert dist(t.losses["rotate"], rotated) < 1e-12
        total += w * log(alts["finish"][y] / base[y])
        early = probs(base, sorted(features(d), reverse=True))
        late = probs(base, sorted(features(d)))
        vals = [terms(p, y)[2] for p in (base, alts["finish"], early, late)]
        assert dist(vals, ch.timing(base, d, y)[:4]) < 1e-12
        for i, v in enumerate(vals):
            ts[i] += w * v
        if y and early != alts["finish"]:
            changes.append(vals[2] - vals[1])
    if not rows:
        return
    assert abs(e.gain(rows) - total) < 1e-12
    actual = ch.timing_stats(rows)
    assert dist(actual[6:], ts) < 1e-12 and actual[3:6] == (
        len(changes),
        sum(v > 1e-12 for v in changes),
        sum(v < -1e-12 for v in changes),
    )


def verify_bounds(rows, key, relax):
    groups = Counter(p.group for p in rows)
    blocks = defaultdict(list)
    for p in rows:
        blocks[p.group, None if relax else p.block].append(p)
    totals = [0] * 4
    rates = [F(0)] * 4
    vary = move = span = 0
    for (g, _), part in blocks.items():
        n = len(part)
        cost = []
        if len({x.lag for x in part}) > 1:
            vary += n
        for p in part:
            row = []
            for q in part:
                if key == "distance":
                    row.append(abs(q.lag - p.d))
                    continue
                a = abs(q.lag - p.d) < q.lag
                b = abs(q.lag - p.u) < q.lag
                row.append(
                    {
                        "outcome": int(b),
                        "correct": int(a == b),
                        "net": int(a == b) - int((p.d > 0) == b),
                    }[key]
                )
            cost.append(row)
            move += max(row) != min(row)
        assert cost == ch.matrix(part, key)
        observed = sum(cost[i][i] for i in range(n))
        mean = F(sum(sum(z) for z in cost), n)
        low, high = [certify(cost, ch.assignment(cost, b), b) for b in (False, True)]
        if low < high:
            span += n
        for i, v in enumerate((observed, low, mean, high)):
            totals[i] += v
            rates[i] += F(v, groups[g] * len(groups))
    assert ch.audit(rows, key, relax) == ch.Summary(
        vary, move, span, tuple(totals), tuple(rates)
    )
    return tuple(totals)


def main(panels):
    early = {"106a", "114b", "119a", "061b", "078a", "085a", "090a"}
    pool = e.build(panels)
    train = [c for c in rebuild(panels["S01"])[0] if c.x.rec[2:6] in early]
    assert len(train) == 288
    for name, marks in panels.items():
        all_cases, when, n = rebuild(marks)
        tests = [v for v in all_cases if v.x.rec[2:6] not in early]
        print(name, "prefixes", n, "eligible", len(all_cases), "test", len(tests))
        old = dual(marks)[1]
        for mode, part in [
            ("all", tests),
            (
                "observed",
                [v for v in tests if v.why in {"join", "other", "late", "early"}],
            ),
            ("spaced", [v for v in tests if v.keep]),
        ]:
            rows = pool[name][mode]
            verify_rows(rows, part, train)
            if mode == "observed":
                continue
            joins = [
                ch.Pair(
                    group(v.x.tag),
                    (v.x.rec, v.x.a, v.x.b, v.x.h > 0),
                    v.x.pa - v.x.pb,
                    None,
                    when[v.x.rec, v.x.row],
                )
                for v in part
                if v.y
            ]
            assert joins == ch.delays(rows, marks)
            verify_bounds(joins, "distance", False)
            duals = [p for _, keep, p in old if mode == "all" or keep]
            assert duals == ch.parent(marks, mode == "spaced")
            for key in ("correct", "outcome", "net"):
                for relax in (False, True):
                    verify_bounds(duals, key, relax)
            print(
                mode,
                "joins",
                len(joins),
                "dual",
                len(duals),
                "correct",
                sum(a == b for a, b in (altbits(p.d, p.u, p.lag) for p in duals)),
            )
        moves = s.replay(marks)
        print("dual-certified witness", *verify_schedule(marks, moves))
    print(
        "prefixes, screens, probabilities, losses, lag assignments and timeline certificates OK"
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("verification needs assertions")
    main(e.r.load(sys.argv[1])[0])
