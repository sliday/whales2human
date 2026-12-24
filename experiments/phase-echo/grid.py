"""Perturb only the two coda origins, not their lengths or internal marks."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def same_bin(t, d):
    return t % 100 == 0 and abs(d) < 50 and round(D(t + d) / 100) * 100 == t


def orders(delta):
    return "+" if delta >= 100 else "-" if delta <= -100 else "-0+"


def times(r):
    fields = ["TsTo"] + [f"ICI{k}" for k in range(1, int(D(r["nClicks"])))]
    vals = []
    for field in fields:
        value = r.get(field)
        if not value or value.lower() in ("na", "nan"):
            break
        x = D(value) * 1000000
        if vals and x <= 0:
            break
        vals.append(x)
    return tuple(accumulate(vals))


def contacts(marks):
    """Descriptive #1766 adjacency on S01 ticks, before any forecast screens."""
    groups = defaultdict(list)
    for m in marks:
        groups[m.rec].append(m)
    for group in groups.values():
        counts = Counter(m.t[0] for m in group)
        for a, b in pairwise(sorted(group, key=lambda m: (m.t[0], m.row))):
            if a.role == b.role or not 20000 < b.t[0] - a.t[0] <= 1500000:
                continue
            if counts[a.t[0]] != 1 or counts[b.t[0]] != 1:
                continue
            dt = [y - x for x, y in zip(a.t, b.t)]
            if len(a.t) == len(b.t) and all(abs(v - u) < 2000 for u, v in pairwise(dt)):
                continue
            for i, x in enumerate(a.t):
                for j, y in enumerate(b.t):
                    if abs(x - y) < 100:
                        yield a.row, b.row, i, j


def scope(later, raw):
    exact = {m.row: times(raw[m.row]) for m in later}
    close = list(contacts(later))
    counts = Counter(raw[i]["REC"][2:6] for i, _, _, _ in close)
    ambiguous = sum(
        same_bin(exact[i][0], 0)
        and same_bin(exact[j][0], 0)
        and orders(exact[i][x] - exact[j][y]) == "-0+"
        for i, j, x, y in close
    )
    print(
        "S01 later: close click pairs, row pairs, individually ambiguous under grid",
        len(close),
        len({c[:2] for c in close}),
        ambiguous,
        dict(sorted(counts.items())),
    )
    starts = [exact[m.row][0] for m in later if m.tag == "133b"]
    print(
        "sw133b starts on grid, total", sum(same_bin(x, 0) for x in starts), len(starts)
    )


def translate(rows, da, db):
    out = []
    edits = {3758: da, 3759: db}
    for m in rows:
        if m.row in (3758, 3759):
            if m.row not in edits or not same_bin(m.t[0], edits[m.row]):
                raise ValueError("ambiguous or incompatible start")
            d = edits.pop(m.row)
            m = replace(m, t=tuple(x + d for x in m.t))
        out.append(m)
    if edits:
        raise ValueError("row not found")
    return out


def run(root):
    path = root / "dialogues.csv"
    if (
        sha256(path.read_bytes()).hexdigest()
        != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    ):
        raise ValueError(path.name)
    if (
        sha256((HERE.parent / "end-lock/rounds.py").read_bytes()).hexdigest()
        != "c8332395a65ece642ce6002ec03e97604df20d524d2d6eb9adb231958bc3fca9"
    ):
        raise ValueError("parent")
    import verify as v

    e = v.e
    with path.open(encoding="utf-8-sig", newline="") as stream:
        raw = dict(enumerate(csv.DictReader(stream), 2))
    marks = [e.r.from_csv(i, d) for i, d in raw.items() if d["REC"][2:6] in e.r.MAIN]
    assert len(marks) == 3083
    scope([m for m in marks if m.tag not in v.EARLY], raw)
    orig = times(raw[3758])[2] - times(raw[3759])[1]
    print("A3-B2 us, open limits, orders", orig, orig - 100, orig + 100, orders(orig))
    prim, _ = v.audit(marks)
    train = [(t, y) for t, y in prim if t.rec[2:6] in v.EARLY and type(y) is int]
    assert len(train) == 309
    print(
        "dA dB continuous_us integer_us issued scored changed keys/forecast/outcome own shared update gain (ms) then n & gain over mean for inventory, order, order+screen"
    )
    for da, db in [
        (0, 0),
        (-34, 0),
        (-35, 0),
        (-36, 0),
        (-40, 0),
        (40, 0),
        (-40, -40),
        (40, 40),
        (-20, 20),
    ]:
        edited = translate(marks, da, db)
        calls = {m.row: m for m in edited}
        ticks = calls[3758].t[2] - calls[3759].t[1]
        issues, _ = v.audit(edited)
        later = [(t, y) for t, y in issues if t.rec[2:6] not in v.EARLY]
        preds = {}
        w = []
        for t, y in later:
            p = e.fit(t, train)
            assert p == v.refit(t, train)
            preds[t.key] = ((p.own, p.base, p.guess(t.s)), y)
            if type(y) is int:
                w.append((t, p, y))
        assert len(preds) == len(later)
        if not (da or db):
            base = preds
        diff = [len(preds.keys() ^ base.keys())] + [
            sum(preds[k][idx] != base[k][idx] for k in preds.keys() & base.keys())
            for idx in (0, 1)
        ]
        z = e.errors(w)
        assert (len(preds), len(z)) == (60, 59)
        vectors, _ = v.alternatives(z, edited)
        controls = []
        for j in (0, 4, 5):
            gains = []
            for flips, flags in vectors:
                if not flags[j]:
                    continue
                dummy = [
                    replace(
                        h,
                        loss=(
                            h.loss[0],
                            h.loss[1],
                            abs(
                                h.truth
                                - v.pred(h, -h.t.s if h.t.key in flips else h.t.s)
                            ),
                        ),
                    )
                    for h in z
                ]
                gains.append(e.saving(dummy))
            controls.extend([len(gains), e.ms(e.saving(z) - F(sum(gains), len(gains)))])
        print(
            da,
            db,
            orig + da - db,
            ticks,
            len(preds),
            len(z),
            *diff,
            e.ms(*e.losses(z)[:3], e.saving(z)),
            *controls,
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
