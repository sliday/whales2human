"""Two renewal clocks observed at an interruption. Times in integer microseconds."""

import csv
import hashlib
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import pairwise
from math import log
from pathlib import Path
from statistics import mean, median

import xlrd

FIT = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a"]
MAIN = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a"]
H = 600000


def us(x):
    return round(Decimal(str(x)) * 1000000)


@dataclass(frozen=True)
class Call:
    rec: str
    i: int
    role: int
    ts: tuple

    @property
    def first(self):
        return self.ts[0]


def gaps(ts):
    return tuple(b - a for a, b in pairwise(ts))


def panels(root):
    files = []
    for line in Path(__file__).with_name("inputs.tsv").read_text().splitlines():
        digest, name, _ = line.split("\t")
        path = Path(root) / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        files.append(path)
    store = {key: defaultdict(list) for key in ("fit", "main", "retag", "may")}
    for path in files:
        if path.suffix == ".xls":
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            for i in range(1, sheet.nrows):
                row = sheet.row_values(i)
                ts = tuple(sorted(us(x) for x in row[4:] if x != ""))
                if len(ts) != row[0] or row[1] not in (0, 1):
                    raise ValueError(path.name)
                store["may"][path.stem].append(Call(path.stem, i + 1, int(row[1]), ts))
            continue
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for i, v in enumerate(csv.DictReader(stream), 2):
                rec = v["REC"]
                tag = rec[:6]
                if tag in MAIN:
                    key = "main" if path.name == "dialogues.csv" else "retag"
                elif tag in FIT and path.name == "dialogues.csv":
                    key = "fit"
                else:
                    continue
                ts = [us(v["TsTo"])]
                for k in range(1, int(v["nClicks"])):
                    d = us(v.get(f"ICI{k}") or "0")
                    if d <= 0:
                        break
                    ts.append(ts[-1] + d)
                store[key][rec].append(Call(rec, i, int(v["Whale"]), tuple(ts)))
    return {
        key: [sorted(v, key=lambda c: (c.first, c.i)) for _, v in sorted(panel.items())]
        for key, panel in store.items()
    }


def grouped(rec):
    return "133+134" if rec[2:5] in ("133", "134") else rec[2:5]


def starts(rec):
    counts = Counter(c.first for c in rec)
    for i, (a, b) in enumerate(pairwise(rec)):
        if (
            a.role != b.role
            and counts[a.first] == counts[b.first] == 1
            and 20000 < b.first - a.first <= 1500000
        ):
            yield a, b, rec[:i], rec[i + 2].first if i + 2 < len(rec) else None


def copy(a, b):
    return len(a.ts) == len(b.ts) and all(
        abs(x - y) < 2000 for x, y in zip(gaps(a.ts), gaps(b.ts))
    )


def shadow(rec, inner):
    bins = [0] * 5
    for a, b, _, _ in starts(rec):
        if copy(a, b):
            continue
        s = slice(1, -1) if inner else slice(None)
        for t in a.ts[s]:
            for u in b.ts[s]:
                ix = abs(t - u) // 2000
                if ix < 5:
                    bins[ix] += 1
    return tuple(bins)


@dataclass(frozen=True)
class Cue:
    t: int
    ap: tuple
    bp: tuple
    ea: int
    eb: int
    actual: int


def valid(g):
    return all(20000 <= v <= H for v in g)


def trigger(a, b, k, prior, nxt):
    # 'starts' supplies the pair. No full duration or evidence of future continuation required.
    u = b.ts[k - 1]
    i = bisect_right(a.ts, u)
    if not (2 <= k <= 10 and 2 <= i <= 10) or i == len(a.ts) or a.ts[i - 1] >= u:
        return None
    t = a.ts[i]
    if t - u > 400000 or (nxt is not None and nxt <= t) or bisect_right(b.ts, t) != k:
        return None
    if set(a.ts[: i + 1]).intersection(b.ts[:k]):
        return None
    start = max(a.first, b.first)
    if any(start <= v <= t for c in prior if c.role in (a.role, b.role) for v in c.ts):
        return None
    ap, bp = gaps(a.ts[:i]), gaps(b.ts[:k])
    actual = t - a.ts[i - 1]
    if not valid((*ap, *bp, actual)):
        return None
    return Cue(t, ap, bp, u - a.ts[i - 1], t - u, actual)


def logs(g):
    return tuple(log(x / 1e6) for x in g)


def library(calls):
    lib = defaultdict(list)
    for c in calls:
        g = gaps(c.ts)
        for n in range(1, min(10, len(g))):
            if valid(g[:n]) and g[n] > 0:
                lib[n].append((logs(g[:n]), c.i, g[n]))
    return lib


def forecast(lib, prefix, age):
    p = logs(prefix)
    neighbors = sorted(
        (sum((x - y) ** 2 for x, y in zip(p, v)), i, y0)
        for v, i, y0 in lib[len(p)]
        if age < y0 <= age + H
    )
    return median([y for _, _, y in neighbors[:21]]) if neighbors else None


def clip(x, age):
    return max(age, min(age + H, x))


def shape(b, e, d):
    move = max(-5000, min(5000, d))
    return clip(b + move, e), clip(b - move, e)


@dataclass(frozen=True)
class Point:
    rec: str
    ai: int
    bi: int
    ar: int
    br: int
    k: int
    t: int
    age: int
    base: float
    future: int
    move: float
    previous: int
    naive: float
    alike: bool

    def errors(self):
        pred = (
            self.base,
            *shape(self.base, self.age, self.move),
            clip(self.previous, self.age),
            clip(self.naive, self.age),
        )
        return tuple(abs(self.future - x) / 1000 for x in pred)

    def delta(self):
        v = self.errors()
        return v[0] - v[1]


def evaluate(a, b, k, prior, nxt, lib):
    cue = trigger(a, b, k, prior, nxt)
    if cue is None:
        return "excluded", None
    base = forecast(lib, cue.bp, cue.eb)
    expected = forecast(lib, cue.ap, cue.ea)
    naive = forecast(lib, cue.bp, 0)
    if base is None or expected is None or naive is None:
        return "unsupported", None
    move = max(-5000, min(5000, (cue.actual - expected) / 4))
    # Only the scoring and the retrospective screen may inspect later clicks.
    if k >= len(b.ts) or b.ts[k] - cue.t > H:
        return "unscored", None
    return "scored", Point(
        a.rec,
        a.i,
        b.i,
        a.role,
        b.role,
        k,
        cue.t,
        cue.eb,
        base,
        b.ts[k] - b.ts[k - 1],
        move,
        cue.bp[-1],
        naive,
        copy(a, b),
    )


def partition(items, key):
    out = defaultdict(list)
    for p in items:
        out[key(p)].append(p)
    return out


def chunks(items):
    return partition(items, lambda p: grouped(p.rec))


def movable(items):
    for group in partition(items, lambda p: (p.rec, p.ar, p.br, p.k)).values():
        if len(group) > 1:
            yield sorted(group, key=lambda p: (p.t, p.ai, p.bi))


def rotate(items):
    return [
        replace(p, move=g[i - 1].move) for g in movable(items) for i, p in enumerate(g)
    ]


def scores(items):
    if not items:
        return (float("nan"),) * 5
    rows = [
        tuple(map(mean, zip(*(p.errors() for p in g)))) for g in chunks(items).values()
    ]
    return tuple(map(mean, zip(*rows)))


def gain(items):
    v = scores(items)
    return v[0] - v[1]


def report(name, ps):
    w = sum(p.delta() > 0 for p in ps)
    l = sum(p.delta() < 0 for p in ps)
    n = len({(p.rec, min(p.ai, p.bi), max(p.ai, p.bi)) for p in ps})
    print(
        name,
        len(ps),
        n,
        len({(p.rec, p.bi) for p in ps}),
        len({p.rec for p in ps}),
        w,
        l,
        len(ps) - w - l,
        " ".join(f"{x:.5f}" for x in scores(ps)),
        f"gain {gain(ps):.5f}",
    )


def analyze(recs, lib):
    ps = []
    flow = defaultdict(Counter)
    for rec in recs:
        counts = flow[grouped(rec[0].rec)]
        counts["rows"] += len(rec)
        counts["adjacent"] += len(rec) - 1
        for left, right, prior, nxt in starts(rec):
            counts["starts"] += 1
            for a, b in ((left, right), (right, left)):
                for k in range(2, min(10, len(b.ts)) + 1):
                    status, p = evaluate(a, b, k, prior, nxt, lib)
                    counts[status] += 1
                    if p:
                        ps.append(p)
    return ps, flow


def display(ps, flow):
    print("block rows adjacent starts excluded unsupported unscored scored")
    for name, c in sorted(flow.items()):
        print(
            name,
            *(
                c[x]
                for x in [
                    "rows",
                    "adjacent",
                    "starts",
                    "excluded",
                    "unsupported",
                    "unscored",
                    "scored",
                ]
            ),
        )
    print(
        "block scored pairs B_calls RECs W L T | MAE_ms base follow reverse persist age0 | base-follow"
    )
    groups = chunks(ps)
    for name, x in sorted(groups.items()):
        report(name, x)
    report("total", ps)
    for date, g in sorted(partition(ps, lambda p: p.rec[2:5]).items()):
        if date in ("133", "134"):
            report("date" + date, g)
    for name in sorted(groups):
        report("omit" + name, [p for p in ps if grouped(p.rec) != name])
    report("no-copy", [p for p in ps if not p.alike])
    report("wait>20", [p for p in ps if p.future - p.age > 20000])
    report("movable", [p for g in movable(ps) for p in g])
    report("rotated", rotate(ps))
    if ps:
        for fn in (min, max):
            p = fn(ps, key=Point.delta)
            print(
                "extreme REC Arow Brow k issue_us age_us baseline_us move_us outcome_us gain_ms",
                p.rec,
                p.ai,
                p.bi,
                p.k,
                p.t,
                p.age,
                p.base,
                p.move,
                p.future,
                round(p.delta(), 6),
            )


def census(recs):
    for inner in (False, True):
        print("interior" if inner else "all", "| counts per 2ms from zero; flank mean")
        h = partition(recs, lambda r: grouped(r[0].rec))
        for name, g in [*sorted(h.items()), ("total", recs)]:
            hist = list(map(sum, zip(*(shadow(r, inner) for r in g))))
            print(name, *hist, mean(hist[1:]))


def main(root):
    store = panels(root)
    lib = library(c for rec in store["fit"] for c in rec)
    print("fit by prefix gaps", sorted((k, len(v)) for k, v in lib.items()))
    for name, recs in store.items():
        print("\n", name, "excerpts rows", len(recs), sum(map(len, recs)))
        if name != "fit":
            display(*analyze(recs, lib))
        census(recs)


if __name__ == "__main__":
    main(sys.argv[1])
