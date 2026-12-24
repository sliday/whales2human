"""Can a third phone establish that neither counterpart is missing?"""

import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from typing import NamedTuple

import numpy as np

import panel

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wave-twin"))
import missing as m
import twin as t
import verify as v


def features(s, events, check):
    fs, levels = {}, []
    for e in events:
        row = []
        for k, pos in enumerate(e):
            if check:
                shape, p = v.features([s[k, pos + np.arange(-50, 50)]])
                level = p[0]
                vec = shape[0] if shape is not None else np.full(17, np.nan)
            else:
                p = t.powers(s[k, pos - 50 : pos + 50])
                level = p.sum()
                vec = (
                    np.log(np.maximum(p / level, 1e-12))
                    if level
                    else np.full(17, np.nan)
                )
                vec -= vec.mean()
            row.append(vec)
        fs[e] = np.array(row)
        levels.append(level)  # f is the third and final cut.
    assert len(fs) == len(events)
    return fs, levels


def unit(x):
    n = np.linalg.norm(x)
    return np.asarray(x) / n if n and np.isfinite(n) else np.zeros_like(x)


def vote(near, far, check=False):
    v = unit(far)
    if check:
        # Polarization identity also works for the zero-vector fallback.
        q, r, sham = [
            (np.sum((unit(x) + v) ** 2) - np.sum((unit(x) - v) ** 2)) / 4 for x in near
        ]
    else:
        q, r, sham = [unit(x) @ v for x in near]
    return np.array([q, r, (q + r) / 2, (q + sham) / 2])


def hit(score):
    return 0.5 if abs(score) <= 1e-9 else float(score > 0)


class Trial(NamedTuple):
    pair: tuple
    real: np.ndarray
    keys: tuple
    singles: tuple
    combos: tuple
    boxes: np.ndarray
    invalid: int
    error: float


def build(events, pairs, fs, levels, check):
    rows = []
    for i, (a, b) in enumerate(pairs):
        keys = tuple(
            tuple(m.options(events, levels, x, y, check)) for x, y in [(a, b), (b, a)]
        )
        if not any(keys):
            continue
        q, r, far = fs[b] - fs[a]
        left, right = pairs[(i + 1) % len(pairs)]
        sham = fs[right][1] - fs[left][1] if len(pairs) > 1 else np.zeros_like(r)
        near = q, r, sham
        real = vote(near, far, check)
        alt_a = {z: vote(near, fs[b][2] - fs[z][2], check) for z in keys[0]}
        alt_b = {w: vote(near, fs[w][2] - fs[a][2], check) for w in keys[1]}
        arms = tuple(np.array(list(d.values())).reshape(-1, 4) for d in (alt_a, alt_b))
        combos = tuple(
            (z, w) for z in keys[0] for w in keys[1] if abs(z[0] - w[0]) >= 10000
        )
        boxes = np.empty((len(combos), 4, 4))
        u = (unit(q) + unit(r)) / 2
        invalid = 0
        error = 0.0
        for j, (z, w) in enumerate(combos):
            double = fs[w][2] - fs[z][2]
            boxes[j] = (real, alt_a[z], alt_b[w], vote(near, double, check))
            if not all(np.isfinite(vec).all() for vec in (q, r, far, double)):
                invalid += 1
                continue
            residual = (
                u @ (fs[b][2] - fs[z][2])
                + u @ (fs[w][2] - fs[a][2])
                - u @ far
                - u @ double
            )
            error = max(error, abs(float(residual)))
        assert error <= 1e-8
        rows.append(Trial((a, b), real, keys, arms, combos, boxes, invalid, error))
    return rows


def check_rows(rows, other):
    for a, b in zip(rows, other, strict=True):
        assert a.pair == b.pair and a.keys == b.keys and a.combos == b.combos
        assert a.invalid == b.invalid
        assert list(map(hit, a.real)) == list(map(hit, b.real))
        for x, y in zip(
            [a.real, *a.singles, a.boxes], [b.real, *b.singles, b.boxes], strict=True
        ):
            np.testing.assert_allclose(x, y, atol=1e-9, rtol=0)


def example(rows):
    for row in rows:
        a, b = row.pair
        if hit(row.real[2]) != 1:
            continue
        for x, keys, arm in zip(row.pair, row.keys, row.singles, strict=True):
            for z, scores in zip(keys, arm, strict=True):
                if abs(scores[2]) > row.real[2]:
                    return (
                        a[0],
                        b[0],
                        x[0],
                        z[0],
                        f"{row.real[2]:.5f}",
                        f"{abs(scores[2]):.5f}",
                    )
    return ("-",)


def load(directory, check):
    data = {}
    print(
        "rank date all supported alterations rect_pairs rects invalid first C failure: A B replaced donor real altered"
    )
    for rank, g, channels, ratio, span, digest, name in t.sources((4, 5, 6, 7)):
        assert (rank, g) not in data
        s = t.read_audio(directory / name, digest, channels)[1]
        events, _ = t.links(*map(t.peaks, s), ratio, span)
        pairs = t.pairs(events)
        assert len({x for ab in pairs for x in ab}) == 2 * len(pairs)
        fs, levels = features(s, events, False)
        rows = build(events, pairs, fs, levels, False)
        if check:
            marks = list(map(v.marks, s))
            assert v.independent(marks, ratio, span, links_only=True) == events
            assert v.independent(marks, ratio, span)[1] == pairs
            alt, p = features(s, events, True)
            other = build(events, pairs, alt, p, True)
            check_rows(rows, other)
            rows = other
        data[rank, g] = rows
        print(
            rank,
            g,
            len(pairs),
            len(rows),
            sum(len(k) for a in rows for k in a.keys),
            sum(bool(a.combos) for a in rows),
            sum(len(a.combos) for a in rows),
            sum(a.invalid for a in rows),
            *example(rows),
            flush=True,
        )
        del s
    items = [a for rows in data.values() for a in rows]
    sizes = (len(data), len(items), sum(len(k) for a in items for k in a.keys))
    if sizes != (20, 2994, 15004):
        raise ValueError(("parent support changed", sizes))
    print(
        "rectangles total / unavailable / residual<=1e-8",
        sum(len(a.combos) for a in items),
        sum(a.invalid for a in items),
        max(a.error for a in items) <= 1e-8,
    )
    return data


def fmt(values):
    return " ".join(f"{float(v):.6f}" for v in values)


def certify(data, groups, check):
    print("subset rule pairs forced outrank ceiling raw_hits ties misses")
    subsets = {
        "all": data,
        "early": {k: r for k, r in data.items() if k[0] <= 5},
        "late": {k: r for k, r in data.items() if k[0] >= 6},
    }
    for g in groups:
        subsets[g] = {k: r for k, r in data.items() if k[1] == g}
        subsets["omit" + g] = {k: r for k, r in data.items() if k[1] != g}
    ceilings = {}
    for name, d in subsets.items():
        ceilings[name] = {}
        for j, rule in enumerate("QRCS"):
            view = {
                k: [
                    (
                        abs(x.real[j]),
                        hit(x.real[j]),
                        [abs(a[:, j]) for a in x.singles if len(a)],
                    )
                    for x in rows
                ]
                for k, rows in d.items()
            }
            order, ceiling = m.summary(view, check)
            forced = m.forced(view)
            hits = [h for rows in view.values() for _, h, _ in rows]
            print(
                name,
                rule,
                len(hits),
                fmt([forced, order, ceiling]),
                hits.count(1),
                hits.count(0.5),
                hits.count(0),
            )
            ceilings[name][rule] = ceiling
            if name == "all" and rule == "Q" and len(hits) == 2994:
                assert fmt([forced, order, ceiling]) == "0.853566 0.692142 0.306954"
    c = ceilings["all"]
    passed = (
        c["C"] >= F(1, 2)
        and c["C"] - max(c["Q"], c["R"], c["S"]) >= F(1, 20)
        and all(
            ceilings[k]["C"] > max(ceilings[k]["Q"], ceilings[k]["R"])
            for k in ["early", "late", *["omit" + g for g in groups]]
        )
    )
    n = sum(map(len, data.values()))
    print(
        "rescue",
        "inconclusive"
        if n < 50 or len(groups) < 4
        else ("candidate" if passed else "reject"),
        flush=True,
    )


def rectangles(data, check):
    for j, rule in [(0, "Q"), (2, "C")]:
        d = {
            k: [x.boxes[:, :, j] for x in rows if x.combos] for k, rows in data.items()
        }
        groups = sorted({k[1] for k, r in d.items() if r})
        n = sum(map(len, d.values()))
        if len(groups) < 2:
            print("partial inconclusive")
            return
        print("rule group pairs signed: original single double single-minus-midpoint")
        for g in ["all", *groups]:
            sub = {k: r for k, r in d.items() if g == "all" or k[1] == g}
            a, b, c = panel.signed(sub)
            print(rule, g, sum(map(len, sub.values())), fmt([a, b, c, b - (a + c) / 2]))
        print(
            "rule calibration group excluded_edge correct wrong FA_single FA_double gap"
        )
        for mode in ["double", "single"]:
            rates = []
            for g in groups:
                edge, r = panel.fold(d, g, mode, check)
                rates.append(r)
                print(rule, mode, g, f"{edge:.8f}", fmt([*r, r[2] - r[3]]))
            avg = np.mean(rates, axis=0)
            print(rule, mode, "mean", "-", fmt([*avg, avg[2] - avg[3]]))
            for i, g in enumerate(groups):
                r = np.mean(rates[:i] + rates[i + 1 :], axis=0)
                print(rule, mode, "omit" + g, "-", fmt([*r, r[2] - r[3]]))
            if mode == "double" and rule == "C":
                higher = sum(int(r[2] > r[3]) for r in rates)
                passed = avg[2] - avg[3] >= 0.05 and higher >= 4
                print(
                    "partial",
                    "inconclusive"
                    if n < 50 or len(groups) != 5
                    else ("supported" if passed else "reject"),
                    higher,
                    len(groups),
                )


def report(data, check):
    groups = sorted({k[1] for k, rows in data.items() if rows})
    certify(data, groups, check)
    rectangles(data, check)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[2:] not in ([], ["--check"]) or not __debug__:
        raise SystemExit("Use python -I witness.py DATA [--check] without -O")
    verify = len(sys.argv) == 3
    report(load(Path(sys.argv[1]), verify), verify)
