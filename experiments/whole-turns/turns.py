"""Offline two-track pace-change audit. All times in microseconds."""

import csv
import itertools
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

S = 1_000_000


def sign(a, b):
    return int(10 * b >= 11 * a) - int(10 * a >= 11 * b)


@dataclass(frozen=True)
class Call:
    row: int
    t: int
    gaps: tuple

    @property
    def span(self):
        return (
            sum(self.gaps)
            if len(self.gaps) == 2 and all(20000 <= x <= 600000 for x in self.gaps)
            else 0
        )


def pools(track, plain=False):
    groups = defaultdict(list)
    entry = {}
    for i, (a, b) in enumerate(itertools.pairwise(track), 1):
        dt = b.t - a.t
        if dt <= 0:
            raise ValueError("same-track tie or reversed time")
        if not (a.span and b.span and a.span < dt <= 8 * S):
            continue
        k = () if plain else (a.span < 300000, dt <= 3 * S)
        s = sign(a.span, b.span)
        groups[k].append(s)
        entry[i] = (s, k)
    return {i: (s, tuple(groups[k])) for i, (s, k) in entry.items()}


def graph(a, b, veto=False):
    links = {}
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            dt = abs(y.t - x.t)
            if not 20000 < dt <= 1500000:
                continue
            if (
                veto
                and dt <= 100000
                and len(x.gaps) == len(y.gaps) == 2
                and all(abs(u - v) <= 1000 for u, v in zip(x.gaps, y.gaps))
            ):
                continue
            links[i, j] = dt
    return links


@dataclass(frozen=True)
class Step:
    obs: int
    ref: F
    move: bool

    @property
    def gain(self):
        return self.obs - self.ref


def pred(edge):
    return edge[0] - 1, edge[1] - 1


def steps(a, b, links, plain=False):
    x, y = pools(a, plain), pools(b, plain)
    data = {}
    for i, j in links:
        if i not in x or j not in y or (i - 1, j - 1) not in links:
            continue
        if max(a[i - 1].t + a[i - 1].span, b[j - 1].t + b[j - 1].span) >= min(
            a[i].t, b[j].t
        ):
            continue
        u, h = x[i]
        v, k = y[j]
        data[i, j] = Step(
            u * v,
            F(sum(h) * sum(k), len(h) * len(k)),
            len({l * m for l in set(h) for m in set(k)}) > 1,
        )
    return data


def greedy(links):
    chosen = []
    for i, j in sorted(links, key=lambda e: (e[0], links[e], e[1])):
        if not chosen or (chosen[-1][0] < i and chosen[-1][1] < j):
            chosen.append((i, j))
    return tuple(chosen)


@dataclass
class Answer:
    path: tuple
    count: int
    use: dict
    low: F
    high: F


def solve(links, data):
    # A chain has a unique last edge. Layers count lengths, not skip orders.
    layers = defaultdict(list)
    layers[0] = [(-1, -1)]
    prefix = {(-1, -1): (1, 0, (), F(), F())}
    parents = {}
    for e in sorted(links):
        for level in range(len(layers) - 1, -1, -1):
            choices = [p for p in layers[level] if p[0] < e[0] and p[1] < e[1]]
            if choices:
                break
        parents[e] = choices
        layers[level + 1].append(e)
        costs = []
        low = []
        high = []
        ways = 0
        for p in choices:
            count, cost, path, lo, hi = prefix[p]
            delta = data[e].gain if p == pred(e) and e in data else 0
            ways += count
            costs.append((cost + links[e], path + (e,)))
            low.append(lo + delta)
            high.append(hi + delta)
        prefix[e] = (ways, *min(costs), min(low), max(high))
    ends = layers[len(layers) - 1]
    best = min(prefix[e][1:3] for e in ends)[1]
    total = sum(prefix[e][0] for e in ends)
    suffix = Counter(ends)
    use = {e: 0 for e in data}
    for e in sorted(links, reverse=True):
        for p in parents[e]:
            suffix[p] += suffix[e]
            if p == pred(e) and e in data:
                use[e] = prefix[p][0] * suffix[e]
    assert suffix[-1, -1] == total
    return Answer(
        best,
        total,
        use,
        min(prefix[e][3] for e in ends),
        max(prefix[e][4] for e in ends),
    )


def retained(data, path):
    if path is None:
        return list(data)
    nodes = set(path)
    return [e for e in data if e in nodes and pred(e) in nodes]


def summary(data, path):
    seq = [data[e] for e in retained(data, path)]
    n = Counter(x.obs for x in seq)
    return n[1], n[-1], n[0], sum((x.ref for x in seq), F()), sum(x.move for x in seq)


@dataclass
class Clip:
    rec: str
    roles: tuple
    a: list
    b: list
    links: dict
    data: dict
    answer: Answer
    scores: dict
    removed: int


def match(rec, calls, veto=False, plain=False):
    n = Counter(r for r, _ in calls)
    roles = tuple(sorted(sorted(n, key=lambda r: (-n[r], r))[:2]))
    a, b = (sorted([x for k, x in calls if k == r], key=lambda x: x.t) for r in roles)
    links = graph(a, b, veto)
    data = steps(a, b, links, plain)
    answer = solve(links, data)
    scores = {
        key: summary(data, path)
        for key, path in [
            ("local", None),
            ("greedy", greedy(links)),
            ("whole", answer.path),
        ]
    }
    return Clip(
        rec,
        roles,
        a,
        b,
        links,
        data,
        answer,
        scores,
        len(graph(a, b)) - len(links) if veto else 0,
    )


EARLY = ("106a", "114b", "119a", "061b", "078a", "085a")
LATE = ("091b", "097a", "100b", "115b", "133b+134a")


def readrows(lines):
    def tick(s):
        return round(Decimal(s or "0") * S)

    rows = defaultdict(list)
    for i, x in enumerate(csv.DictReader(lines), 2):
        g = tuple(
            tick(x.get("ICI" + str(j))) for j in range(1, min(3, int(x["nClicks"])))
        )
        rows[x["REC"]].append((int(x["Whale"]), Call(i, tick(x["TsTo"]), g)))
    return rows


def panel(rows, groups, two=False, **kwargs):
    mapping = {"sw" + d: k for k in groups for d in k.split("+")}
    clips = {g: [] for g in groups}
    total = outside = single = multi = third = used = 0
    for rec, calls in sorted(rows.items()):
        n = len(calls)
        total += n
        k = mapping.get(rec[:6])
        num = len({r for r, _ in calls})
        if not k:
            outside += n
        elif num < 2:
            single += n
        elif num > 2 and two:
            multi += n
        else:
            c = match(rec, calls, **kwargs)
            clips[k].append(c)
            used += len(c.a) + len(c.b)
            third += n - len(c.a) - len(c.b)
    assert outside + single + multi + third + used == total
    return clips, (total, outside, single, multi, third, used)


@dataclass
class Group:
    scores: dict
    support: tuple
    values: tuple

    @property
    def size(self):
        return sum(self.support)


def aggregate(clips):
    scores = {}
    for k in ["local", "greedy", "whole"]:
        scores[k] = tuple(sum(c.scores[k][j] for c in clips) for j in range(5))
    freq = Counter(
        "forced" if u == c.answer.count else "optional" if u else "excluded"
        for c in clips
        for u in c.answer.use.values()
    )
    support = (freq["forced"], freq["optional"], freq["excluded"])
    values = tuple(F(a - b) - ref for a, b, _, ref, _ in scores.values()) + (
        sum((c.answer.low for c in clips), F()),
        sum((c.answer.high for c in clips), F()),
    )
    assert (
        sum(support) == sum(scores["local"][:3]) and values[3] <= values[2] <= values[4]
    )
    return Group(scores, support, values)


def combine(groups):
    keep = [g for g in groups if g.size]
    if not keep:
        return None
    return tuple(sum(g.values[i] / g.size for g in keep) / len(keep) for i in range(5))


def fmt(x):
    return f"{float(x):+.6f}"


def line(g):
    parts = []
    for a, b, c, ref, m in g.scores.values():
        parts.append(f"{a}/{b}/{c}:{fmt(ref)}:{m}")
    return " ".join(parts) + " | " + "/".join(map(str, g.support))


def means(groups):
    x = combine(groups)
    return " ".join(map(fmt, x)) if x else "NA"


def show_examples(clips):
    seen = set()
    kinds = defaultdict(list)
    for c in clips:
        chosen = set(retained(c.data, c.answer.path))
        for edge, x in sorted(c.data.items()):
            ways = c.answer.use[edge]
            status = (
                "excluded"
                if not ways
                else "forced"
                if ways == c.answer.count
                else "optional"
            )
            kinds[status].append(x.gain)
            for label in (status, "opposite" if x.obs < 0 and edge in chosen else ""):
                if not label or label in seen:
                    continue
                seen.add(label)
                i, j = edge
                ids = tuple(u.row for u in (c.a[i - 1], c.b[j - 1], c.a[i], c.b[j]))
                print(
                    "example",
                    label,
                    c.rec,
                    c.roles,
                    ids,
                    "uses",
                    ways,
                    "of",
                    c.answer.count,
                    "kept",
                    edge in chosen,
                    "obs/ref",
                    x.obs,
                    fmt(x.ref),
                )
    for k, seq in sorted(kinds.items()):
        print(
            "local contributions",
            k,
            "positive/negative/zero",
            sum(x > 0 for x in seq),
            sum(x < 0 for x in seq),
            seq.count(0),
            "sum",
            fmt(sum(seq)),
        )


def report(main, retag):
    print("Rows: all outside single multi-excluded third used")
    print(
        "Group: REC edges vetoed maximum | local greedy whole (same/opposite/neutral:expected:movable) | forced/optional/excluded"
    )
    print("Means: local greedy whole min max; equal groups, per local step")
    results = {}
    for source, rows in [("S01", main), ("S19A", retag)]:
        for label, keys, options in [
            ("early", EARLY, {}),
            ("boundary", ("090a",), {}),
            ("later", LATE, {}),
            ("two", LATE, {"two": True}),
            ("veto", LATE, {"veto": True}),
            ("plain", LATE, {"plain": True}),
        ]:
            clips, counts = panel(rows, keys, **options)
            groups = {k: aggregate(v) for k, v in clips.items()}
            results[source, label] = groups
            print(source, label, "rows", *counts)
            for k, cs in clips.items():
                print(
                    k,
                    len(cs),
                    sum(len(c.links) for c in cs),
                    sum(c.removed for c in cs),
                    sum(len(c.answer.path) for c in cs),
                    "|",
                    line(groups[k]),
                )
            flat = [c for cs in clips.values() for c in cs]
            print("total", line(aggregate(flat)))
            print("mean", means(groups.values()))
            for k in keys:
                print("omit", k, means([g for j, g in groups.items() if j != k]))
            if label in ("later", "early"):
                show_examples(flat)
    return results


def verdict(results):
    late = results["S01", "later"]
    groups = list(late.values())
    if (
        sum(g.size for g in groups) < 40
        or sum(g.size >= 3 for g in groups) < 4
        or sum(g.scores["whole"][4] for g in groups) < 20
    ):
        return "LOW"
    tests = [
        combine(results[src, key].values())
        for src, key in [
            ("S01", "early"),
            ("S19A", "later"),
            ("S01", "two"),
            ("S01", "veto"),
        ]
    ]
    if None in tests:
        return "LOW"
    omissions = [combine([g for k, g in late.items() if j != k]) for j in late]
    ok = (
        combine(groups)[3] >= F(1, 20)
        and min(x[3] for x in omissions) > 0
        and min(x[2] for x in tests) > 0
    )
    return "PASS" if ok else "FAIL"


def load(root):
    paths = []
    for row in Path(__file__).with_name("inputs.tsv").read_text().splitlines():
        digest, name, _ = row.split("\t")
        path = root / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("digest: " + name)
        paths.append(path)
    if [p.name for p in paths] != ["dialogues.csv", "retag.csv"]:
        raise ValueError("unexpected inputs")
    return [readrows(p.read_text(encoding="utf-8-sig").splitlines()) for p in paths]


if __name__ == "__main__":
    print("robust positive", verdict(report(*load(Path(sys.argv[1])))))
