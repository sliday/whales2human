"""Predict a fourth marked click from an earlier voice's local gap order."""

import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "end-lock"))
import rounds as r

K = 25
SCREENS = ("all", "space", "clean", "age")
PANELS = {"S01": 3083, "S19A": 3051, "May": 311, "May-alt": 228}


@dataclass(frozen=True)
class Cue:
    rec: str
    first: int
    row: int
    roles: tuple
    end: int
    lag: int
    age: int
    k: int
    x: int
    y: int
    u: int
    v: int
    close: bool

    @property
    def s(self):
        return int(self.v > self.u) - int(self.v < self.u)

    @property
    def group(self):
        return {"134a": "133b", "085a": "078a"}.get(self.rec[2:6], self.rec[2:6])

    @property
    def key(self):
        return self.rec, self.row

    @property
    def block(self):
        return self.rec, self.roles, self.k


def issue(a, b, ties):
    if a.start in ties or b.start in ties:
        return "tie"
    if a.role == b.role:
        return "role"
    lag = b.start - a.start
    if not 20000 <= lag <= 500000:
        return "lag"
    bt = b.t[:3]
    if not r.good(bt):
        return "B"
    end = bt[2]
    at = tuple(t for t in a.t if t <= end)
    if not r.good(at):
        return "A"
    age = end - at[-1]
    if not 20000 <= age <= 300000:
        return "age"
    x, y = (v - u for u, v in pairwise(bt))
    u, v = (j - i for i, j in pairwise(at[-3:]))
    close = any(abs(i - j) <= 2000 for i in at for j in bt) or all(
        abs((j - i) - (l - k)) <= 2000
        for (i, j), (k, l) in zip(pairwise(at), pairwise(bt))
    )
    return Cue(
        b.rec, a.row, b.row, (a.role, b.role), end, lag, age, len(at), x, y, u, v, close
    )


def build(marks):
    by = defaultdict(list)
    reject = Counter()
    hits = []
    for a in marks:
        by[a.rec].append(a)
    for rec in sorted(by):
        w = sorted(by[rec], key=lambda a: (a.start, a.row))
        ties = {k for k, c in Counter(a.start for a in w).items() if c > 1}
        for a, b in pairwise(w):
            t = issue(a, b, ties)
            if isinstance(t, str):
                reject[t] += 1
            else:
                hits.append(t)
    assert sum(reject.values()) + len(hits) == len(marks) - len(by)
    return hits, reject


def outcome(b):
    if len(b.t) < 4:
        return "missing"
    y = b.t[3] - b.t[2]
    return y if 20000 <= y <= 600000 else "invalid"


def screen(hits, mode):
    if mode == "all":
        return hits
    if mode == "clean":
        return [t for t in hits if not t.close]
    if mode == "age":
        return [t for t in hits if t.age >= 100000]
    if mode != "space":
        raise ValueError(mode)
    kept = []
    last = {}
    for t in sorted(hits, key=lambda t: (t.rec, t.end, t.row)):
        if t.rec not in last or t.end - last[t.rec] >= 1000000:
            last[t.rec] = t.end
            kept.append(t)
    return kept


def distance(a, b, full):
    d = 4 * (abs(a.x - b.x) + abs(a.y - b.y))
    if not full:
        return d
    return (
        d
        + 2 * (abs(min(a.u, a.v) - min(b.u, b.v)) + abs(max(a.u, a.v) - max(b.u, b.v)))
        + abs(a.lag - b.lag)
        + abs(a.age - b.age)
        + 200000 * abs(a.k - b.k)
    )


@dataclass(frozen=True)
class Fit:
    own: int
    base: int
    mean: F
    scale: F

    def guess(self, s, reverse=False):
        shift = self.scale * (s - self.mean)
        return max(20000, min(600000, self.base + (-shift if reverse else shift)))


def fit(t, train):
    if len(train) < K:
        return None

    def nearest(full):
        return sorted(train, key=lambda z: (distance(t, z[0], full), z[0].key))[:K]

    own = nearest(False)
    full = nearest(True)
    return Fit(
        median(y for _, y in own),
        median(y for _, y in full),
        F(sum(q.s for q, _ in full), K),
        min(10000, F(abs(t.u - t.v), 8)),
    )


@dataclass(frozen=True)
class Result:
    t: Cue
    p: Fit
    truth: int
    move: bool
    loss: tuple

    @property
    def gain(self):
        return self.loss[1] - self.loss[2]


def avg(x):
    v = list(x)
    return F(sum(v), len(v))


def errors(rows):
    donors = defaultdict(list)
    out = []
    for t, p, y in rows:
        if t.s:
            donors[t.block].append(t.s)
    for t, p, y in rows:
        signs = donors[t.block] if t.s else [0]
        pred = (p.own, p.base, p.guess(t.s), t.y, p.guess(t.s, True), p.guess(-t.s))
        loss = tuple(abs(y - g) for g in pred) + (
            avg(abs(y - p.guess(s)) for s in signs),
        )
        out.append(Result(t, p, y, len(set(signs)) > 1, loss))
    return out


def losses(rows, grouped=True):
    by = defaultdict(list)
    for v in rows:
        by[v.t.group if grouped else "pool"].append(v.loss)
    per = [tuple(map(avg, zip(*g))) for g in by.values()]
    return tuple(map(avg, zip(*per)))


def saving(rows):
    a = losses(rows)
    return a[1] - a[2]


def groups(rows):
    return sorted({v.t.group for v in rows})


def omit(rows):
    for g in groups(rows):
        yield g, [v for v in rows if v.t.group != g]


def verdict(res):
    main = res["S01"]
    w = main["all"]
    if (
        len(w) < 40
        or len(groups(w)) < 4
        or min(sum(v.t.s == s for v in w) for s in [-1, 1]) < 10
    ):
        return "INCONCLUSIVE support"
    a = losses(w)
    if a[1] - a[2] < 1000 or any(a[2] >= a[i] for i in [0, 3, 4, 5, 6]):
        return "FAIL primary"
    if any(saving(o) <= 0 for g, o in omit(w)) or any(
        v and saving(v) <= 0 for v in [main["space"], main["clean"]]
    ):
        return "FAIL sensitivity"
    if not main["space"] or not main["clean"] or sum(v.move for v in w) < 10:
        return "INCONCLUSIVE controls"
    for name in ["S19A", "May"]:
        z = res[name]["all"]
        if len(z) < 10 or len(groups(z)) < 2:
            return "INCONCLUSIVE transfer"
        if saving(z) <= 0:
            return "FAIL transfer"
    return "EXPLORATORY candidate"


def ms(*a):
    return " ".join(f"{float(v / 1000):.6f}" for v in a)


def line(s, rows, grouped=True):
    if not rows:
        print(s, "0")
        return
    a = losses(rows, grouped)
    win = sum(v.gain > 0 for v in rows)
    lost = sum(v.gain < 0 for v in rows)
    print(
        s,
        len(rows),
        len(groups(rows)),
        win,
        lost,
        len(rows) - win - lost,
        sum(v.move for v in rows),
        ms(*a, a[1] - a[2]),
    )


def report(w):
    print(
        "n groups wins losses ties movable | ms: own shared update persist reverse swap rotate saving"
    )
    line("equal", w)
    line("pool", w, False)
    for g, z in omit(w):
        line(g, [v for v in w if v.t.group == g])
        line("-" + g, z)
    if w:
        shift = avg(
            avg(abs(v.p.guess(v.t.s) - v.p.base) for v in w if v.t.group == g)
            for g in groups(w)
        )
        print("perfect-update ceiling", ms(shift))
        m = min(w, key=lambda v: (v.gain, v.t.key))
        print(
            "least gain REC A B sign; shared update actual gain",
            m.t.rec,
            m.t.first,
            m.t.row,
            m.t.s,
            ms(m.p.base, m.p.guess(m.t.s), m.truth, m.gain),
        )


def tables(panels, verbose=False):
    assert {n: len(w) for n, w in panels.items()} == PANELS
    histories = {}
    look = {}
    for name, marks in panels.items():
        hits, d = build(marks)
        histories[name] = hits
        look[name] = {(m.rec, m.row): m for m in marks}
        assert len(look[name]) == len(marks)
        if verbose:
            print(
                name,
                "marks excerpts candidates rejected issued",
                len(marks),
                len({m.rec for m in marks}),
                sum(d.values()) + len(hits),
                sorted(d.items()),
                len(hits),
            )
    early = [t for t in histories["S01"] if t.rec[2:6] in r.EARLY]
    train = [(t, y) for t in early if isinstance(y := outcome(look["S01"][t.key]), int)]
    if verbose:
        print(
            "training issued scored groups",
            len(early),
            len(train),
            sorted(Counter(t.group for t, y in train).items()),
        )
    if len(train) < K:
        raise ValueError("No forecasts: insufficient training")
    res = {}
    for name, hits in histories.items():
        test = [t for t in hits if t.rec[2:6] not in r.EARLY]
        fitted = {t.key: fit(t, train) for t in test}
        assert len(fitted) == len(test)
        res[name] = {}
        for mode in SCREENS:
            selected = screen(test, mode)
            rows = []
            cnt = Counter()
            for t in selected:
                y = outcome(look[name][t.key])
                ok = isinstance(y, int)
                cnt[t.s, "scored" if ok else y] += 1
                if ok:
                    rows.append((t, fitted[t.key], y))
            assert sum(cnt.values()) == len(selected)
            z = errors(rows)
            res[name][mode] = z
            if verbose:
                print(
                    name,
                    mode,
                    "issued dropped kept; scored/missing/invalid by -,0,+",
                    len(test),
                    len(test) - len(selected),
                    len(selected),
                    [
                        "/".join(
                            str(cnt[s, k]) for k in ["scored", "missing", "invalid"]
                        )
                        for s in (-1, 0, 1)
                    ],
                )
                report(z)
    return res


if __name__ == "__main__":
    print(verdict(tables(r.load(sys.argv[1])[0], True)))
