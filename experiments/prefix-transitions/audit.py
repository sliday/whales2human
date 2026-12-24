"""Independent S19A audit using decimal click times and coordinate descent."""

from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json
from math import log, log2
from pathlib import Path
from statistics import mean
import sys

DEV = "106a 114b 119a 061b 078a 085a 090a".split()
LATER = "091a 097a 100b 103a 115b 133a 134a".split()
STOP = {"061b": 26800, "078a": 35570, "085a": 34230, "106a": 30625, "114b": 23360, "119a": 33440}
EPS = D(".002")
EDGES = [D(i) / 1000 for i in [50, 80, 110, 150, 200, 270, 370]]


def source(path):
    assert (
        sha256(path.read_bytes()).hexdigest()
        == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    )
    ts, gaps, role, tag, rec, ids = {}, {}, {}, {}, {}, {}
    wearers, streams = defaultdict(list), defaultdict(list)

    def stamp(v):
        return D(v or 0).quantize(D("0.000001"))

    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            if not r["Focal"]:
                assert r["Tag"] == "sw133b"
                continue
            tag[i], rec[i], role[i] = r["Tag"][2:], r["REC"], int(r["Whale"])
            ts[i] = [stamp(r["TsTo"])]
            gaps[i] = []
            for j in range(1, int(r["nClicks"])):
                v = stamp(r["ICI" + str(j)])
                if v <= 0:
                    break
                gaps[i].append(v)
                ts[i].append(ts[i][-1] + v)
            if int(float(r["Focal"])):
                ids[tag[i]] = r["IDN"]
                if gaps[i]:
                    wearers[tag[i][:3], len(gaps[i])].append(i)
            if tag[i] in DEV + LATER:
                streams[rec[i]].append(i)
    flagged = set()
    for calls in wearers.values():
        for i, j in combinations(calls, 2):
            if tag[i] != tag[j] and max(map(lambda x, y: abs(x - y), gaps[i], gaps[j])) <= EPS:
                flagged.update([i, j])

    def ok(i, n):
        return len(gaps[i]) >= n and min(gaps[i][:n]) >= D(".015") and max(gaps[i][:n]) <= D(".600")

    def category(duration):
        return sum(duration >= edge for edge in EDGES)

    opportunities, targets = {}, {}
    for block in streams.values():
        onset = {j: ts[j][0] for j in block}
        mult = Counter(onset.values())
        timeline = sorted(block, key=lambda j: (onset[j], j))
        for pos, i in enumerate(timeline):
            if role[i] == 1 or not ok(i, 3) or pos < 2:
                continue
            start, t = onset[i], ts[i][3]
            if t + 5 >= STOP.get(tag[i], 10**10):
                continue
            p, q = timeline[pos - 2 : pos]
            if mult[start] > 1 or (pos + 1 < len(block) and onset[timeline[pos + 1]] <= t):
                continue
            if (
                max(mult[onset[p]], mult[onset[q]]) > 1
                or max(start - onset[q], onset[q] - onset[p]) > 10
            ):
                continue
            if not all(ok(j, 2) and ts[j][2] < start for j in [p, q]):
                continue
            past = timeline[:pos]
            recent = [j for j in past if start - onset[j] <= 10]
            bs = [j for j in recent if role[j] == 1]
            if not bs or flagged.intersection([p, q, bs[-1]]):
                continue
            b = bs[-1]
            if sum(onset[j] == onset[b] for j in bs) > 1:
                continue
            if any(start <= v <= t for j in past if role[j] == 1 for v in ts[j]):
                continue
            if any(abs(u - v) <= EPS for j in past for v in ts[j] if v <= t for u in ts[i][:4]):
                continue
            if any(
                start - onset[j] <= 1
                and len(ts[j]) >= 3
                and ts[j][2] <= t
                and max(abs(gaps[j][k] - gaps[i][k]) for k in (0, 1)) <= EPS
                for j in recent
            ):
                continue
            speeds = [(ts[j][2] - onset[j]) / 2 for j in (p, q, i)]
            raw = list(
                map(
                    log,
                    [
                        t - onset[b],
                        onset[q] - onset[p],
                        start - onset[q],
                        *speeds[:2],
                        *gaps[i][:3],
                    ],
                )
            )
            raw.extend(
                [float(t - start), role[p] == 1, role[q] == 1, len(bs), len(recent) - len(bs)]
            )
            opportunities[i] = (
                raw,
                tuple(map(category, gaps[i][:3])),
                tuple(map(category, speeds)),
            )
            if pos + 1 < len(block):
                j = timeline[pos + 1]
                if D(".1") < onset[j] - t <= 5 and mult[onset[j]] == 1 and j not in flagged:
                    targets[i] = (j, int(role[j] == 1), float(onset[j] - t))
    return opportunities, targets, tag, ids, rec, role


def solve(x, y):
    # Centered columns in native units, with penalty 10 * population variance.
    mu = list(map(mean, zip(*x)))
    columns = [[v - m for v in c] for c, m in zip(zip(*x), mu)]

    def dot(u, v):
        return sum(a * b for a, b in zip(u, v))

    y0 = mean(y)
    rhs = [dot(c, [v - y0 for v in y]) for c in columns]
    gram = [[dot(c, d) for c in columns] for d in columns]
    coef = [0.0] * len(columns)
    for _ in range(5000):
        old = coef.copy()
        for j, g in enumerate(gram):
            if g[j]:
                coef[j] += (rhs[j] - dot(g, coef) - 10 * g[j] * coef[j] / len(y)) / (
                    g[j] * (1 + 10 / len(y))
                )
        if max(abs(a - b) for a, b in zip(coef, old)) < 1e-12:
            break
    else:
        raise ArithmeticError("fit failed to converge")

    def predict(row):
        return max(0.0, min(1.0, y0 + dot(coef, [v - m for v, m in zip(row, mu)])))

    return predict, coef[-1]


def audit(path, folder):
    openings, targets, tag, ids, rec, role = source(path)
    report = json.loads((folder / "summary.json").read_text())
    omitted = Counter(tag[i] for i in targets if tag[i] in DEV).most_common(1)[0][0]
    assert omitted == report["omit"]
    largest = 0.0

    def check(a, b):
        nonlocal largest
        diff = abs(a - float(b))
        if not diff < 1e-8:
            raise ValueError(f"{a} vs {b}")
        largest = max(largest, diff)

    @lru_cache(None)
    def counts(train, k):
        table = [[1] * 8 for _ in range(8)]
        for i, o in openings.items():
            if tag[i] in train:
                x, y, z = o[k]
                table[x][y] += 2
                table[y][z] += 2
        return table

    def fold(tags, t):
        return tuple(j for j in tags if ids[j] != ids[t] or ids[t] == "9999")

    def design(i, tags):
        raw, w, c = openings[i]

        def contrast(k, order):
            tbl = counts(fold(tags, tag[i]), k)
            a, b, d = order
            return log2((tbl[a][b] * sum(tbl[b])) / (tbl[b][d] * sum(tbl[a])))

        return raw + [contrast(1, w), contrast(2, c)], contrast(2, (c[1], c[0], c[2]))

    @lru_cache(None)
    def fits(train):
        keys = [i for i in targets if tag[i] in train]
        x = [design(i, train)[0] for i in keys]
        y = [targets[i][1] for i in keys]
        return solve([r[:-1] for r in x], y), solve(x, y)

    def loss(keys, preds):
        grouped = defaultdict(list)
        for i in keys:
            grouped[tag[i]].append((preds[i] - targets[i][1]) ** 2)
        return mean(mean(g) for g in grouped.values())

    for refit in (False, True):
        dev = tuple(t for t in DEV if not refit or t != omitted)
        filename = "refit.csv" if refit else "cases.csv"
        with (folder / filename).open(newline="") as f:
            saved = list(csv.DictReader(f))
        keys = [i for i in targets if tag[i] in dev + tuple(LATER)]
        assert len(keys) == len(saved) and set(keys) == {int(r["A"]) for r in saved}
        check(fits(dev)[1][1], report["refit_slope" if refit else "slope"])
        base, full, movable = {}, {}, set()
        for r in saved:
            i = int(r["A"])
            j, y, delay = targets[i]
            assert (j, y, tag[i], rec[i]) == (int(r["target"]), int(r["y"]), r["tag"], r["rec"])
            check(delay, r["lead"])
            train = fold(dev, tag[i])
            (simple, _), (model, _) = fits(train)
            x, reverse = design(i, train)
            check(x[-1], r["C"])
            check(x[-2], r["W"])
            base[i], full[i] = simple(x[:-1]), model(x)
            check(base[i], r["within"])
            check(full[i], r["full"])

            def substitute(c):
                return (model(x[:-1] + [c]) - y) ** 2

            if reverse != x[-1]:
                check(substitute(reverse), r["reverse_loss"])
            else:
                assert not r["reverse_loss"]
            cues = [
                design(k, train)[0][-1]
                for k in keys
                if k != i and rec[k] == rec[i] and role[k] == role[i]
            ]
            if any(c != x[-1] for c in cues):
                movable.add(i)
                check(mean(map(substitute, cues)), r["shift_loss"])
            else:
                assert not r["shift_loss"]
        for panel, tags in [("development", dev), ("later", LATER)]:
            use = {i for i in keys if tag[i] in tags}
            stats = report[panel]["refit" if refit else "primary"]
            check(loss(use, base), stats["base"])
            check(loss(use, full), stats["full"])
            print(filename, panel, len(use), loss(use, base), loss(use, full))
            if not refit:
                assert sum(tag[i] in tags for i in openings) == report[panel]["issues"]
                for label, subset in [("movable", use & movable), ("other", use - movable)]:
                    print(
                        panel,
                        label,
                        len(subset),
                        len({tag[i] for i in subset}),
                        loss(subset, base),
                        loss(subset, full),
                    )
    print("verified", len(openings), "issues", len(targets), "targets, max discrepancy", largest)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    audit(Path(sys.argv[1]), Path(sys.argv[2]))
