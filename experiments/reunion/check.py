"""Second CSV join and chronology, clipped prefixes, independent fit and loss check."""

from __future__ import annotations

import csv
import math
import runpy
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate, combinations, pairwise, takewhile
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.optimize import least_squares
from scipy.special import expit

m = runpy.run_path(str(Path(__file__).with_name("reunion.py")))
S = 10**6


def visible(t, g):
    return accumulate(takewhile(lambda d: d > 0, g), initial=t)


def crop(seq, z):
    out = []
    for u in seq:
        if u.t > z:
            break
        times = takewhile(lambda t: t <= z, visible(u.t, u.g))
        out.append(replace(u, g=tuple(b - a for a, b in pairwise(times))))
    return out


def similar(a, b):
    return max(
        Fraction(max(i, j), min(i, j)) for i, j in zip(a[:2], b[:2], strict=True)
    ) <= Fraction(11, 10)


class Mark(NamedTuple):
    rec: str
    line: int
    role: int
    time: int
    gaps: tuple
    label: str

    @property
    def length(self):
        return sum(self.gaps[:2])

    @property
    def valid(self):
        return (
            len(self.gaps) >= 2
            and 20000 <= min(self.gaps[:2]) <= max(self.gaps[:2]) <= 600000
        )


def read(file):
    def us(s):
        return int((Decimal(s or 0) * S).to_integral_value())

    with file.open(encoding="utf-8-sig") as f:
        data = csv.reader(f)
        h = next(data)
        for line, v in enumerate(data, 2):
            rec, r, t, n = [v[h.index(k)] for k in ("REC", "Whale", "TsTo", "nClicks")]
            g = tuple(
                us(v[h.index("ICI" + str(i))]) if "ICI" + str(i) in h else 0
                for i in range(1, int(n))
            )
            name = v[h.index("guy_coda_type")].strip() if "guy_coda_type" in h else ""
            yield Mark(rec, line, int(r), us(t), g, name)


def align(source, ann):
    out = {}
    strict = {}
    for size in (None, 6):
        left = defaultdict(list)
        right = defaultdict(list)
        for db, marks in [(left, source), (right, ann)]:
            for u in marks:
                db[u.rec[:size], u.time, u.role].append(u)
        for key in left.keys() & right.keys():
            if len(left[key]) + len(right[key]) != 2:
                continue
            u = left[key][0]
            v = right[key][0]
            if v.label.casefold() in ("", "?", "na", "nan", "unknown"):
                continue
            if size and (
                len(u.gaps) != len(v.gaps)
                or len(u.gaps) < 2
                or u.gaps[:2] != v.gaps[:2]
            ):
                continue
            out.setdefault((u.rec, u.line), v.label)
        if size is None:
            strict = out.copy()
    return strict, out


def recount(s, k, z):
    a, b = s[k : k + 2]
    freq = Counter(v.time for v in s)
    if (
        freq[a.time] + freq[b.time] != 2
        or a.role == b.role
        or b.time - a.time not in range(20001, 5 * S + 1)
    ):
        return None
    if not a.valid or not b.valid or max(u.time + u.length for u in (a, b)) > z:
        return None
    if Fraction(max(a.length, b.length), min(a.length, b.length)) < Fraction(11, 10):
        return None
    fast, slow = sorted([a, b], key=lambda v: v.length)
    h = [
        math.log(b.time - a.time) - math.log(S),
        math.log(1 + sum(0 < a.time - t.time <= 10 * S for t in s)),
        int(a == fast),
    ]
    pastids = []
    flags = []
    decoy = []
    for p, q in [(fast, slow), (slow, fast)]:
        local = [u for u in s if u.role == p.role and u.time <= z]
        if local[-1] != p:
            return None
        prior = local[:-1][::-1]
        if any(p.time <= tick <= z for v in prior for tick in visible(v.time, v.gaps)):
            return None
        past = [
            v if v.valid and freq[v.time] == 1 and v.time + v.length < p.time else None
            for v in prior
        ]
        pastids.append(tuple(v.line if v else None for v in past))
        now = [v for v in past[:3] if v]
        flags.append(any(similar(v.gaps, q.gaps) for v in now))
        decoy.append(any(similar(v.gaps, q.gaps) for v in past[3:6] if v))
        last = max([v.time for v in now] + [p.time - 15 * S])
        h.extend(
            (
                len(now),
                np.mean([similar(v.gaps, p.gaps) for v in now]) if now else 0,
                math.log(p.time - last) - math.log(S),
            )
        )
    f, l = [u.gaps[0] / u.length for u in [fast, slow]]
    x = h + [
        math.log(fast.length / S),
        math.log(slow.length / S),
        f,
        l,
        abs(f - l),
        math.log(slow.length) - math.log(fast.length),
    ]
    return fast, slow, tuple(pastids), tuple(flags), any(decoy), x


def check_row(s, d, result, labels, strict, row):
    fast, slow, past, flags, decoy, x = result
    assert (
        (fast.line, slow.line) == d.ids
        and (fast.role, slow.role) == d.roles
        and d.rec == fast.rec
    )
    assert (d.history, d.bits, d.older) == (past, flags, decoy)
    np.testing.assert_allclose(d.ctx, x, rtol=0, atol=1e-12)
    assert d.h == d.ctx[:9]
    future = [u for u in s if 0 < u.time - d.z <= 8 * S]
    marks = [fast, slow]
    freq = Counter(u.time for u in s)
    for u in [fast, slow]:
        w = [v for v in future if v.role == u.role]
        error = (
            "missing"
            if not w
            else "tie"
            if freq[w[0].time] > 1
            else "invalid"
            if not w[0].valid
            else None
        )
        if error:
            assert row.reason == error and row.y is None
            return
        marks.append(w[0])
    assert row.ids == tuple(v.line for v in marks)
    keys = [(u.rec, u.line) for u in marks]
    if not all(k in labels for k in keys):
        assert row.reason == "unlabelled" and row.y is None
        return
    assert row.strict == all(k in strict for k in keys)
    clean = all(min(v.gaps) > 0 for v in marks)
    for u, v in combinations(marks, 2):
        if (
            len(u.gaps) == len(v.gaps)
            and max(abs(i - j) for i, j in zip(u.gaps, v.gaps, strict=True)) < 2000
        ):
            clean = False
        if any(
            abs(t - r) <= 2000
            for t in visible(u.time, u.gaps)
            for r in visible(v.time, v.gaps)
        ):
            clean = False
    assert clean == row.clean
    a, b, c, e = [labels[t] for t in keys]
    assert row.y == int(c == e and a != b) and row.reason == "ok"
    if a == b:
        dest = "same-start"
    elif c == e:
        dest = {a: "fast", b: "slow"}.get(c, "third")
    elif c == b and e == a:
        dest = "swap"
    elif c == a and e == b:
        dest = "kept"
    else:
        dest = "other"
    assert row.dest == dest
    for j, ids in enumerate(past):
        for n, seq in enumerate((ids[:3], ids)):
            previous = [labels.get((fast.rec, i)) for i in seq]
            value = (
                "empty"
                if not seq
                else "yes"
                if [b, a][j] in previous
                else "unknown"
                if None in previous
                else "no"
            )
            assert row.prior[j][n] == value
    if dest in ("slow", "fast"):
        j = int(dest == "fast")
        u = marks[j + 2]
        v = marks[3 - j]
        times = list(visible(v.time, v.gaps))[:3]
        assert row.margins == tuple(u.time - t for t in times)
        return j, u.line, v.line, past[j], row.prior[j], row.margins


def verify_panel(src, days, ann, bundle, delta=0, space=False):
    clips, labels, strict = bundle
    subset = [u for u in src if u.rec[:6] in days]
    assert align(subset, ann) == (strict, labels)
    raw = defaultdict(list)
    for u in subset:
        raw[u.rec].append(u._replace(time=u.time + (delta if u.role == 1 else 0)))
    rows = m["build"](*bundle, delta=delta, space=space)
    ix = {r.cue.key: r for r in rows}
    assert len(ix) == len(rows)
    checks = 0
    events = []
    seqs = {
        c[0].rec: sorted(
            (replace(v, t=v.t + delta * (v.r == 1)) for v in c),
            key=lambda x: (x.t, x.i),
        )
        for c in clips
    }
    assert seqs.keys() == raw.keys()
    for rec in sorted(raw):
        s = sorted(raw[rec], key=lambda v: (v.time, v.line))
        actual = seqs[rec]
        assert [(u.i, u.t, u.r, u.g) for u in actual] == [
            (v.line, v.time, v.role, v.gaps) for v in s
        ]
        blocked = -math.inf
        for k, (a, b) in enumerate(pairwise(s)):
            z = b.time + 1200000
            checks += 1
            d = m["issue"](actual, k)
            assert d == m["issue"](crop(actual, z), k)
            result = recount(s, k, z)
            assert (result is None) == (d is None)
            if not result or (space and a.time <= blocked):
                continue
            assert d.z == z
            row = ix.pop(d.key)
            assert row.cue == d
            event = check_row(s, d, result, labels, strict, row)
            if event:
                events.append((rec, *event))
            blocked = z + 8 * S
    assert not ix
    return rows, checks, events


def group(row):
    day = row.cue.rec[2:6]
    return "paired" if day in ("133b", "134a") else day


def average(rows, values):
    by = defaultdict(list)
    for r, x in zip(rows, values, strict=True):
        by[group(r)].append(x)
    return np.mean([np.mean(u, axis=0) for u in by.values()], axis=0)


def refit(rows, field):
    def matrix(sample):
        return np.array([getattr(a.cue, field) for a in sample], float)

    X = matrix(rows)
    mu = average(rows, X)
    sd = average(rows, (X - mu) ** 2) ** 0.5
    sd[X.max(axis=0) == X.min(axis=0)] = 1
    Z = (X - mu) / sd
    y = np.array([r.y for r in rows])
    n = len(y)

    def equations(beta):
        diff = expit(beta[-1] + Z @ beta[:-1]) - y
        return np.r_[
            average(rows, Z * diff[:, None]) + 4 * beta[:-1] / n, average(rows, diff)
        ]

    b = least_squares(
        equations, np.zeros(len(mu) + 1), xtol=1e-14, ftol=1e-14, gtol=1e-14
    ).x
    assert max(abs(equations(b))) < 1e-11
    return lambda sample: expit(b[-1] + ((matrix(sample) - mu) / sd) @ b[:-1])


def verify_scores(issued, models, other):
    rows = [a for a in issued if a.y is not None]
    h, c = [f(rows) for f in other]
    y = np.array([r.y for r in rows])
    dbl = expit(np.log(c) - np.log1p(-c))
    assert np.allclose(dbl, c)
    dbl = expit(np.log(c) - np.log1p(-c) + math.log(2))
    p = np.where([r.cue.x for r in rows], dbl, c)
    forecast = np.column_stack(
        [h, c, p, dbl, np.where([r.cue.older for r in rows], dbl, c)]
    )
    orig = m["predict"](models, rows)
    np.testing.assert_allclose(forecast, orig, atol=1e-9, rtol=0)
    for omit in [None, *sorted(set(map(group, rows)))]:
        i = [j for j, r in enumerate(rows) if group(r) != omit]
        if not i:
            continue
        sub = [rows[j] for j in i]
        loss = average(sub, (forecast[i] - y[i, None]) ** 2)
        np.testing.assert_allclose(
            loss, m["weights"](sub) @ ((orig[i] - y[i, None]) ** 2), atol=1e-9, rtol=0
        )
        if omit is None:
            g = loss[1] - loss[2]
            halfway = loss[1] - average(sub, (y - (p + c) / 2) ** 2)
            b = 4 * halfway - 2 * g
            np.testing.assert_allclose(
                [g, g + b, b],
                m["gain"](orig[:, 1], orig[:, 2], rows)[:3],
                rtol=0,
                atol=1e-9,
            )
    counts = defaultdict(list)
    for a in issued:
        counts[a.cue.block].append(int(a.cue.x))
    rates = np.array([np.mean(counts[r.cue.block]) for r in rows])
    expected = average(rows, rates * ((y - c) ** 2 - (y - dbl) ** 2))
    move, mean, _ = m["rotation"](issued, rows, orig[:, 1])
    assert move == sum((rates > 0) & (rates < 1)) and abs(expected - mean) < 1e-9
    return len(rows)


def counting(triples):
    # Match every fast-side occurrence to a non-target on the slow side, if possible.
    prior = defaultdict(list)
    for group_key, left, right in triples:
        prior[group_key].append((left, right))
    floor = Counter()
    for pairs in prior.values():
        for kind, n in Counter(a for a, b in pairs).items():
            spare = sum(b != kind for a, b in pairs)
            if n > spare:
                floor[kind] += n - spare
    return dict(sorted(floor.items()))


def check_floor(rows, raw, ann, late):
    sub = [x for x in raw if x.rec[:6] in late]
    _, labels = align(sub, ann)
    ix = {u.line: u for u in sub}
    local = []
    typed = []
    hits = Counter()
    for r in rows:
        if r.y is None:
            continue
        f, s, u, v = [ix[i] for i in r.ids]
        a, b, x, y = [labels[t.rec, t.line] for t in (f, s, u, v)]
        if a == b:
            continue
        block = (f.rec, f.role, s.role)
        local.append((block, x, y))
        typed.append(((*block, a, b), x, y))
        if x == y:
            hits[x] += 1
    assert len(local) == 69 and hits == {"1+1+3": 7, "5R1": 1}
    assert counting(local) == {"1+1+3": 6, "5R1": 1} and counting(typed) == hits
    print(
        "local / typed lower bounds by complementary counts",
        counting(local),
        counting(typed),
    )


def main(root):
    if not __debug__:
        raise RuntimeError("turn on assertions")
    panels = dict(m["panels"](root))
    raw = list(read(root / "dialogues.csv"))
    ann = list(read(root / "retag.csv"))
    early = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a"]
    late = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
    checked = {}
    for name, source, days, tag, delta, space in [
        ("train", raw, early, "train", 0, False),
        ("boundary", raw, ["sw090a"], "boundary", 0, False),
        ("later", raw, late, "later", 0, False),
        ("retag", ann, late, "retag", 0, False),
        ("extra", ann, ["sw103a"], "extra", 0, False),
        ("spaced", raw, late, "later", 0, True),
        ("minus", raw, late, "later", -20000, False),
        ("plus", raw, late, "later", 20000, False),
    ]:
        rows, n, events = verify_panel(source, days, ann, panels[tag], delta, space)
        checked[name] = rows
        print(
            name, "prefix checks", n, "issued", len(rows), "single joiners", len(events)
        )
        if name == "later":
            check_floor(rows, raw, ann, late)
            print(
                "excerpt; joiner (initial speed); joiner/keeper return rows; history length; prior type seen last3/all; signed starts relative to keeper clicks 1,2,3 (us)"
            )
            for rec, j, i, k, h, history, margin in events:
                print(rec, ("fast", "slow")[j], i, k, len(h), *history, *margin)
            assert len({(rec, i, k) for rec, _, i, k, *_ in events}) == len(events) == 7
            assert len(rows) == 113 and sum(r.y or 0 for r in rows) == 8
    for name in ("clean", "strict"):
        checked[name] = [
            a if getattr(a, name) else replace(a, y=None) for a in checked["later"]
        ]
    train = [r for r in checked["train"] if r.y is not None]
    models = [m["fit"](train, n) for n in ("h", "ctx")]
    other = [refit(train, n) for n in ("h", "ctx")]
    for name, rows in checked.items():
        print(name, "scored", verify_scores(rows, models, other))
    print(
        "OK decisions, labels, histories, timing, destinations, controls, probabilities and loss within 1e-9"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
