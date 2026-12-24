"""Entry-clock: forecast at A's start. All times are integer microseconds."""

import sys
from collections import Counter
from dataclasses import dataclass
from math import fsum, log
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "end-lock"))
import rounds as r


@dataclass(frozen=True)
class X:
    rec: str
    row: int
    a: int
    b: int
    pa: int
    pb: int
    h: int
    age: int

    @property
    def d(self):
        return self.pa - self.pb

    @property
    def block(self):
        return self.rec, self.a, self.b, self.h > 0

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def group(self):
        return {"085a": "078a", "134a": "133b"}.get(self.tag, self.tag)


@dataclass(frozen=True)
class Case:
    x: X
    keep: bool
    y: int
    why: str


def decide(triple, ties):
    p, q, a = triple
    if any(m.start in ties for m in triple):
        return "tie"
    if p.role == q.role or a.role not in (p.role, q.role):
        return "roles"
    if not 20000 <= q.start - p.start <= 500000:
        return "lag"
    if not 1000000 <= a.start - q.start <= 8000000:
        return "between"
    u, v = (p, q) if p.role == a.role else (q, p)
    dur = []
    for m in (u, v):
        seen = [t for t in m.t if t <= a.start]
        if not r.good(seen) or a.start - seen[-1] < 600000:
            return "history"
        dur.append(seen[-1] - seen[0])
    return X(a.rec, a.row, a.role, v.role, *dur, v.start - u.start, a.start - v.start)


def label(now, b, nxt, ties):
    if nxt is None:
        return 0, "end"
    if nxt.start in ties:
        return 0, "tie"
    if nxt.role != b:
        return 0, "other"
    lag = nxt.start - now
    if lag < 20000:
        return 0, "early"
    if lag > 500000:
        return 0, "late"
    return 1 + sum(lag >= edge for edge in (140000, 260000, 380000)), "join"


def collect(rows):
    cases = []
    rejected = Counter()
    for _, seq in sorted(r.bins(rows, lambda m: m.rec).items()):
        seq.sort(key=lambda m: (m.start, m.row))
        ties = {t for t, n in Counter(m.start for m in seq).items() if n > 1}
        last = -4
        pending = []
        for i in range(2, len(seq)):
            x = decide(seq[i - 2 : i + 1], ties)
            if isinstance(x, str):
                rejected[x] += 1
                continue
            keep = i - last >= 4
            if keep:
                last = i
            pending.append((i, x, keep))
        for i, x, keep in pending:
            nxt = seq[i + 1] if i + 1 < len(seq) else None
            cases.append(Case(x, keep, *label(seq[i].start, x.b, nxt, ties)))
    return cases, rejected


CENTERS = (80000, 200000, 320000, 440000)
MODELS = ("target", "shared", "finish", "reverse", "lag", "rank", "rotate")


def distance(x, u, shared):
    # 3,000,000 times the distance in the plan, avoiding floating-point ties.
    base = 3 * abs(x.age - u.age) + 15 * abs(x.pb - u.pb)
    if not shared:
        return base
    return base + 20 * abs(x.h - u.h) + 6000000 * ((x.h > 0) != (u.h > 0))


def knn(x, train, shared):
    near = sorted(train, key=lambda v: (distance(x, v.x, shared), v.x.rec, v.x.row))[
        :36
    ]
    counts = Counter(v.y for v in near)
    return tuple((counts[j] + 1) / (len(near) + 5) for j in range(5))


def scale(p, factors):
    q = [v * f for v, f in zip(p, [1, *factors], strict=True)]
    total = fsum(q)
    return tuple(v / total for v in q)


def tilt(p, d):
    return scale(
        p, [2 ** (1.5 * max(0, 1 - abs(c - d) / 120000) - 0.5) for c in CENTERS]
    )


def predict(x, train):
    p = knn(x, train, True)
    return {
        "target": knn(x, train, False),
        "shared": p,
        "finish": tilt(p, x.d),
        "reverse": tilt(p, -x.d),
        "lag": tilt(p, abs(x.h)),
        "rank": scale(p, [2 if x.d > 0 else 2**-0.5] * 4),
    }


def loss(p, y):
    joint = -log(p[y])
    binary = -log(1 - p[0]) if y else joint
    return joint, binary, joint - binary


def mean(values):
    a = list(values)
    return fsum(a) / len(a)


@dataclass(frozen=True)
class Result:
    c: Case
    pred: dict
    losses: dict
    kl: float
    vary: bool
    move: bool

    def gain(self, index=0):
        return self.losses["shared"][index] - self.losses["finish"][index]


def score(cases, train):
    blocks = r.bins(cases, lambda c: c.x.block)
    values = []
    for c in cases:
        x = c.x
        pred = predict(x, train)
        ls = {k: loss(p, c.y) for k, p in pred.items()}
        base = pred["shared"]
        donors = [z.x.pa for z in blocks[x.block]]
        ps = [tilt(base, a - x.pb) for a in donors]
        ls["rotate"] = tuple(
            mean(z) for z in zip(*(loss(p, c.y) for p in ps), strict=True)
        )
        kl = fsum(u * log(u / v) for u, v in zip(pred["finish"], base, strict=True))
        values.append(Result(c, pred, ls, kl, len(set(donors)) > 1, len(set(ps)) > 1))
    return values


def by_group(rows):
    return r.bins(rows, lambda t: t.c.x.group)


def avg(rows, f):
    return mean(mean(f(t) for t in part) for part in by_group(rows).values())


def gate(n, joins, groups, gain, timing, checks, support, transfer):
    if n < 60 or joins < 25 or groups < 4:
        return "inconclusive"
    if gain < 0.005 or timing <= 0 or not checks:
        return "fail"
    if not support:
        return "secondary unsupported"
    return "candidate" if transfer else "failed transfer"


def screens(cases, train):
    return {
        "all": score(cases, train),
        "observed": score([v for v in cases if v.why not in ("end", "tie")], train),
        "spaced": score([v for v in cases if v.keep], train),
    }


def slices(rows):
    yield "all", rows
    groups = by_group(rows)
    yield from sorted(groups.items())
    if len(groups) > 1:
        for g in sorted(groups):
            yield "-" + g, [t for t in rows if t.c.x.group != g]


def joins(rows):
    return sum(t.c.y != 0 for t in rows)


def gain(rows, j=0):
    return avg(rows, lambda t: t.gain(j))


def rates(rows):
    if not rows:
        return "empty"
    w = sum(t.gain() > 0 for t in rows)
    l = sum(t.gain() < 0 for t in rows)
    nums = [avg(rows, lambda t, key=key: t.losses[key][0]) for key in MODELS]
    nums.extend(gain(rows, j) for j in range(3))
    nums.extend([avg(rows, lambda t: t.kl), avg(rows, lambda t: int(t.c.y > 0))])
    return (
        " ".join(
            map(
                str,
                [
                    len(rows),
                    joins(rows),
                    len(by_group(rows)),
                    w,
                    l,
                    sum(t.vary for t in rows),
                    sum(t.move for t in rows),
                ],
            )
        )
        + " "
        + " ".join(f"{z:.7f}" for z in nums)
    )


def counts(rows):
    nums = Counter(t.why if not t.y else str(t.y) for t in rows)
    vals = [
        nums[k] for k in ("end", "tie", "other", "early", "late", "1", "2", "3", "4")
    ]
    assert sum(vals) == len(rows)
    return "/".join(str(u) for u in (len(rows), *vals))


def report(views):
    print(
        "screen group n join groups win lose vary move",
        *MODELS,
        "gain binary timing KL groupJoin",
    )
    for name, rows in views.items():
        for g, part in slices(rows):
            print(name, g, rates(part))
    print("support group before dropped retained (n/end/tie/other/early/late/1/2/3/4)")
    for g, part in slices(views["all"]):
        if g.startswith("-"):
            continue
        for inside in (True, False):
            old = [t.c for t in part if (20000 <= t.c.x.d <= 500000) == inside]
            for name, rows in views.items():
                kept = {t.c for t in rows}
                print(
                    name,
                    g,
                    "in" if inside else "out",
                    counts(old),
                    counts([v for v in old if v not in kept]),
                    counts([v for v in old if v in kept]),
                )


def verdict(pool):
    main = pool["S01"]
    rows = main["all"]
    sec = [pool[s]["all"] for s in ("S19A", "May")]
    if not rows:
        return "inconclusive"
    checks = all(
        avg(rows, lambda t, key=key: t.losses[key][0] - t.losses["finish"][0]) > 0
        for key in MODELS
        if key != "finish"
    )
    checks &= all(gain(v) > 0 for g, v in slices(rows) if g.startswith("-"))
    checks &= all(bool(v) and gain(v) > 0 for v in main.values())
    support = all(len(v) >= 10 and joins(v) >= 5 and len(by_group(v)) >= 2 for v in sec)
    return gate(
        len(rows),
        joins(rows),
        len(by_group(rows)),
        gain(rows),
        gain(rows, 2),
        checks,
        support,
        support and all(gain(v) > 0 and gain(v, 2) > 0 for v in sec),
    )


def build(panels):
    tests = {}
    train = []
    for name, marks in panels.items():
        data, reject = collect(marks)
        print(
            name,
            "marks",
            len(marks),
            "candidates",
            len(data) + sum(reject.values()),
            "rejections",
            sorted(reject.items()),
            "issued",
            len(data),
        )
        if name == "S01":
            train = [c for c in data if c.x.tag in r.EARLY]
        tests[name] = [c for c in data if c.x.tag not in r.EARLY]
    assert train and not {c.x.group for c in train} & {
        c.x.group for part in tests.values() for c in part
    }
    print("train", counts(train), sorted(Counter(v.x.group for v in train).items()))
    return {name: screens(part, train) for name, part in tests.items()}


if __name__ == "__main__":
    pool = build(r.load(sys.argv[1])[0])
    for name, views in pool.items():
        print(name)
        report(views)
        test = views["all"]
        if test:
            print(
                "pooled gain",
                f"{mean(t.gain() for t in test):+.7f}",
                counts([t.c for t in test]),
            )
    for direction in (-1, 1):
        worst = sorted(pool["S01"]["all"], key=lambda t: direction * t.gain())[:3]
        for t in worst:
            print(
                "example",
                t.c.x.rec,
                t.c.x.row,
                t.c.why,
                t.c.y,
                f"{t.gain():+.7f}",
                "d_us",
                t.c.x.d,
                "realized probabilities",
                *(f"{t.pred[k][t.c.y]:.7f}" for k in ("shared", "finish")),
            )
    print("verdict", verdict(pool))
