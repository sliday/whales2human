"""Which of two recently marked roles starts next? Local annotations only."""

import csv
import hashlib
import itertools
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

EARLY = ["106a", "114b", "119a", "061b", "078a", "085a", "090a"]
LATE = ["091b", "097a", "100b", "115b", "133b", "134a"]
TAGS = EARLY + LATE
S = 1000000


@dataclass(frozen=True)
class Mark:
    i: int
    role: int
    t: int
    x: int
    y: int

    @property
    def valid(self):
        return 20000 <= self.x <= 600000 and 20000 <= self.y <= 600000

    @property
    def end(self):
        return self.t + self.x + self.y

    @property
    def sign(self):
        return (self.x > self.y) - (self.x < self.y)


def inputs(folder):
    manifest = Path(__file__).with_name("inputs.tsv").read_text().splitlines()
    if len(manifest) != 2:
        raise ValueError("expected two files")
    for line, expected in zip(manifest, ("dialogues.csv", "retag.csv"), strict=True):
        digest, name, _ = line.split("\t")
        path = Path(folder) / expected
        if name != expected or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"check {expected}")
        yield path


def ticks(x):
    return round(Decimal(x) * S)


def split(rows):
    start = 0
    for i in range(1, len(rows)):
        if rows[i].t - rows[i - 1].t > 8 * S:
            yield rows[start:i]
            start = i
    if rows:
        yield rows[start:]


def sections(path):
    recs = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            rec = row["REC"]
            if rec[2:6] in TAGS:
                recs[rec].append(
                    Mark(
                        i,
                        int(row["Whale"]),
                        *(ticks(row[k]) for k in ("TsTo", "ICI1", "ICI2")),
                    )
                )
    for rec, rows in sorted(recs.items()):
        for part in split(sorted(rows, key=lambda r: (r.t, r.i))):
            yield rec, part


def vote(signs):
    a, b, c = signs
    return a * b if b == -c else 0


def adjust(weights, v):
    b, c = weights
    b *= 1 + (v == 1)
    c *= 1 + (v == -1)
    return F(b, b + c)


@dataclass(frozen=True)
class Issue:
    marks: tuple
    counts: tuple
    weights: tuple
    last_c: bool
    spaced: bool = False

    @property
    def a(self):
        return self.marks[0]

    @property
    def signs(self):
        return tuple(m.sign for m in self.marks)

    @property
    def vote(self):
        return vote(self.signs)

    @property
    def roles(self):
        return tuple(m.role for m in self.marks)

    def probs(self):
        return (
            F(2, 3),
            F(1 if self.last_c else 2, 3),
            adjust(self.counts, 0),
            adjust(self.weights, 0),
            adjust(self.weights, self.vote),
            adjust(self.weights, -self.vote),
        )


def issue(rows, i):
    a = rows[i]
    if not a.valid:
        return "opening"
    if (i and rows[i - 1].t == a.t) or (i + 1 < len(rows) and rows[i + 1].t <= a.end):
        return "busy"
    h = [m for m in rows[:i] if m.t >= a.t - 30 * S]
    if len({m.t for m in h}) != len(h):
        return "tie"
    refs = {}
    for m in reversed(h):
        if m.role != a.role:
            refs.setdefault(m.role, m)
            if len(refs) == 2:
                break
    if len(refs) < 2:
        return "short"
    b, c = refs.values()
    if any(not m.valid or m.end >= a.t for m in (b, c)):
        return "reference"
    hist = Counter(m.role for m in h)
    followers = [
        v.role for u, v in itertools.pairwise(h) if u.role == a.role and v.role in refs
    ]
    last = followers[-1] if followers else None
    counts = (2 + hist[b.role], 1 + hist[c.role])
    w = tuple(
        n + followers.count(r) + 2 * (last == r)
        for r, n in zip(refs, counts, strict=True)
    )
    return Issue((a, b, c), counts, w, last == c.role)


def decisions(rows):
    issued = []
    rejected = Counter()
    prev = None
    for i in range(len(rows)):
        q = issue(rows, i)
        if isinstance(q, str):
            rejected[q] += 1
        else:
            if prev is None or q.a.t - prev > 8 * S:
                q = replace(q, spaced=True)
                prev = q.a.t
            issued.append((i, q))
    return issued, rejected


def outcome(q, rows, i):
    if i + 1 == len(rows) or rows[i + 1].t > q.a.t + 8 * S:
        return "end"
    n = rows[i + 1]
    if i + 2 < len(rows) and rows[i + 2].t == n.t:
        return "tie"
    if n.t - q.a.end < 100000:
        return "soon"
    return dict(zip(q.roles, ("self", "B", "C"), strict=True)).get(n.role, "other")


def losses(q, y, signs):
    base = tuple((p - y) ** 2 for p in q.probs())
    rotated = sum(
        n * (adjust(q.weights, vote((s, *q.signs[1:]))) - y) ** 2
        for s, n in Counter(signs).items()
    ) / len(signs)
    return (*base, rotated)


@dataclass(frozen=True)
class Case:
    rec: str
    q: Issue
    target: int | None
    result: str
    movable: bool
    loss: tuple

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def group(self):
        return "133+134" if self.tag in ("133b", "134a") else self.tag

    @property
    def hit(self):
        return (self.result, self.q.vote) in (("B", 1), ("C", -1))


def panel(path):
    cases = []
    audit = defaultdict(Counter)
    for rec, rows in sections(path):
        issued, rej = decisions(rows)
        counts = audit[rec[2:6]]
        counts.update(rej)
        counts["total"] += len(rows)
        counts["issued"] += len(issued)
        pools = defaultdict(list)
        for _, q in issued:
            pools[q.roles].append(q.a.sign)
        for i, q in issued:
            result = outcome(q, rows, i)
            target = None if result == "end" else rows[i + 1].i
            signs = pools[q.roles]
            movable = len({vote((s, *q.signs[1:])) for s in signs}) > 1
            loss = losses(q, int(result == "B"), signs) if result in ("B", "C") else ()
            cases.append(Case(rec, q, target, result, movable, loss))
    for cnt in audit.values():
        assert 2 * cnt["total"] == sum(cnt.values())
    return cases, audit


def mean(rows):
    return tuple(F(sum(col), len(col)) for col in zip(*rows, strict=True))


def mean_groups(d):
    return mean([mean(v) for v in d.values()])


def mix(linear, quad):
    w = max(0, min(1, linear / quad)) if quad else 0
    return w, 2 * w * linear - w * w * quad


def metrics(cases):
    d = defaultdict(list)
    for c in cases:
        if c.loss:
            p, u = c.q.probs()[3:5]
            d[c.group].append(
                (*c.loss, (int(c.result == "B") - p) * (u - p), (u - p) ** 2)
            )
    return mean_groups(d)


def report(label, cases):
    rows = [c for c in cases if c.loss]
    upd = [c for c in rows if c.q.vote]
    groups = len({c.group for c in rows})
    ug = len({c.group for c in upd})
    print(
        label,
        len(cases),
        len(rows),
        groups,
        sum(c.result == "B" for c in rows),
        len(upd),
        ug,
        sum(c.hit for c in upd),
        sum(c.movable for c in rows),
        end=" ",
    )
    v = metrics(rows)
    if not v:
        print("NA")
        return
    print(*(f"{float(x):.7f}" for x in (*v[:7], v[3] - v[4], v[8], *mix(*v[7:]))))


def contrast(cases):
    v = metrics(cases)
    return v[3] - v[4] if v else None


def verdict(cases, retag):
    scored = [c for c in cases if c.loss]
    groups = {c.group for c in scored}
    updates = [c for c in scored if c.q.vote]
    if (
        len(scored) < 40
        or len(groups) < 4
        or len(updates) < 15
        or len({c.group for c in updates}) < 3
    ):
        return "INCONCLUSIVE: support"
    v = metrics(scored)
    later = [c for c in scored if c.tag in LATE]
    gains = [contrast([c for c in scored if c.group != g]) for g in groups] + [
        contrast(later),
        contrast(retag),
    ]
    if (
        v[3] - v[4] < F(5, 1000)
        or v[4] >= min(*v[:3], v[5], v[6])
        or any(x is not None and x <= 0 for x in gains)
    ):
        return "FAIL"
    if None in gains or len({c.group for c in later if c.q.vote}) < 2:
        return "INCONCLUSIVE: secondary support"
    return "PASS (exploratory only)"


def summarize(path):
    cases, audit = panel(path)
    print(path.name, "starts opening busy tie short reference issued")
    for tag in TAGS:
        print(
            tag,
            *(
                audit[tag][k]
                for k in [
                    "total",
                    "opening",
                    "busy",
                    "tie",
                    "short",
                    "reference",
                    "issued",
                ]
            ),
        )
    print("group cue B C end tie soon self other")
    groups = sorted({c.group for c in cases})
    for group in ["all", *groups]:
        for v in (1, -1, 0):
            counts = Counter(
                c.result
                for c in cases
                if (group == "all" or c.group == group) and c.q.vote == v
            )
            print(
                group,
                v,
                *(counts[k] for k in ["B", "C", "end", "tie", "soon", "self", "other"]),
            )
    print(
        "panel issued scored groups B updates ug hits movable recent last activity history order reverse rotated gain expected mix upper"
    )
    for name, part in [
        ("all", cases),
        ("earlier", [c for c in cases if c.tag in EARLY]),
        ("later", [c for c in cases if c.tag in LATE]),
        ("2ms", [c for c in cases if all(abs(m.x - m.y) >= 2000 for m in c.q.marks)]),
        ("spaced", [c for c in cases if c.q.spaced]),
    ]:
        report(name, part)
        for g in sorted({c.group for c in part}):
            report(name + ":" + g, [c for c in part if c.group == g])
            report(name + "-" + g, [c for c in part if c.group != g])
    return cases


if __name__ == "__main__":
    a, b = inputs(sys.argv[1])
    print("Primary:", verdict(summarize(a), summarize(b)))
