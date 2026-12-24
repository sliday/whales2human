"""Local A/B/X retrieval; replace only X's measurement, not its label."""

import csv
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from statistics import mean, median

T = 10_000_000
HERE = Path(__file__).resolve().parent


def ticks(s):
    return round(Decimal(s) * T)


def pulse(r):
    xs = [Decimal(r[f"IPI{i}"] or "0") for i in range(1, 4)]
    if any(not a.is_finite() or a <= 0 or a == 65535 for a in xs):
        return None
    return round(median(xs) * 1_000_000)


@dataclass(frozen=True)
class Mark:
    i: int
    rec: str
    t: int
    g: tuple
    role: str

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def group(self):
        d = self.tag[2:5]
        return "133+134" if d in ("133", "134") else d


def bucket(xs, key):
    out = defaultdict(list)
    for x in xs:
        out[key(x)].append(x)
    return out


def load(root):
    files = {}
    for line in (HERE / "inputs.tsv").read_text().splitlines():
        h, n, _ = line.split("\t")
        f = root / n
        if sha256(f.read_bytes()).hexdigest() != h:
            raise ValueError(n)
        files[n] = f

    def source(n):
        with files[n].open(encoding="utf-8-sig", newline="") as f:
            yield from enumerate(csv.DictReader(f), 2)

    data = bucket(
        source("retag.csv"), lambda ir: (ir[1]["REC"], Decimal(ir[1]["TsTo"]))
    )
    marks = []
    values = {}
    joins = {}
    counts = Counter()
    for i, r in source("dialogues.csv"):
        g = tuple(ticks(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
        a = Mark(i, r["REC"], ticks(r["TsTo"]), g, r["Whale"])
        marks.append(a)
        matches = data.get((a.rec, Decimal(r["TsTo"])), [])
        if len(g) < 2:
            counts["short"] += 1
            continue
        if len(matches) != 1:
            counts["missing" if not matches else "multi"] += 1
            continue
        j, u = matches[0]
        if int(u["nClicks"]) != len(g) + 1:
            counts["count"] += 1
            continue
        if any(abs(ticks(u[f"ICI{k}"]) - g[k - 1]) > 1000 for k in (1, 2)):
            counts["gap"] += 1
            continue
        joins[i] = j
        p = pulse(u)
        if p is None:
            counts["invalid"] += 1
            continue
        counts["ready"] += 1
        values[i] = p
    assert sum(counts.values()) == len(marks)
    return marks, values, joins, counts


def dirty(marks):
    bad = set()
    for rows in bucket(marks, lambda a: a.tag).values():
        table = sorted(
            (t, a.i, k)
            for a in rows
            for k, t in enumerate(accumulate(a.g, initial=a.t))
        )
        for t, i, k in table:
            if k >= 3:
                continue
            j = bisect_left(table, (t - 20000,))
            while j < len(table) and table[j][0] <= t + 20000:
                if table[j][1] != i:
                    bad.add(i)
                    break
                j += 1
    return bad


def modal(c):
    two = c.most_common(2)
    if not two or two[0][1] < 5 or (len(two) > 1 and two[1][1] == two[0][1]):
        return None
    return two[0][0]


def match(marks):
    candidates = []
    report = []
    tags = bucket((m for m in marks if len(m.g) >= 2 and min(m.g) > 0), lambda a: a.tag)
    for a, b in combinations(sorted(tags), 2):
        if a[:5] != b[:5]:
            continue
        pairs = []
        for x, y in product(tags[a], tags[b]):
            if len(x.g) != len(y.g):
                continue
            delta = max(abs(g - h) for g, h in zip(x.g, y.g, strict=True))
            if delta < 20000:
                pairs.append((round(Fraction(y.t - x.t, T)), x, y, delta))
        c = Counter(p[0] for p in pairs)
        mode = modal(c)
        n = 0
        if mode is not None:
            for s, x, y, d in pairs:
                if abs(y.t - x.t - mode * T) <= 15_000_000:
                    others = c.copy()
                    others[s] -= 1
                    candidates.append((x.i, y.i, d < 10000 and modal(others) == mode))
                    n += 1
        report.append((a, b, len(pairs), mode, n))
    cnt = Counter(i for x, y, _ in candidates for i in (x, y))
    links = {}
    strict = set()
    for i, j, ok in candidates:
        if cnt[i] == cnt[j] == 1:
            links[i] = j
            links[j] = i
            if ok:
                strict.update([i, j])
    return links, strict, report


def eligible(a, b, x):
    return (
        a.rec == b.rec == x.rec
        and a.role != b.role
        and 0 < b.t - a.t <= 8 * T
        and 0 < x.t - b.t <= 8 * T
        and all(len(r.g) >= 2 and min(r.g[:2]) > 0 for r in (a, b, x))
        and all(r.t + sum(r.g[:2]) < x.t for r in (a, b))
    )


def opps(marks):
    for _, rs in sorted(bucket(marks, lambda m: m.tag).items()):
        rs.sort(key=lambda a: (a.t, a.i))
        c = Counter(a.t for a in rs)
        used = set()
        for a, b, x in zip(rs, rs[1:], rs[2:]):
            if eligible(a, b, x) and all(c[r.t] == 1 for r in (a, b, x)):
                ids = {a.i, b.i, x.i}
                disjoint = used.isdisjoint(ids)
                if disjoint:
                    used.update(ids)
                yield a, b, x, disjoint


def pick(a, b):
    return "A" if a < b else "B" if a > b else "="


def guess(a, b, x):
    if x is None:
        return None, None
    u, v = abs(x - a), abs(x - b)
    p = pick(u, v)
    return p, p if min(u, v) <= 50000 and max(u, v) >= 100000 else "-"


@dataclass(frozen=True)
class Case:
    group: str
    ids: tuple
    v: tuple
    local: str
    safe: str
    swap: str | None
    remote: str | None
    timing: str
    truth: str
    flags: frozenset


def call(a, b, x, y, vals, flags=()):
    pa, pb, px, py = vals
    local, safe = guess(pa, pb, px)
    swap, remote = guess(pa, pb, py)
    timing = pick(*(sum(abs(z - w) for z, w in zip(m.g[:2], x.g[:2])) for m in (a, b)))
    truth = "A" if x.role == a.role else "B" if x.role == b.role else "O"
    return Case(
        x.group,
        (a.i, b.i, x.i, y.i if y else None),
        tuple(vals),
        local,
        safe,
        swap,
        remote,
        timing,
        truth,
        frozenset(flags),
    )


def build(root, log=False):
    ms, v, j, c = load(root)
    idx = {m.i: m for m in ms}
    links, strict, report = match(ms)
    bad = dirty(ms)
    counts = Counter()
    rows = []
    for a, b, x, free in opps(ms):
        y = idx.get(links.get(x.i))
        r = [a, b, x]
        vals = [v.get(m.i) for m in r]
        counts["opportunities"] += 1
        if None in vals:
            counts["no-local"] += 1
            continue
        py = v.get(y.i) if y else None
        counts["unlinked" if not y else "no-alt" if py is None else "paired"] += 1
        flags = set()
        if free:
            flags.add("disjoint")
        if all(len(m.g) == 4 for m in r):
            flags.add("five")
        if not any(m.i in bad for m in r):
            flags.add("clean")
            if y and y.i not in bad:
                flags.add("clean4")
        if x.i in strict:
            flags.add("strict")
        rows.append(call(a, b, x, y, vals + [py], flags))
    assert (
        len(rows)
        == counts["opportunities"] - counts["no-local"]
        == sum(counts[k] for k in ("unlinked", "no-alt", "paired"))
    )
    if log:
        print("S01", len(ms), "S19 joins", len(j), sorted(c.items()))
        print("tags, candidates, mode s, in window")
        for line in report:
            print(*line)
        print(
            "unique links",
            len(links) // 2,
            "strict",
            len(strict) // 2,
            "collision rows",
            len(bad),
        )
        print("decisions", sorted(counts.items()))
    return rows


def pt(a, z):
    return 0.5 if a == "=" else int(a == z)


def group_score(rs, paired):
    return [
        mean(pt(p, z.truth) for z in rs for p in [f(z)])
        for f in (lambda z: z.local, lambda z: z.timing, lambda z: "A", lambda z: "B")
        + ((lambda z: z.swap,) if paired else ())
    ]


def fmt(vals):
    return " ".join(f"{a:.4f}" for a in vals)


def opened(rs, key):
    o = [z for z in rs if z.truth == "O"]
    k = [z for z in rs if z.truth != "O"]
    return (
        sum(getattr(z, key) == z.truth for z in k),
        sum(getattr(z, key) not in ("-", z.truth) for z in k),
        sum(getattr(z, key) == "-" for z in k),
        sum(getattr(z, key) != "-" for z in o),
        sum(getattr(z, key) == "-" for z in o),
    )


def panel(name, rs, paired=False):
    print(
        "\n" + name,
        "n A/B/O | local timing A B [swap] | open right wrong skip false reject [open swap]",
    )
    means = []
    groups = []
    known = [r for r in rs if r.truth != "O"]
    for g, vs in sorted(bucket(rs, lambda q: q.group).items()):
        k = [r for r in vs if r.truth != "O"]
        p = "-"
        if k:
            groups.append(g)
            means.append(group_score(k, paired))
            p = fmt(means[-1])
        print(
            g,
            *(sum(z.truth == l for z in vs) for l in "ABO"),
            "|",
            p,
            "|",
            *opened(vs, "safe"),
            *(opened(vs, "remote") if paired else ()),
        )
    print(
        "ALL",
        *(sum(z.truth == l for z in rs) for l in "ABO"),
        "groups with outsider",
        len({z.group for z in rs if z.truth == "O"}),
        "|",
        *opened(rs, "safe"),
        *(opened(rs, "remote") if paired else ()),
    )
    if not known:
        return
    print("POOLED", fmt(group_score(known, paired)))
    for l in "AB":
        block = [z for z in known if z.truth == l]
        if block:
            print("class", l, fmt(group_score(block, paired)))
    for omit in [None] + groups:
        keep = [p for g, p in zip(groups, means) if omit != g]
        if keep:
            print("equal omit", omit, len(keep), fmt(map(mean, zip(*keep))))
    if paired:

        def outcome(z):
            if "=" in (z.local, z.swap):
                return "tie"
            return (
                ("hit" if z.local == z.truth else "miss")
                + "-"
                + ("hit" if z.swap == z.truth else "miss")
            )

        print(
            "unique X links all/known",
            *(len({tuple(sorted(z.ids[2:])) for z in rr}) for rr in (rs, known)),
            "decisions",
            sorted(Counter(map(outcome, known)).items()),
        )
        if name == "paired":
            print(
                "exceptions: S01 A B X alternateX, true/local/swap/openLocal/openSwap, IPI millionths of ms"
            )
            for z in rs:
                if (z.truth != "O" and (outcome(z) != "hit-hit")) or (
                    z.truth == "O" and (z.safe != "-" or z.remote != "-")
                ):
                    print(*z.ids, z.truth + z.local + z.swap + z.safe + z.remote, *z.v)


def main(root):
    rows = build(root, True)
    both = [r for r in rows if r.swap is not None]
    for name, block, paired, tests in [
        ("paired", both, True, ("strict", "clean4", "five", "disjoint")),
        ("local", rows, False, ("clean", "five", "disjoint")),
    ]:
        panel(name, block, paired)
        for tag in tests:
            panel(name + " " + tag, [r for r in block if tag in r.flags], paired)
    used = {z.group for z in both}
    panel("no paired rows on group", [z for z in rows if z.group not in used])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
