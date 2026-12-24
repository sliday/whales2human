"""Does prior use by one role of the other's opening predict their next type meeting?"""

import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import accumulate, combinations
from math import log, log1p
from pathlib import Path

import numpy as np
from scipy.special import expit

S = 10**6
TRAIN = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a"]
TEST = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]


@dataclass(frozen=True)
class Call:
    rec: str
    i: int
    t: int
    r: int
    g: tuple

    @property
    def id(self):
        return self.rec, self.i

    @property
    def span(self):
        return sum(self.g[:2])

    def good(self, limit):
        return (
            len(self.g) >= 2
            and all(20000 <= g <= 600000 for g in self.g[:2])
            and self.t + self.span <= limit
        )


@dataclass(frozen=True)
class Cue:
    rec: str
    ids: tuple
    roles: tuple
    z: int
    bits: tuple
    older: bool
    history: tuple
    h: tuple
    ctx: tuple

    @property
    def day(self):
        return self.rec[:6]

    @property
    def group(self):
        return "sw133+134" if self.day in ("sw133b", "sw134a") else self.day

    @property
    def x(self):
        return any(self.bits)

    @property
    def key(self):
        return (self.rec, *self.ids)

    @property
    def block(self):
        return self.rec, self.roles


def near(a, b):
    return all(
        10 * max(i, j) <= 11 * min(i, j) for i, j in zip(a.g[:2], b.g[:2], strict=True)
    )


def issue(s, k):
    a, b = s[k : k + 2]
    z = b.t + 1200000
    if not 20000 < b.t - a.t <= 5 * S or a.r == b.r:
        return None
    if (
        not a.good(z)
        or not b.good(z)
        or 10 * max(a.span, b.span) < 11 * min(a.span, b.span)
    ):
        return None
    freq = Counter(u.t for u in s if u.t <= z)
    if freq[a.t] + freq[b.t] != 2 or any(
        u.t <= z and u.r in (a.r, b.r) for u in s[k + 2 :]
    ):
        return None
    fast, slow = sorted([a, b], key=lambda u: u.span)
    h = [
        log((b.t - a.t) / S),
        log1p(sum(a.t - 10 * S <= v.t < a.t for v in s[:k])),
        int(fast == a),
    ]
    bits = []
    histories = []
    old = False
    for u, v in ((fast, slow), (slow, fast)):
        past = []
        for w in reversed(s[:k]):
            if w.r != u.r:
                continue
            t = w.t
            for gap in w.g:
                if gap <= 0 or t + gap > z:
                    break
                t += gap
                if t >= u.t:
                    return None
            past.append(w if freq[w.t] == 1 and w.good(u.t - 1) else None)
        histories.append(tuple(p.i if p else None for p in past))
        recent = [p for p in past[:3] if p]
        bits.append(any(near(p, v) for p in recent))
        old = old or any(p and near(p, v) for p in past[3:6])
        age = min(15, (u.t - recent[0].t) / S) if recent else 15
        h.extend(
            (
                len(recent),
                sum(near(p, u) for p in recent) / max(1, len(recent)),
                log(age),
            )
        )
    f, g = fast.g[0] / fast.span, slow.g[0] / slow.span
    ctx = h + [
        log(fast.span / S),
        log(slow.span / S),
        f,
        g,
        abs(f - g),
        log(slow.span / fast.span),
    ]
    return Cue(
        a.rec,
        (fast.i, slow.i),
        (fast.r, slow.r),
        z,
        tuple(bits),
        old,
        tuple(histories),
        tuple(h),
        tuple(ctx),
    )


def inputs(root):
    for line in Path(__file__).with_name("inputs.tsv").read_text().splitlines():
        digest, name, _ = line.split("\t")
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)


def readmarks(root, name):
    def us(x):
        return round(Decimal(x or "0") * S)

    with (root / name).open(encoding="utf-8-sig", newline="") as file:
        for i, v in enumerate(csv.DictReader(file), 2):
            gaps = tuple(us(v.get(f"ICI{j}")) for j in range(1, int(v["nClicks"])))
            yield (
                Call(v["REC"], i, us(v["TsTo"]), int(v["Whale"]), gaps),
                v.get("guy_coda_type", "").strip(),
            )


def link(clips, anns):
    marks = [u for s in clips for u in s]
    labels = {}
    for relaxed in (False, True):

        def key(u, relaxed=relaxed):
            return (u.rec[:6] if relaxed else u.rec, u.r, u.t)

        db = defaultdict(list)
        for u, label in anns:
            db[key(u)].append((u, label))
        count = Counter(map(key, marks))
        for u in marks:
            k = key(u)
            if u.id in labels or count[k] != 1 or len(db[k]) != 1:
                continue
            v, label = db[k][0]
            if relaxed and (len(u.g) < 2 or u.g[:2] != v.g[:2] or len(u.g) != len(v.g)):
                continue
            if label.lower() not in {"", "unknown", "nan", "na", "?"}:
                labels[u.id] = label
        if not relaxed:
            strict = labels.copy()
    return strict, labels


def panels(root):
    inputs(root)
    ann = list(readmarks(root, "retag.csv"))
    main = list(readmarks(root, "dialogues.csv"))
    for name, src, days in [
        ("train", main, TRAIN),
        ("boundary", main, ["sw090a"]),
        ("later", main, TEST),
        ("retag", ann, TEST),
        ("extra", ann, ["sw103a"]),
    ]:
        by = defaultdict(list)
        for u, _ in src:
            if u.rec[:6] in days:
                by[u.rec].append(u)
        clips = [by[k] for k in sorted(by)]
        strict, labels = link(clips, ann)
        yield name, (clips, labels, strict)


def memory(history, labels, target):
    def status(ids):
        if not ids:
            return "empty"
        vals = [labels.get(i) for i in ids]
        return "yes" if target in vals else "unknown" if None in vals else "no"

    return status(history[:3]), status(history)


def distinct(marks):
    if any(any(x <= 0 for x in u.g) for u in marks):
        return False
    for u, v in combinations(marks, 2):
        if len(u.g) == len(v.g) and all(
            abs(x - y) < 2000 for x, y in zip(u.g, v.g, strict=True)
        ):
            return False
        if any(
            abs(x - y) <= 2000
            for x in accumulate(u.g, initial=u.t)
            for y in accumulate(v.g, initial=v.t)
        ):
            return False
    return True


@dataclass(frozen=True)
class Row:
    cue: Cue
    reason: str
    ids: tuple = ()
    y: int | None = None
    dest: str = "NA"
    prior: tuple = ()
    clean: bool = False
    strict: bool = False
    margins: tuple = ()


def attach(s, d, labels, strict):
    freq = Counter(u.t for u in s)
    ix = {u.i: u for u in s}
    q = [ix[i] for i in d.ids]
    for r in d.roles:
        u = next((u for u in s if d.z < u.t <= d.z + 8 * S and u.r == r), None)
        if not u:
            return Row(d, "missing")
        if freq[u.t] != 1:
            return Row(d, "tie")
        if not u.good(float("inf")):
            return Row(d, "invalid")
        q.append(u)
    ids = tuple(u.i for u in q)
    if any(u.id not in labels for u in q):
        return Row(d, "unlabelled", ids)
    a, b, f, g = [labels[u.id] for u in q]
    y = int(a != b and f == g)
    dest = (
        "same-start"
        if a == b
        else "swap"
        if (f, g) == (b, a)
        else "kept"
        if (f, g) == (a, b)
        else "other"
    )
    margins = ()
    if y:
        dest = "fast" if a == f else "slow" if b == f else "third"
        if dest != "third":
            j, k = (q[2], q[3]) if dest == "slow" else (q[3], q[2])
            margins = (j.t - k.t, j.t - k.t - k.g[0], j.t - k.t - k.span)
    local = {u.i: labels.get(u.id) for u in s}
    memorypair = (memory(d.history[0], local, b), memory(d.history[1], local, a))
    return Row(
        d,
        "ok",
        ids,
        y,
        dest,
        memorypair,
        distinct(q),
        all(u.id in strict for u in q),
        margins,
    )


def build(clips, labels, strict, delta=0, space=False):
    rows = []
    for clip in clips:
        seq = sorted(
            (replace(v, t=v.t + delta * (v.r == 1)) for v in clip),
            key=lambda u: (u.t, u.i),
        )
        reserved = -float("inf")
        for k in range(len(seq) - 1):
            if space and seq[k].t <= reserved:
                continue
            d = issue(seq, k)
            if d is None:
                continue
            reserved = d.z + 8 * S
            rows.append(attach(seq, d, labels, strict))
    return rows


def weights(rows):
    count = Counter(a.cue.group for a in rows)
    return np.array([1 / (len(count) * count[a.cue.group]) for a in rows])


def yval(rows):
    return np.array([a.y for a in rows], float)


def matrix(rows, field):
    return np.array([getattr(r.cue, field) for r in rows], float)


def fit(rows, field):
    w = weights(rows)
    X = matrix(rows, field)
    y = yval(rows)
    center = w @ X
    sd = np.sqrt(w @ ((X - center) ** 2))
    sd[np.ptp(X, axis=0) == 0] = 1
    X = np.column_stack([np.ones(len(rows)), (X - center) / sd])
    w = w * len(rows)
    penalty = 4 * np.eye(X.shape[1])
    penalty[0, 0] = 0
    beta = np.zeros(X.shape[1])
    beta[0] = log((w @ y) / (w @ (1 - y)))
    for _ in range(100):
        p = expit(X @ beta)
        grad = X.T @ (w * (p - y)) + penalty @ beta
        if max(abs(grad)) < 1e-10:
            return field, center, sd, beta
        step = np.linalg.solve(X.T @ ((w * p * (1 - p))[:, None] * X) + penalty, grad)
        beta -= step
    raise ArithmeticError("no convergence")


def prob(model, rows):
    field, center, sd, beta = model
    return expit(beta[0] + ((matrix(rows, field) - center) / sd) @ beta[1:])


def predict(models, rows):
    h, c = [prob(model, rows) for model in models]
    double = 2 * c / (1 + c)
    return np.column_stack(
        [
            h,
            c,
            np.where([a.cue.x for a in rows], double, c),
            double,
            np.where([a.cue.older for a in rows], double, c),
        ]
    )


def gain(c, p, rows):
    w = weights(rows)
    d = p - c
    a = 2 * w @ ((yval(rows) - c) * d)
    b = w @ (d * d)
    best = np.clip(a / (2 * b), 0, 1) if b > 0 else 0
    return a - b, a, b, best, best * (a - best * b)


def rotation(issued, rows, c):
    blocks = defaultdict(list)
    rng = random.Random(2305)
    for r in issued:
        blocks[r.cue.block].append(r.cue)
    y = yval(rows)
    effect = weights(rows) * ((y - c) ** 2 - (y - 2 * c / (1 + c)) ** 2)
    delta = {r.cue.key: g for r, g in zip(rows, effect, strict=True)}
    if len(delta) != len(rows):
        raise ValueError("duplicate key")
    draw = np.zeros(4999)
    movable = 0
    expected = observed = 0.0
    for key in sorted(blocks):
        group = sorted(blocks[key], key=lambda d: (d.z, d.ids))
        L = len(group)
        flags = np.array([d.x for d in group], float)
        g = np.array([delta.get(d.key, 0) for d in group])
        if 0 < flags.sum() < L:
            movable += sum(d.key in delta for d in group)
        values = [np.roll(flags, i) @ g for i in range(L)]
        expected += flags.mean() * g.sum()
        observed += values[0]
        draw += rng.choices(values, k=len(draw))
    return movable, expected, (1 + int(sum(draw >= observed - 1e-12))) / (len(draw) + 1)


def fmt(floats):
    return " ".join(f"{x:.7f}" for x in floats)


def score(tag, rows, models):
    if not rows:
        print(tag, "no scores")
        return
    pred = predict(models, rows)
    w = weights(rows)
    y = yval(rows)
    loss = w @ ((pred - y[:, None]) ** 2)
    print(
        tag,
        len(rows),
        int(y.sum()),
        "H C P always older gain",
        fmt([*loss, loss[1] - loss[2]]),
    )


def count(items):
    return dict(sorted(Counter(items).items()))


def describe(rows):
    diff = [r for r in rows if r.dest != "same-start"]
    print("outcomes", count(r.dest for r in rows))
    for b in [(0, 0), (1, 0), (0, 1), (1, 1)]:
        sub = [r for r in diff if r.cue.bits == b]
        print("bits", *b, len(sub), count(r.dest for r in sub))
    for j, direction in enumerate(["slow", "fast"]):
        for slot in [0, 1]:
            print(
                "switch-to",
                direction,
                "all" if slot else "3",
                "target and other opportunities",
                *[
                    count(
                        r.prior[j][slot]
                        for r in diff
                        if (r.dest == direction) == status
                    )
                    for status in (True, False)
                ],
            )
    for slot in [0, 1]:
        # Pooled directional opportunities, counting both possible destinations.
        print(
            "literal",
            ("last3", "all")[slot],
            *[
                count(
                    r.prior[j][slot]
                    for r in diff
                    for j, target in enumerate(["slow", "fast"])
                    if (r.dest == target) == status
                )
                for status in (True, False)
            ],
        )
    single = [r for r in diff if r.margins]
    print(
        "joiner starts >20ms before keeper clicks 1/2/3, total",
        *[sum(r.margins[j] < -20000 for r in single) for j in range(3)],
        len(single),
    )
    print(
        "directions predicted correctly/one-way flags",
        sum(
            r.dest == ("slow" if r.cue.bits[0] else "fast")
            for r in diff
            if sum(r.cue.bits) == 1
        ),
        sum(sum(r.cue.bits) == 1 for r in diff),
    )


def report(name, issued, models, detail=False):
    rows = [r for r in issued if r.y is not None]
    print(
        "\n#",
        name,
        f"{len(rows)}/{len(issued)}",
        "Y",
        sum(r.y for r in rows),
        "groups",
        len({r.cue.group for r in rows}),
    )
    for flag in (0, 1):
        sub = [r for r in rows if r.cue.x == flag]
        print(
            "X",
            flag,
            "attrition",
            count(r.reason for r in issued if r.cue.x == flag),
            "Y",
            sum(r.y for r in sub),
            "of",
            len(sub),
            "expected pooled C/P",
            fmt(predict(models, sub)[:, 1:3].sum(axis=0)) if sub else "NA",
        )
    if not rows:
        return
    score("all", rows, models)
    score("different", [r for r in rows if r.dest != "same-start"], models)
    pred = predict(models, rows)
    c, p = pred[:, 1:3].T
    print("gain a b hindsight-lambda max", fmt(gain(c, p, rows)))
    print("movable rot-mean rot-tail", fmt(rotation(issued, rows, c)))
    for day in sorted({r.cue.day for r in issued}):
        sub = [r for r in rows if r.cue.day == day]
        score(day, sub, models)
        print(
            " ",
            day,
            "Y/X flagged",
            sum(r.y * r.cue.x for r in sub),
            sum(r.cue.x for r in sub),
            "no usable history either side",
            sum(not (r.cue.h[3] or r.cue.h[6]) for r in sub),
            "dest",
            count(r.dest for r in sub),
        )
    for group in sorted({r.cue.group for r in rows}):
        score("omit " + group, [r for r in rows if r.cue.group != group], models)
    describe(rows)
    if detail:
        print(
            "events and flags, initial-fast initial-slow next-fast-role next-slow-role; gaps in us"
        )
        for i, r in enumerate(rows):
            if r.y or r.cue.x:
                j = {"fast": 1, "slow": 0}.get(r.dest)
                print(
                    "case",
                    r.cue.rec,
                    r.ids,
                    tuple(map(int, r.cue.bits)),
                    r.dest,
                    r.prior[j] if j is not None else "-",
                    r.margins,
                    fmt([c[i], p[i]]),
                    "guard",
                    int(r.clean),
                    int(r.strict),
                )


def main(root):
    sources = dict(panels(root))
    base = {n: build(*x) for n, x in sources.items()}
    train = [r for r in base["train"] if r.y is not None]
    models = [fit(train, f) for f in ("h", "ctx")]
    print("fixed rule; in-fit train, separated boundary, spent evaluation panels")
    for name in ["train", "boundary", "later", "retag", "extra"]:
        report(name, base[name], models, name == "later")
    for flag in ["strict", "clean"]:
        report(
            flag,
            [
                r
                if r.y is None or getattr(r, flag)
                else replace(r, y=None, reason="screened")
                for r in base["later"]
            ],
            models,
        )
    for name, dt, space in [
        ("spaced", 0, True),
        ("minus", -20000, False),
        ("plus", 20000, False),
    ]:
        report(name, build(*sources["later"], delta=dt, space=space), models)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
