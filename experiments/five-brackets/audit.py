"""T-1809. Run with the input root as only argument. See plan.md."""

import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

HERE = Path(__file__).resolve().parent
S = 1_000_000


@dataclass(frozen=True)
class Mark:
    line: int
    rec: str
    focal: str
    role: int
    t: int
    d: int
    n: int
    gaps: tuple
    bout: str

    @property
    def end(self):
        return self.t + self.d

    @property
    def five(self):
        return (
            self.n == 5
            and self.d > 0
            and min(self.gaps) > 0
            and abs(sum(self.gaps) - self.d) <= 2000
        )

    @property
    def q(self):
        return Fraction(sum(self.gaps[:2]), sum(self.gaps))

    @property
    def compressed(self):
        return self.q >= Fraction(3, 5)

    def matches(self, other):
        return self.n == other.n and all(abs(a - b) <= 2000 for a, b in zip(self.gaps, other.gaps))


def history(rows):
    fives = [m for m in rows if m.five]
    return (
        math.log1p(len(rows)),
        len(fives) / max(1, len(rows)),
        sum(m.compressed for m in fives) / max(1, len(fives)),
    )


def issue(b, rows, depth, stop):
    if not b.five:
        return "prior"
    candidates = sorted(
        (m for m in rows if m.focal == "0.0" and m.t > b.t and b.end < m.end <= b.end + 10 * S),
        key=lambda m: m.end,
    )
    if not candidates:
        return "no A"
    a = candidates[0]
    if len(candidates) > 1 and a.end == candidates[1].end:
        return "tie A"
    if not a.five:
        return "invalid A"
    t = a.end + S // 4
    if any(m.focal == "1.0" and m != b and b.t <= m.t <= t for m in rows):
        return "B started"
    if any(m.focal != "1.0" and m != a and a.t <= m.t <= t for m in rows):
        return "other start"
    i = a.t // 100000
    if t >= stop or i < 51 or not np.isfinite(depth[i - 51 : i]).all():
        return "coverage"
    past = [m for m in rows if m != b and a.t - 60 * S <= m.t and m.end < a.t]
    own = [m for m in past if m.focal == "1.0"]
    other = [m for m in past if m.focal != "1.0"]
    pace = min(((b.t - m.t) / S for m in own if m.t < b.t), default=60)
    x = (
        *history(own),
        *history(other),
        len({m.role for m in other}),
        math.log1p(pace),
        math.log(b.q / (1 - b.q)),
        b.compressed,
        a.compressed,
        math.log(b.d / S),
        math.log(a.d / S),
        math.log1p((a.end - b.end) / S),
        a.t <= b.end,
    )
    return (
        a,
        t,
        tuple((*x, p.mean(), p[-1] - p[0]) for p in (depth[i - 50 : i], depth[i - 51 : i - 1])),
    )


@dataclass
class Case:
    tag: str
    fold: str
    b: Mark
    a: Mark
    t: int
    features: tuple
    rows: list
    stop: int
    siblings: list

    @property
    def key(self):
        return self.tag, self.a.rec, self.a.role, self.a.compressed

    def target(self):
        future = [m for m in self.rows if m.focal == "1.0" and self.t < m.t <= self.t + 10 * S]
        if not future:
            return "missing"
        x = future[0]
        if (len(future) > 1 and future[1].t == x.t) or max(x.t, x.end) >= self.stop:
            return "tie or late"
        if not 2 <= x.n <= 41 or min(x.gaps) <= 0:
            return "invalid"
        if any(self.b.matches(m) or x.matches(m) for m in self.siblings):
            return "disputed"
        if self.a.matches(self.b):
            return "echo"
        return x


def cases(root):
    hashes = {
        f: h for h, f in map(str.split, (HERE.parent / "inputs.sha256").read_text().splitlines())
    }

    def checked(name):
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(name)
        return path

    tags = defaultdict(list)
    with checked("S19A/dswp-2014-2016-retagged-maor-2025.csv").open() as src:
        for j, r in enumerate(csv.DictReader(src), 2):

            def us(k, r=r):
                return round(Decimal(r[k]) * S)

            n = int(r["nClicks"])
            tags[r["Tag"][2:]].append(
                Mark(
                    j,
                    r["REC"],
                    r["Focal"],
                    int(r["Whale"]),
                    us("TsTo"),
                    us("Duration"),
                    n,
                    tuple(us(f"ICI{k}") for k in range(1, min(n, 41))),
                    r["Bout"],
                )
            )
    issues, flow = {}, Counter()
    for line in (HERE / "plan.md").read_text().splitlines():
        if not line.startswith("| 20"):
            continue
        date, tag, others, limit, fold = map(str.strip, line.strip("|").split("|"))
        mat = loadmat(
            checked(f"S06/sw{date[2:4]}_{tag}prh10.mat"),
            variable_names=["p", "fs"],
            squeeze_me=True,
        )
        assert mat["fs"] == 10
        depth = mat["p"].astype(float)
        stop = min(len(depth) * 100000, int(limit) * S if limit != "end" else math.inf)
        siblings = [m for k in others.split(",") for m in tags[k] if m.focal != "0.0"]
        segments = defaultdict(list)
        for m in sorted(tags[tag], key=lambda m: (m.t, m.line)):
            segments[m.rec].append(m)
        print(
            "input",
            date,
            tag,
            fold,
            len(segments),
            len(tags[tag]),
            sum(m.n for m in tags[tag]),
            min(m.t for m in tags[tag]) / S,
            max(m.end for m in tags[tag]) / S,
            stop / S,
        )
        for rows in segments.values():
            for b in rows:
                if b.focal != "1.0":
                    continue
                result = issue(b, rows, depth, stop)
                if isinstance(result, str):
                    flow[result] += 1
                    continue
                a, t, features = result
                prefix = [
                    m if m.end <= t else replace(m, d=10**14, n=0, gaps=())
                    for m in rows
                    if m.t <= t
                ]
                assert issue(b, prefix, depth, stop) == result
                issues[b.line] = Case(tag, fold, b, a, t, features, rows, stop, siblings)
    print("issued", len(issues), flow)
    return issues


def grouped(cases):
    groups = defaultdict(list)
    for i, c in cases.items():
        groups[c.key].append(i)
    return groups


def brackets(cases, summed=False):
    def duration(i):
        a = cases[i].a
        return sum(a.gaps) if summed else a.d

    triples = {}
    for ids in grouped(cases).values():
        v = sorted(ids, key=lambda i: (duration(i), cases[i].a.line))
        for tri in zip(v, v[1:], v[2:]):
            l, m, h = map(duration, tri)
            x, y, z = (cases[i].a.q for i in tri)
            if l < m < h and (y - x) * (y - z) > 0:
                sign = 1 if y > x else -1
                w = Fraction(h - m, h - l)
                triples[tri] = (sign * w, -sign, sign * (1 - w))
    return triples


def binary(cases, bout=False):
    groups = defaultdict(list)
    for i, c in cases.items():
        if not bout or c.a.bout:
            groups[(*c.key[:3], c.a.bout if bout else "", c.a.compressed)].append(i)
    gaps = []
    for key, ids in groups.items():
        other = groups.get((*key[:-1], False))
        if key[-1] and other:
            gaps.append(min(cases[i].a.d for i in ids) - max(cases[i].a.d for i in other))
            if gaps[-1] <= 0:
                pair = min(ids, key=lambda i: cases[i].a.d), max(other, key=lambda i: cases[i].a.d)
                print(
                    "crossing A lines and bouts", [(cases[i].a.line, cases[i].a.bout) for i in pair]
                )
    print(
        "by bout" if bout else "by REC",
        "binary mixed / positive gaps / min,max us",
        len(gaps),
        sum(g > 0 for g in gaps),
        min(gaps, default=None),
        max(gaps, default=None),
    )


def predict(cases, y, earlier=0):
    out = {}
    for fold in sorted({c.fold for c in cases.values()}):
        train = [i for i in cases if cases[i].fold != fold]
        test = [i for i in cases if cases[i].fold == fold]
        x = np.array([cases[i].features[earlier] for i in train + test])
        n = len(train)
        sd = x[:n].std(0)
        x = (x - x[:n].mean(0)) / np.where(sd > 0, sd, 1)
        x[:, sd == 0] = 0
        x = np.column_stack((np.ones(len(x)), x))
        yy = np.array([y[i] for i in train])

        def loss(b, x=x, n=n, yy=yy):
            z = x[:n] @ b
            penalty = b * 10
            penalty[0] = b[0]
            return (
                np.sum(np.logaddexp(0, z) - yy * z) + b @ penalty / 2,
                x[:n].T @ (expit(z) - yy) + penalty,
            )

        fit = minimize(loss, np.zeros(x.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-7})
        if np.max(abs(fit.jac)) > 1e-5:
            raise ValueError(fit.message)
        out.update(zip(test, expit(x[n:] @ fit.x)))
    return out


def weights(triples, cases):
    counts = Counter(cases[m].fold for _, m, _ in triples)
    for tri, w in triples.items():
        n = len(counts) * counts[cases[tri[1]].fold]
        yield tri, tuple(Fraction(v, n) for v in w)


def coefficients(triples, cases):
    co = Counter()
    for tri, w in weights(triples, cases):
        co.update(dict(zip(tri, w)))
    return co


def bounds(triples, cases):
    by_duration = defaultdict(Counter)
    for i, v in coefficients(triples, cases).items():
        c = cases[i]
        by_duration[c.key][c.a.d] += v
    mono = free = 0
    for durations in by_duration.values():
        level = peak = 0
        for d in sorted(durations):
            level += durations[d]
            peak = max(peak, abs(level))
            free += max(0, durations[d])
        assert level == 0
        mono += peak
    print("symmetric limits monotone / unrestricted", float(mono), float(free))


def calibrated(triples, cases, y):
    co = coefficients(triples, cases)
    lo = hi = 0
    for ids in grouped({i: cases[i] for i in co}).values():
        total = sum(y[i] for i in ids)
        values = []
        for direction in (1, -1):
            steps = [(0, 0)]
            for d in sorted({cases[i].a.d for i in ids}):
                above = [i for i in ids if direction * (cases[i].a.d - d) >= 0]
                steps.append((len(above), sum(co[i] for i in above)))
            for n, u in steps:
                if n == total:
                    values.append(u)
                for m, v in steps:
                    if n < total < m:
                        values.append(u + (v - u) * Fraction(total - n, m - n))
        lo += min(values)
        hi += max(values)
    print("calibrated", float(lo), float(hi))


def completion(triples, cases, y):
    co = coefficients(triples, cases)
    observed = sum(w * y[i] for i, w in co.items() if i in y)
    print(
        "completion",
        *(float(observed + sum(f(0, w) for i, w in co.items() if i not in y)) for f in (min, max)),
    )


def contrast(co, v):
    return math.fsum(float(w) * v[i] for i, w in co.items())


def describe(name, triples, cases, y, residual):
    co = coefficients(triples, cases)
    strong = weak = 0
    for tri, w in weights(triples, cases):
        for i, v in zip(tri, w):
            strong -= min(0, v) * y[i]
            weak += max(0, v) * y[i]
    print(
        name,
        len(triples),
        len(co),
        sum(y[i] for i in co),
        *(f"{v:.7f}" for v in (strong, weak, weak - strong, contrast(co, residual))),
    )


def rotate(cases, residual, co):
    rng = random.Random(20261223)
    groups = [
        sorted(ids, key=lambda i: (cases[i].t, i)) for _, ids in sorted(grouped(cases).items())
    ]
    observed = contrast(co, residual)
    draws = []
    for _ in range(999):
        rotated = {}
        for ids in groups:
            k = rng.randrange(len(ids))
            rotated.update(zip(ids, (residual[i] for i in ids[-k:] + ids[:-k])))
        draws.append(contrast(co, rotated))
    print("rotation", np.mean(draws), (1 + sum(d >= observed for d in draws)) / 1000)


def main(root):
    issued = cases(root)
    binary(issued)
    planned = brackets(issued)
    alternate = brackets(issued, summed=True)
    print(
        "support",
        len(planned),
        len(coefficients(planned, issued)),
        Counter(issued[m].tag for _, m, _ in planned),
    )
    targets = {i: c.target() for i, c in issued.items()}
    y = {i: int(x.n != 5) for i, x in targets.items() if isinstance(x, Mark)}
    print("returns", Counter((issued[i].a.compressed, y.get(i, x)) for i, x in targets.items()))
    completion(planned, issued, y)
    scored = {i: issued[i] for i in y}
    binary(scored)
    base = predict(scored, y)
    residual = {i: y[i] - base[i] for i in y}
    strict = {
        i
        for i, c in scored.items()
        if c.a.t > c.b.end and targets[i].t >= c.a.end + S // 2 and not c.a.matches(targets[i])
    }
    for i, c in issued.items():
        print(
            "case",
            i,
            c.a.line,
            targets[i].line if i in y else targets[i],
            y.get(i, "-"),
            base.get(i, "-"),
            int(i in strict),
        )

    def complete(triples, keep):
        return {t: w for t, w in triples.items() if all(i in keep for i in t)}

    triples = complete(planned, scored)
    informative = set()
    for t, w in planned.items():
        d = sum(k * y[i] for i, k in zip(t, w)) if t in triples else None
        if d:
            informative.add(issued[t[1]].fold)
        print("bracket", *t, "peak" if w[1] < 0 else "trough", float(d) if d is not None else "-")
    print("informative", sorted(informative), 2 ** -len(informative))
    print("sample triples distinct changes strong weak raw adjusted")
    describe("all", triples, scored, y, residual)
    for field in ("tag", "fold"):
        for key in sorted({getattr(c, field) for c in issued.values()}):
            ids = {i for i in scored if getattr(scored[i], field) == key}
            describe(key, complete(triples, ids), scored, y, residual)
    describe("strict", complete(triples, strict), scored, y, residual)
    describe("summed", complete(alternate, scored), scored, y, residual)
    earlier = predict(scored, y, 1)
    describe("earlier", triples, scored, y, {i: y[i] - earlier[i] for i in y})
    counts = Counter(scored[m].tag for _, m, _ in triples)
    first = next(c.tag for c in issued.values() if counts[c.tag] == max(counts.values()))
    for key in [first] + sorted({c.fold for c in scored.values()}):
        keep = {i: c for i, c in scored.items() if key not in (c.tag, c.fold)}
        refit = predict(keep, y)
        describe(
            "drop-" + key, complete(triples, keep), keep, y, {i: y[i] - refit[i] for i in keep}
        )
    bounds(triples, scored)
    calibrated(triples, scored, y)
    binary(issued, bout=True)
    binary(scored, bout=True)
    same = {}
    print("missing Bout", sum(not c.a.bout for c in issued.values()))
    for tri, w in planned.items():
        labels = {issued[i].a.bout for i in tri}
        times = [issued[i].t for i in tri]
        if len(labels) == 1 and "" not in labels:
            same[tri] = w
        print("span", *tri, (max(times) - min(times)) / S, tri in same, tri in triples)
    print("issued same Bout", len(same))
    describe("same Bout", complete(same, scored), scored, y, residual)
    rotate(scored, residual, coefficients(triples, scored))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
