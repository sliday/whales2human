"""T-1801. Conditional return forecast. See plan.md."""

import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

SEC = 1_000_000
HERE = Path(__file__).resolve().parent
DIGEST = {
    name: h
    for h, name in (
        line.split()
        for line in (HERE.parent / "inputs.sha256").read_text().splitlines()
    )
}


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST[name]:
        raise ValueError(f"wrong version of {name}")
    return path


@dataclass(frozen=True)
class Mark:
    line: int
    rec: str
    b: str
    role: int
    start: int
    end: int
    n: int
    gaps: tuple

    @property
    def five(self):
        return (
            self.n == 5
            and min(self.gaps) > 0
            and self.end > self.start
            and abs(sum(self.gaps) - (self.end - self.start)) <= 2000
        )

    @property
    def compressed(self):
        return 2 * sum(self.gaps[:2]) >= 3 * sum(self.gaps[2:])

    def matches(self, other):
        return self.n == other.n and all(
            abs(x - y) <= 2000 for x, y in zip(self.gaps, other.gaps)
        )


def read(root):
    tags = defaultdict(list)
    table = checked(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    with table.open(encoding="utf-8-sig", newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):

            def us(key, r=r):
                return round(float(r[key]) * SEC)

            n = int(r["nClicks"])
            gaps = tuple(us(f"ICI{j}") for j in range(1, min(41, n)))
            tags[r["Tag"][2:]].append(
                Mark(
                    i,
                    r["REC"],
                    r["Focal"],
                    int(r["Whale"]),
                    us("TsTo"),
                    us("TsTo") + us("Duration"),
                    n,
                    gaps,
                )
            )
    return tags


def history(rows):
    fives = [m for m in rows if m.five]
    return (
        math.log1p(len(rows)),
        len(fives) / max(1, len(rows)),
        sum(m.compressed for m in fives) / max(1, len(fives)),
    )


def forecast(p, seq, depth, stop):
    if not p.five:
        return "prior"
    candidates = [
        m
        for m in seq
        if m.b == "0.0" and m.start > p.start and p.end < m.end <= p.end + 10 * SEC
    ]
    if not candidates:
        return "no A"
    a = min(candidates, key=lambda m: m.end)
    if sum(m.end == a.end for m in candidates) > 1:
        return "tie A"
    if not a.five:
        return "shape A"
    t = a.end + SEC // 4
    if any(m.b == "1.0" and m != p and p.start <= m.start <= t for m in seq):
        return "B started"
    if any(m.b != "1.0" and m != a and a.start <= m.start <= t for m in seq):
        return "other start"
    if t >= stop:
        return "stop"
    i = a.start // 100000
    if i < 51 or not np.isfinite(depth[i - 51 : i]).all():
        return "depth"
    before = [
        m for m in seq if m != p and a.start - 60 * SEC <= m.start and m.end < a.start
    ]
    own = [m for m in before if m.b == "1.0"]
    others = [m for m in before if m.b != "1.0"]
    pace = min(
        ((p.start - m.start) / SEC for m in own if m.start < p.start), default=60
    )
    x = (
        *history(own),
        *history(others),
        len({m.role for m in others}),
        math.log1p(pace),
        math.log(sum(p.gaps[:2]) / sum(p.gaps[2:])),
        p.compressed,
        math.log((p.end - p.start) / SEC),
        math.log((a.end - a.start) / SEC),
        math.log1p((a.end - p.end) / SEC),
        a.start <= p.end,
    )
    windows = [depth[j - 50 : j] for j in (i, i - 1)]
    return a, t, tuple((*x, w.mean(), w[-1] - w[0], a.compressed) for w in windows)


def target(p, a, t, seq, stop, siblings):
    future = [m for m in seq if m.b == "1.0" and t < m.start <= t + 10 * SEC]
    if not future:
        return "missing"
    x = future[0]
    if len(future) > 1 and future[1].start == x.start:
        return "tie X"
    if max(x.start, x.end) >= stop:
        return "late X"
    if not 2 <= x.n <= 41 or min(x.gaps) <= 0:
        return "invalid X"
    if any(p.matches(m) or x.matches(m) for m in siblings):
        return "disputed"
    if a.matches(p):
        return "echo"
    return x


def cases(root):
    tags = read(root)
    counts, masked = Counter(), Counter()
    for line in (HERE / "plan.md").read_text().splitlines():
        if not line.startswith("| 20"):
            continue
        date, tag, other, limit, fold = map(str.strip, line.strip("|").split("|"))
        mat = loadmat(
            checked(root, f"S06/sw{date[2:4]}_{tag}prh10.mat"),
            variable_names=["fs", "p"],
            squeeze_me=True,
        )
        assert mat["fs"] == 10
        depth = mat["p"].astype(float)
        stop = min(
            len(depth) * 100000, int(limit) * SEC if limit != "end" else math.inf
        )
        siblings = [
            m for k in other.split(",") if k != "–" for m in tags[k] if m.b != "0.0"
        ]
        segments = defaultdict(list)
        for m in tags[tag]:
            segments[m.rec].append(m)
        print(
            "input",
            date,
            tag,
            len(segments),
            len(tags[tag]),
            sum(m.n for m in tags[tag]),
            min(m.start for m in tags[tag]) / SEC,
            max(m.end for m in tags[tag]) / SEC,
            stop / SEC,
        )
        for seq in segments.values():
            seq.sort(key=lambda m: (m.start, m.line))
            for p in seq:
                if p.b != "1.0":
                    continue
                counts["B"] += 1
                result = forecast(p, seq, depth, stop)
                if isinstance(result, str):
                    counts[result] += 1
                    continue
                a, t, features = result
                prefix = [
                    m if m.end <= t else replace(m, end=10**18, n=0, gaps=())
                    for m in seq
                    if m.start <= t
                ]
                assert forecast(p, prefix, depth, stop) == result
                counts["issued"] += 1
                x = target(p, a, t, seq, stop, siblings)
                reason = x if isinstance(x, str) else "scored"
                masked[a.compressed, reason] += 1
                print("issue", tag, p.line, a.line, int(a.compressed), reason)
                if isinstance(x, str):
                    continue
                strict = (
                    a.start > p.end and x.start - a.end >= SEC // 2 and not x.matches(a)
                )
                yield (
                    fold,
                    tag,
                    p.rec,
                    a.role,
                    t,
                    p.line,
                    a.line,
                    x.line,
                    strict,
                    x.n != 5,
                    features,
                )
    print("screen", counts, "by shape", masked)


def fit(x, y, test):
    train = x[~test]
    std = train.std(axis=0)
    z = np.divide(x - train.mean(axis=0), std, out=np.zeros_like(x), where=std > 1e-12)
    z = np.column_stack((np.ones(len(x)), z))
    u = z[~test]
    penalty = np.diag([1] + [10] * x.shape[1])
    beta = np.zeros(z.shape[1])
    for _ in range(50):
        pred = expit(u @ beta)
        gradient = u.T @ (pred - y[~test]) + penalty @ beta
        delta = np.linalg.solve((u.T * (pred * (1 - pred))) @ u + penalty, gradient)
        beta -= delta
        if max(abs(delta)) < 1e-10:
            return expit(z[test] @ beta), beta[-1]
    raise ArithmeticError("no convergence")


def predict(x, y, folds):
    p = np.empty(len(y))
    slopes = {}
    for f in np.unique(folds):
        mask = folds == f
        p[mask], slopes[str(f)] = fit(x, y, mask)
    return p, slopes


def errors(x, y, folds):
    base, _ = predict(x[:, :-1], y, folds)
    full, slopes = predict(x, y, folds)
    return (base - y) ** 2, (full - y) ** 2, base, full, slopes


def avg(v, groups):
    return float(np.mean([v[groups == f].mean() for f in np.unique(groups)]))


def main(root):
    rows = sorted(cases(root))
    folds, tags, strict, y = [np.array([r[i] for r in rows]) for i in (0, 1, 8, 9)]
    y = y.astype(float)
    x, early = np.array([r[-1] for r in rows], float).transpose(1, 0, 2)
    a, b, p, q, slopes = errors(x, y, folds)
    gain = avg(a - b, folds)
    print("slopes", slopes)
    print("P A X strict switch baseline full squared_errors")
    blocks = defaultdict(list)
    for i, r in enumerate(rows):
        print(*r[5:10], *(f"{v[i]:.10f}" for v in (p, q, a, b)))
        blocks[r[1:4]].append(i)
    print("group other_n switches compressed_n switches baseline full gain")
    mixed = 0
    for grouping in (tags, folds, np.repeat("pool", len(y))):
        for f in np.unique(grouping):
            mask = grouping == f
            totals = []
            for cue in [0, 1]:
                sub = mask & (x[:, -1] == cue)
                totals.extend((int(sub.sum()), int(y[sub].sum())))
            print(f, *totals, *(f"{v[mask].mean():.8f}" for v in (a, b, a - b)))
            if grouping is folds and totals[0] and totals[2] and y[mask].sum():
                mixed += 1
    print("equal folds", avg(a, folds), avg(b, folds), gain, "repeat", avg(y, folds))
    print("largest date", Counter(tags).most_common(1), len(rows))
    for f in np.unique(folds):
        keep = folds != f
        if len(np.unique(folds[keep])) >= 2:
            c, d, *_ = errors(x[keep], y[keep], folds[keep])
            print("omit", f, avg(c - d, folds[keep]))
    c, d, *_ = errors(early, y, folds)
    print(
        "earlier",
        avg(c - d, folds),
        "strict",
        strict.sum(),
        avg((a - b)[strict], folds[strict]),
    )
    movable = 0
    worlds = 1
    for ids in blocks.values():
        flags = x[ids, -1]
        variants = len({tuple(np.roll(flags, j)) for j in range(len(ids))})
        worlds *= variants
        if variants > 1:
            movable += len(ids)
    print(
        "mixed",
        mixed,
        2 ** (-mixed),
        sum(
            math.comb(mixed, j) * 0.8**j * 0.2 ** (mixed - j)
            for j in range(5, mixed + 1)
        ),
        "movable",
        movable,
        "worlds",
        worlds,
    )
    rng = random.Random(20261223)
    null = []
    for _ in range(499):
        rotated = x.copy()
        for key in sorted(blocks):
            ids = blocks[key]
            rotated[ids, -1] = np.roll(x[ids, -1], rng.randrange(len(ids)))
        control, _ = predict(rotated, y, folds)
        null.append(avg(a - (control - y) ** 2, folds))
    print(
        "rotation",
        np.mean(null),
        sum(v >= gain for v in null),
        (1 + sum(v >= gain for v in null)) / 500,
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
