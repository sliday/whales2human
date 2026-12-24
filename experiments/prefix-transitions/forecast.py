"""T02. Compare changes across and inside openings on identical S19A forecasts."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, pairwise
import json
from math import log, log2, sqrt
from pathlib import Path
from statistics import mean

DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = "106a 114b 119a 061b 078a 085a 090a".split()
LATER = "091a 097a 100b 103a 115b 133a 134a".split()
PAIRS = (("078a", "085a"), ("114b", "133a"), ("091a", "097a"))
FLAGS = dict(
    zip("061b 078a 085a 106a 114b 119a".split(), [26830, 35600, 34260, 30655, 23390, 33470])
)
SEC = 1_000_000
EDGES = [50000, 80000, 110000, 150000, 200000, 270000, 370000]


def group(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[key(r)].append(r)
    return groups


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    start: int
    gaps: tuple

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def marks(self):
        return tuple(accumulate(self.gaps, initial=self.start))

    @property
    def tempo(self):
        return sum(self.gaps[:2]) / 2


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S19A SHA-256")

    def us(v):
        return round(Decimal(v or "0") * SEC)

    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            k = int(r["Whale"])
            if r["Tag"] == "sw133b" and not r["Focal"] and k > 1 and r["IDN"] == "0":
                continue
            if k < 1 or float(r["Focal"]) != (k == 1) or (int(r["IDN"]) != 0) != (k == 1):
                raise ValueError(f"Inconsistent assignment in row {i}")
            gaps = []
            for j in range(1, int(r["nClicks"])):
                v = us(r[f"ICI{j}"])
                if v <= 0:
                    break
                gaps.append(v)
            yield Call(i, r["REC"], k, us(r["TsTo"]), tuple(gaps))


def match(u, v):
    return len(u) == len(v) and all(abs(x - y) <= 2000 for x, y in zip(u, v))


def disputes(calls):
    bad = set()
    for block in group(
        (a for a in calls if a.role == 1 and a.gaps), lambda a: (a.tag[:3], len(a.gaps))
    ).values():
        for a, b in combinations(block, 2):
            if a.tag != b.tag and match(a.gaps, b.gaps):
                bad.update((a.row, b.row))
    return bad


@dataclass(frozen=True)
class Issue:
    a: Call
    raw: tuple
    within: tuple
    across: tuple
    target: Call | None = None

    @property
    def tag(self):
        return self.a.tag


def valid(a, n):
    return len(a.gaps) >= n and all(15000 <= x <= 600000 for x in a.gaps[:n])


def issue(a, seq, bad):
    """Only prefix information at issue, apart from retrospective B credit QC."""
    if not valid(a, 3):
        return "short or invalid A"
    t = a.marks[3]
    if a.tag in FLAGS and t + 5 * SEC >= (FLAGS[a.tag] - 30) * SEC:
        return "release"
    other = [b for b in seq if b.row != a.row and b.start <= t]
    if any(b.start >= a.start for b in other):
        return "competing onset"
    if any(b.role == 1 and any(a.start <= m <= t for m in b.marks) for b in other):
        return "B active"
    if any(
        abs(u - v) <= 2000
        for b in other
        for u in b.marks
        if a.start - 2000 <= u <= t
        for v in a.marks[:4]
    ):
        return "collision"
    if any(
        a.start - b.start <= SEC
        and len(b.gaps) >= 2
        and b.marks[2] <= t
        and match(b.gaps[:2], a.gaps[:2])
        for b in other
    ):
        return "echo"
    if len(other) < 2:
        return "missing history"
    p, q = other[-2:]
    if p.start == q.start or (len(other) > 2 and other[-3].start == p.start):
        return "ambiguous history"
    if q.start - p.start > 10 * SEC or a.start - q.start > 10 * SEC:
        return "old history"
    if any(not valid(b, 2) or b.marks[2] >= a.start for b in (p, q)):
        return "prior prefix"
    recent = [b for b in other if b.start >= a.start - 10 * SEC]
    bs = [b for b in recent if b.role == 1]
    if not bs or (len(bs) > 1 and bs[-1].start == bs[-2].start):
        return "no unique B"
    if any(b.row in bad for b in (p, q, bs[-1])):
        return "credit"
    times = (t - bs[-1].start, q.start - p.start, a.start - q.start, p.tempo, q.tempo, *a.gaps[:3])
    raw = tuple(log(x / SEC) for x in times) + (
        (t - a.start) / SEC,
        int(p.role == 1),
        int(q.role == 1),
        len(bs),
        len(recent) - len(bs),
    )
    return Issue(
        a,
        raw,
        tuple(bisect_right(EDGES, x) for x in a.gaps[:3]),
        tuple(bisect_right(EDGES, b.tempo) for b in (p, q, a)),
    )


def target(a, seq, bad):
    t = a.marks[3]
    later = [b for b in seq if b.start > t]
    if not later or later[0].start > t + 5 * SEC:
        return "missing or late"
    if later[0].start <= t + SEC // 10:
        return "early"
    if len(later) > 1 and later[0].start == later[1].start:
        return "tied"
    if later[0].row in bad:
        return "disputed target"
    return later[0]


def select(calls):
    from dataclasses import replace

    bad = disputes(calls)
    counts = {tag: Counter() for tag in DEV + LATER}
    rows = []
    for block in group((c for c in calls if c.tag in counts), lambda c: c.rec).values():
        seq = sorted(block, key=lambda c: (c.start, c.row))
        for a in seq:
            if a.role == 1:
                continue
            count = counts[a.tag]
            r = issue(a, seq, bad)
            if isinstance(r, str):
                count[r] += 1
                continue
            b = target(a, seq, bad)
            count[b if isinstance(b, str) else "scored"] += 1
            rows.append(r if isinstance(b, str) else replace(r, target=b))
    return rows, counts


def training(tags, t):
    same = next((p for p in PAIRS if t in p), (t,))
    return tuple(k for k in tags if k not in same)


def table(triples):
    pairs = Counter(pair for triple in triples for pair in pairwise(triple))
    totals = Counter()
    for (x, _), n in pairs.items():
        totals[x] += n

    def drop(triple):
        x, y, z = triple
        return log2((pairs[x, y] + 0.5) / (totals[x] + 4)) - log2(
            (pairs[y, z] + 0.5) / (totals[y] + 4)
        )

    return drop


def ridge(xs, ys):
    """Population scaling, intercept via centering, Gaussian elimination."""
    centers = list(map(mean, zip(*xs)))
    scale = [sqrt(mean((v - m) ** 2 for v in col)) or 1 for m, col in zip(centers, zip(*xs))]

    def standard(row):
        return [(v - m) / s for v, m, s in zip(row, centers, scale, strict=True)]

    z = list(zip(*map(standard, xs)))
    intercept = mean(ys)
    mat = [
        [sum(a * b for a, b in zip(u, v)) + 10 * (i == j) for j, v in enumerate(z)]
        + [sum(a * (y - intercept) for a, y in zip(u, ys))]
        for i, u in enumerate(z)
    ]
    for i, row in enumerate(mat):
        pivot = row[i]
        mat[i] = [x / pivot for x in row]
        for j, r in enumerate(mat):
            if j != i:
                mat[j] = [x - r[i] * y for x, y in zip(r, mat[i])]
    coef = [r[-1] for r in mat]

    def predict(x):
        return min(1.0, max(0.0, intercept + sum(b * t for b, t in zip(coef, standard(x)))))

    return predict, coef[-1] / scale[-1]


def run(rows, dev):
    from functools import lru_cache

    @lru_cache(None)
    def tables(tags):
        train = [r for r in rows if r.tag in tags]
        return table(r.within for r in train), table(r.across for r in train)

    def design(r, tags):
        w, c = tables(training(tags, r.tag))
        x, y, z = r.across
        return r.raw + (w(r.within), c(r.across)), c((y, x, z))

    def variants(x):
        return x[:-2], x[:-1], x[:-2] + x[-1:], x

    @lru_cache(None)
    def fit(tags):
        train = [r for r in rows if r.tag in tags and r.target]
        ys = [int(r.target.role == 1) for r in train]
        designs = [variants(design(r, tags)[0]) for r in train]
        return mean(ys), [ridge(xs, ys) for xs in zip(*designs)]

    scores = []
    for tag in dev + LATER:
        tags = training(dev, tag)
        rate, models = fit(tags)
        part = [r for r in rows if r.tag == tag and r.target]
        for block in group(part, lambda r: (r.a.rec, r.a.role)).values():
            inputs = [design(r, tags) for r in block]
            cues = [x[-1] for x, _ in inputs]
            for i, (r, (x, rev)) in enumerate(zip(block, inputs)):
                y = int(r.target.role == 1)
                raw, within, across, full = [m(v) for (m, _), v in zip(models, variants(x))]

                def alt(c):
                    return (models[-1][0](x[:-1] + (c,)) - y) ** 2

                scores.append(
                    dict(
                        tag=tag,
                        rec=r.a.rec,
                        A=r.a.row,
                        target=r.target.row,
                        lead=(r.target.start - r.a.marks[3]) / SEC,
                        y=y,
                        W=x[-2],
                        C=x[-1],
                        rate=rate,
                        raw=raw,
                        within=within,
                        across=across,
                        full=full,
                        reverse_loss=alt(rev) if rev != x[-1] else None,
                        shift_loss=mean(alt(c) for j, c in enumerate(cues) if i != j)
                        if len(set(cues)) > 1
                        else None,
                    )
                )
    return scores, fit(tuple(dev))[1][-1][1]


def loss(r, key):
    return r[key] if key.endswith("_loss") else (r[key] - r["y"]) ** 2


def compare(rows, base="within", full="full"):
    subset = [r for r in rows if r[base] is not None]
    by_date = group(subset, lambda r: r["tag"])
    if not by_date:
        return {"n": 0}

    def avg(key, block):
        return mean(loss(r, key) for r in block)

    a, b = ([avg(k, block) for block in by_date.values()] for k in (base, full))
    delta = [x - y for x, y in zip(a, b)]
    deleted = [(sum(delta) - x) / (len(delta) - 1) for x in delta] if len(delta) > 1 else []
    return dict(
        n=len(subset),
        dates=len(a),
        base=mean(a),
        full=mean(b),
        gain=100 * (1 - mean(b) / mean(a)) if mean(a) else None,
        wins=sum(d > 0 for d in delta),
        deletion=[min(deleted), max(deleted)] if deleted else [],
    )


def analyze(calls):
    rows, counts = select(calls)
    scores, slope = run(rows, DEV)
    sizes = Counter(r["tag"] for r in scores)
    omit = min(DEV, key=lambda t: (-sizes[t], t))
    refit, refit_slope = run(rows, [t for t in DEV if t != omit])
    report = dict(counts=counts, slope=slope, omit=omit, refit_slope=refit_slope)
    for label, tags in [("development", DEV), ("later", LATER)]:
        part = [r for r in scores if r["tag"] in tags]
        subset = [r for r in refit if r["tag"] in tags]
        report[label] = dict(
            screened=sum(sum(counts[t].values()) for t in tags),
            issues=sum(r.tag in tags for r in rows),
            segments=len({r["rec"] for r in part}),
            positives=sum(r["y"] for r in part),
            primary=compare(part),
            prevalence=compare(part, "rate"),
            raw=compare(part, "raw"),
            head_to_head=compare(part, "within", "across"),
            refit=compare(subset),
            reverse=compare(part, "reverse_loss"),
            shift=compare(part, "shift_loss"),
            longer=compare([r for r in part if r["lead"] > 0.3]),
        )
    return report, scores, refit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, help="Private directory for case-level checks")
    args = parser.parse_args()
    report, scores, refit = analyze(list(read(args.input)))
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        for name, data in [("cases", scores), ("refit", refit)]:
            with (args.out / (name + ".csv")).open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
        (args.out / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    for tag in DEV + LATER:
        part = [r for r in scores if r["tag"] == tag]
        print(tag, dict(report["counts"][tag]), sum(r["y"] for r in part), compare(part))
    for label in ("development", "later"):
        print(label, json.dumps(report[label]))
        part = [r for r in scores if r["tag"] in (DEV if label == "development" else LATER)]
        print("largest added error", max(part, key=lambda r: loss(r, "full") - loss(r, "within")))
    print("C slope", report["slope"], "without", report["omit"], report["refit_slope"])


if __name__ == "__main__":
    main()
