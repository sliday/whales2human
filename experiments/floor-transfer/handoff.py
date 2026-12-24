"""Is a shift toward an earlier third role followed by that role?"""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

S = 1_000_000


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
    def span(self):
        return self.x + self.y

    @property
    def end(self):
        return self.t + self.span

    @property
    def z(self):
        return F(self.x - self.y, self.span)


def sign(x):
    return (x > 0) - (x < 0)


def tilt(p, vote):
    return (p * 2) / (1 + p) if vote > 0 else p / (2 - p) if vote < 0 else p


def distance(x, b, c):
    return abs(x - b) - abs(x - c)


@dataclass(frozen=True)
class Issue:
    a: Mark
    b: Mark
    c: Mark
    p: Mark
    aba: bool
    activity: F
    history: F

    def shift(self, z):
        return sign(
            distance(z, self.b.z, self.c.z) - distance(self.p.z, self.b.z, self.c.z)
        )

    def votes(self):
        a, b, c, p = self.a, self.b, self.c, self.p
        v = self.shift(a.z)
        tempo = sign(
            distance(a.span, b.span, c.span) - distance(p.span, b.span, c.span)
        )
        return (
            v,
            -v,
            sign(distance(a.z, b.z, c.z)),
            -sign(distance(p.z, b.z, c.z)),
            tempo,
            self.shift(-a.z),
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
    if not h or h[-1].role == a.role:
        return "no_B"
    b = h[-1]
    p = next((m for m in reversed(h) if m.role == a.role), None)
    c = next((m for m in reversed(h) if m.role not in (a.role, b.role)), None)
    if not p or not c:
        return "short"
    if any(not m.valid or m.end >= a.t for m in (p, b, c)):
        return "reference"
    activity = F(1 + sum(m.role == c.role for m in h), 3 + len(h))
    weighted = h + [m for m in h if a.t - m.t <= 8 * S]
    followers = [v for u, v in pairwise(h) if u.role == a.role]
    weighted += followers + 2 * followers[-1:]
    history = F(1 + sum(m.role == c.role for m in weighted), 3 + len(weighted))
    return Issue(a, b, c, p, p == h[-2], activity, history)


UNRESOLVED = ("end", "tie", "soon")


def outcome(q, rows, i):
    roles = {q.a.role: "A", q.b.role: "B", q.c.role: "C"}

    def step(j):
        if j >= len(rows) or rows[j].t > q.a.t + 8 * S:
            return "end"
        if j + 1 < len(rows) and rows[j + 1].t == rows[j].t:
            return "tie"
        if j == i + 1 and rows[j].t - q.a.end < 100000:
            return "soon"
        return roles.get(rows[j].role, "other")

    first = step(i + 1)
    return first, step(i + 2) if first == "C" else "-"


def split(rows):
    start = 0
    for j in range(1, len(rows)):
        if rows[j].t - rows[j - 1].t > 8 * S:
            yield rows[start:j]
            start = j
    if rows:
        yield rows[start:]


@dataclass(frozen=True)
class Case:
    rec: str
    q: Issue
    spaced: bool
    target: int | None
    result: str
    follow: str
    movable: bool
    loss: tuple
    bounds: tuple

    @property
    def group(self):
        tag = self.rec[2:6]
        return "133+134" if tag in ("133b", "134a") else tag

    @property
    def v(self):
        return self.q.shift(self.q.a.z)


def segment(rec, rows):
    pools = defaultdict(list)
    decisions = []
    rejected = Counter()
    prev = None
    for i in range(len(rows)):
        q = issue(rows, i)
        if isinstance(q, str):
            rejected[q] += 1
            continue
        spaced = prev is None or q.a.t - prev > 8 * S
        if spaced:
            prev = q.a.t
        key = (q.a.role, q.b.role, q.c.role)
        pools[key].append(q.a.z)
        decisions.append((i, q, spaced, key))
    cases = []
    for i, q, spaced, key in decisions:
        result, follow = outcome(q, rows, i)
        target = None if result == "end" else rows[i + 1].i
        y = int(result == "C")
        p = q.history
        probs = (q.activity, p, *(tilt(p, v) for v in q.votes()))
        votes = [q.shift(z) for z in pools[key]]
        rotation = sum((tilt(p, v) - y) ** 2 for v in votes) / len(votes)
        loss = tuple((f - y) ** 2 for f in probs) + (rotation,)
        labels = (0, 1) if result in UNRESOLVED else (y,)
        gains = [(p - t) ** 2 - (probs[2] - t) ** 2 for t in labels]
        cases.append(
            Case(
                rec,
                q,
                spaced,
                target,
                result,
                follow,
                len(set(votes)) > 1,
                loss,
                (min(gains), max(gains)),
            )
        )
    return cases, rejected


@dataclass(frozen=True)
class Summary:
    n: int
    g: int
    u: int
    ug: int
    e: int
    eg: int
    movable: int
    loss: tuple
    bounds: tuple
    best: F

    @property
    def gain(self):
        return self.loss[1] - self.loss[2]


def means(rows):
    return tuple(sum(col) / len(col) for col in zip(*rows, strict=True))


def summary(cases):
    if not cases:
        return None
    by = defaultdict(list)
    for c in cases:
        change = tilt(c.q.history, c.v) - c.q.history
        by[c.group].append((*c.loss, *c.bounds, change**2))
    *loss, low, high, quad = means([means(rows) for rows in by.values()])
    slope = loss[1] - loss[2] + quad
    t = min(1, max(0, slope / (2 * quad))) if quad else 0
    voting = [c.group for c in cases if c.v]
    events = [c.group for c in cases if c.result == "C"]
    return Summary(
        len(cases),
        len(by),
        len(voting),
        len(set(voting)),
        len(events),
        len(set(events)),
        sum(c.movable for c in cases),
        tuple(loss),
        (low, high),
        t * (slope - t * quad),
    )


def verdict(s, omissions, resolved, late, retag):
    if not s or s.n < 40 or s.g < 4 or s.u < 15 or s.ug < 3 or s.e < 10 or s.eg < 2:
        return "INCONCLUSIVE"
    if s.gain < F(1, 200) or min(s.loss[:2] + s.loss[3:]) <= s.loss[2]:
        return "FAIL"
    secondary = [*omissions, resolved, late, retag]
    if any(a and a.gain <= 0 for a in secondary):
        return "FAIL"
    if not all(secondary) or late.ug < 2:
        return "INCONCLUSIVE"
    return "CANDIDATE"


EARLY = ("106a", "114b", "119a", "061b", "078a", "085a", "090a")
LATE = ("091b", "097a", "100b", "115b", "133b", "134a")


def inputs(folder):
    lines = Path(__file__).with_name("inputs.tsv").read_text().splitlines()
    paths = []
    for key, line in zip(("dialogues.csv", "retag.csv"), lines, strict=True):
        digest, name, _ = line.split("\t")
        path = Path(folder) / key
        if key != name or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"bad input: {key}")
        paths.append(path)
    return paths


def load(path):
    recs = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            rec = r["REC"]
            if rec[2:6] in EARLY + LATE:
                ticks = (round(Decimal(r[k]) * S) for k in ("TsTo", "ICI1", "ICI2"))
                recs[rec].append(Mark(i, int(r["Whale"]), *ticks))
    return {k: sorted(v, key=lambda m: (m.t, m.i)) for k, v in sorted(recs.items())}


def subsets(cases):
    groups = sorted({c.group for c in cases})
    yield "all", cases
    yield "early", [c for c in cases if c.group in EARLY]
    yield "late", [c for c in cases if c.group not in EARLY]
    yield "resolved", [c for c in cases if c.result not in UNRESOLVED]
    yield "ABA", [c for c in cases if c.q.aba]
    yield "olderC", [c for c in cases if c.q.a.t - c.q.c.t >= 2 * S]
    yield "spaced", [c for c in cases if c.spaced]
    for g in groups:
        yield g, [c for c in cases if c.group == g]
    for g in groups:
        yield "omit-" + g, [c for c in cases if c.group != g]


def report(name, recs):
    print(name, "tag total opening busy tie no_B short reference issued")
    audit = defaultdict(Counter)
    cases = []
    for rec, seq in recs.items():
        for rows in split(seq):
            selected, rej = segment(rec, rows)
            assert len(rows) == len(selected) + sum(rej.values())
            cases.extend(selected)
            cnt = audit[rec[2:6]]
            cnt.update(rej)
            cnt.update(total=len(rows), issued=len(selected))
    for tag, cnt in sorted(audit.items()):
        print(
            tag,
            *(
                cnt[k]
                for k in (
                    "total",
                    "opening",
                    "busy",
                    "tie",
                    "no_B",
                    "short",
                    "reference",
                    "issued",
                )
            ),
        )
    print("group vote n end tie soon A B C other | after-C A B C other tie end")
    for group in ["all", *sorted({c.group for c in cases})]:
        for v in (1, 0, -1):
            s = [c for c in cases if (group == "all" or c.group == group) and c.v == v]
            x, y = Counter(c.result for c in s), Counter(c.follow for c in s)
            print(
                group,
                f"{v:+d}",
                len(s),
                *(x[k] for k in (*UNRESOLVED, "A", "B", "C", "other")),
                "|",
                *(y[k] for k in ("A", "B", "C", "other", "tie", "end")),
            )
    print(
        "panel n g u ug C Cg movable activity history change reverse static past tempo swap rotate | gain low high best"
    )
    for key, sel in subsets(cases):
        a = summary(sel)
        if not a:
            print(key, "empty")
            continue
        print(
            key,
            a.n,
            a.g,
            a.u,
            a.ug,
            a.e,
            a.eg,
            a.movable,
            *(f"{float(x):.7f}" for x in a.loss),
            "|",
            *(f"{float(x):+.7f}" for x in (a.gain, *a.bounds, a.best)),
        )
    print(
        "ABA-C-A",
        sum(c.q.aba and c.follow == "A" for c in cases),
        "/",
        sum(c.q.aba for c in cases),
    )
    for v in (1, -1):
        miss = [c for c in cases if c.v == v and (c.result == "C") != (v == 1)]
        if miss:
            ex = min(miss, key=lambda c: c.q.a.i)
            print(
                "miss",
                v,
                len(miss),
                "first",
                ex.rec,
                "P B C A next",
                ex.q.p.i,
                ex.q.b.i,
                ex.q.c.i,
                ex.q.a.i,
                ex.target,
                ex.result,
            )
        else:
            print("miss", v, 0)
    return cases


def main(folder):
    src, alt = inputs(folder)
    base = report("S01", load(src))
    other = report("S19A", load(alt))
    scores = {k: summary(s) for k, s in subsets(base)}
    omitted = [v for k, v in scores.items() if k.startswith("omit-")]
    print(
        "primary",
        verdict(
            scores["all"], omitted, scores["resolved"], scores["late"], summary(other)
        ),
    )


if __name__ == "__main__":
    main(sys.argv[1])
