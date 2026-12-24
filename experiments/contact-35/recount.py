"""Independent rebuild of the IPI-dependent displays in click-bend (#1766)."""

import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import pairwise, product
from pathlib import Path
from statistics import median
from zipfile import ZipFile

from openpyxl.utils import get_column_letter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a

GROUPS = {
    "fit": "106a 114b 119a 061b 078a 085a",
    "main": "091b 097a 100b 115b 133b 134a",
    "extra": "090a 103a",
}


@dataclass(frozen=True)
class Call:
    i: int
    rec: str
    role: int
    t: tuple
    ok: bool


def adjacent(g):
    order = sorted(g, key=lambda z: (z.t[0], z.i))
    counts = Counter(z.t[0] for z in order)
    for x, y in pairwise(order):
        if x.role == y.role or not 20000 < y.t[0] - x.t[0] <= 1500000:
            continue
        if counts[x.t[0]] != 1 or counts[y.t[0]] != 1:
            continue
        dt = [v - u for u, v in zip(x.t, y.t)]
        if len(x.t) == len(y.t) and all(abs(b - a) < 2000 for a, b in pairwise(dt)):
            continue
        yield x, y


def fingerprint(events, p):
    valid = eq = cmp = hit = 0
    expected = F()
    for i, j, x, y, _ in events:
        u, v = p[i][x], p[j][y]
        if u is None or v is None:
            continue
        valid += 1
        eq += u == v
        rest = [b for k, b in enumerate(p[j]) if k != y and b is not None]
        if rest:
            cmp += 1
            hit += u == v
            expected += F(rest.count(u), len(rest))
    return (
        len(events),
        valid,
        eq,
        len(events) - valid,
        cmp,
        hit,
        round(float(expected), 5),
    )


def collect(groups, p):
    near = []
    keep = []
    for rec in sorted(groups):
        used = set()
        for u, v in adjacent(groups[rec]):
            both = [
                (u.i, v.i, x, y, abs(a - b))
                for x, a in enumerate(u.t)
                for y, b in enumerate(v.t)
                if abs(a - b) < 10000
            ]
            near.extend(both)
            if not both or any(
                t.i in used or not t.ok or None in p[t.i] for t in (u, v)
            ):
                continue
            case = min(both, key=lambda q: q[4])
            if case[4] < 100:
                keep.append(case)
                used.update([u.i, v.i])
    return near, keep


def offset(u, v, mask=-1):
    if len(u.t) != len(v.t):
        return None
    d = [b - a for i, (a, b) in enumerate(zip(u.t, v.t)) if i != mask]
    return median(d) if max(d) - min(d) <= 2000 else None


def trial(event, valid, src, dst, calls, p):
    i, j, x, y, _ = event
    u, v = calls[i], calls[j]

    def side(call, k):
        return [(b, off) for b in valid[dst] if (off := offset(call, b, k)) is not None]

    options = [
        (c, r, d, s)
        for (c, r), (d, s) in product(side(u, x), side(v, y))
        if c.rec == d.rec and c.role != d.role and abs(r - s) <= 100000
    ]
    if len(options) != 1:
        return ("unmatched" if not options else "ambiguous", len(options))
    c, r, d, s = options[0]
    guards = set()
    for h in valid[src]:
        if h.i in (i, j):
            continue
        ok = [
            b.i
            for b in valid[dst]
            if b not in (c, d)
            and (off := offset(h, b)) is not None
            and abs(off - (r + s) / 2) <= 100000
        ]
        if len(ok) == 1:
            guards.update(ok)
    clean = (
        len(guards) >= 3
        and abs(c.t[x] - u.t[x] - r) <= 2000
        and abs(d.t[y] - v.t[y] - s) <= 2000
        and abs(d.t[y] - c.t[x]) >= 2000
        and p[i][x] == p[j][y]
        and p[c.i][x] != p[d.i][y]
        and None not in (p[c.i][x], p[d.i][y])
    )
    return ("link", c.i, d.i, len(guards), clean)


def count(rows, legacy, show=True):
    p = {i: a.pulses(r, legacy) for i, r in rows.items()}
    calls = {}
    by = defaultdict(lambda: defaultdict(list))
    valid = defaultdict(list)
    for i, r in rows.items():
        t = a.times(r, True)
        tag = r["REC"][:6]
        ok = len(t) == int(r["nClicks"]) >= 4 and all(
            20000 <= v - u <= 600000 for u, v in pairwise(t)
        )
        c = Call(i, r["REC"], int(r["Whale"]), t, ok)
        calls[i] = c
        by[tag][c.rec].append(c)
        if c.ok:
            valid[tag].append(c)
    bands = {}
    cases = {}
    trials = {}
    totals = {}
    for panel, tags in GROUPS.items():
        events = []
        kept = []
        attempts = []
        for code in tags.split():
            src = "sw" + code
            near, keep = collect(by[src], p)
            events.extend(near)
            kept.extend(keep)
            for dst in valid:
                if src != dst and src[:5] == dst[:5]:
                    for event in keep:
                        k = (src, dst, *event[:4])
                        result = trial(event, valid, src, dst, calls, p)
                        trials[k] = result
                        attempts.append(result)
        if panel != "extra":
            for lo, hi in [
                (0, 10),
                (10, 100),
                (100, 1000),
                (1000, 2000),
                (2000, 10000),
                (0, 100),
            ]:
                nums = fingerprint([e for e in events if lo <= e[4] < hi], p)
                bands[panel, lo, hi] = nums
                if show:
                    print(panel, lo, hi, *nums)
        eq = exclusive = 0
        expected = F()
        cases[panel] = set()
        for i, j, x, y, _ in kept:
            cases[panel].add((i, j, x, y))
            same = p[i][x] == p[j][y]
            eq += same
            alt = sum(m == n for m, n in product(p[i], p[j])) - same
            expected += F(alt, len(p[i]) * len(p[j]) - 1)
            exclusive += same and alt == 0
        totals[panel] = (
            len(kept),
            eq,
            round(float(expected), 5),
            exclusive,
            len(attempts),
        )
        if show:
            print(
                panel,
                "disjoint n equal expected exclusive attempts",
                *totals[panel],
                dict(Counter(z[0] for z in attempts)),
                "guarded",
                sum(z[0] == "link" and z[3] >= 3 for z in attempts),
                "splits",
                sum(z[0] == "link" and z[4] for z in attempts),
            )
    return bands, cases, trials, totals


def exact_book(root):
    # Keep openpyxl's headers, row selection and strings. Recover numeric IPIs
    # before float conversion can erase differences in the serialized decimals.
    w = a.book(root)
    columns = {
        get_column_letter(j): name
        for j, name in enumerate(next(iter(w.values())), 1)
        if str(name).startswith("IPI")
    }
    with ZipFile(root / "Shane_Annotations.xlsx") as z:
        for _, row in ET.iterparse(z.open("xl/worksheets/sheet1.xml")):
            if not row.tag.endswith("}row"):
                continue
            q = w.get(int(row.attrib["r"]))
            if q is not None:
                for cell in row:
                    field = columns.get(cell.attrib["r"].rstrip("0123456789"))
                    if field and cell.get("t", "n") == "n":
                        q[field] = cell.findtext("{*}v")
            row.clear()
    return w


def source(rows, w):
    index = defaultdict(list)
    for i, r in w.items():
        index[a.key(r)].append(i)
    totals = Counter()
    by = Counter()
    seen = set()
    tagged = Counter()
    matches = differences = availability = unavailable = 0
    largest = 0
    for i, r in rows.items():
        hits = index[a.key(r)]
        totals["rows"] += 1
        if len(hits) != 1:
            totals["not unique"] += 1
            continue
        h = hits[0]
        q = w[h]
        if h in seen:
            raise ValueError("duplicate mapping")
        seen.add(h)
        n = int(r["nClicks"])
        totals["REC differs"] += r["REC"] != q["REC"]
        totals["count differs"] += n != q["nClicks"]
        if n != q["nClicks"]:
            continue
        for k in range(1, n + 1):
            v = f"IPI{k}"
            if v not in r or v not in q:
                totals["no column"] += 1
                continue
            bad = a.pulse(r[v], True) == 65535
            infinite = q[v] == "Inf"
            totals["slots"] += 1
            totals["both"] += bad and infinite
            totals["CSV only"] += bad and not infinite
            totals["book only"] += infinite and not bad
            if bad:
                by[r["Tag"]] += 1
                tagged[i] += 1
            x, y = a.pulse(r[v]), a.pulse(q[v])
            if x is None and y is None:
                unavailable += 1
            elif x is None or y is None:
                availability += 1
                if availability == 1:
                    missing = f"CSV row {i} book row {h} {v} {r[v]} vs {q[v]}"
            elif x == y:
                matches += 1
            else:
                differences += 1
                gap = abs(x - y)
                if gap > largest:
                    largest = gap
                    worst = f"CSV row {i} book row {h} {v} {r[v]} vs {q[v]}"
    print(
        "workbook join",
        dict(totals),
        "flagged rows",
        len(tagged),
        "active 65535 by tag",
        dict(sorted(by.items())),
    )
    print(
        f"IPI exact matches {matches} differences {differences} "
        f"availability discrepancies {availability} both unavailable {unavailable}"
    )
    if differences:
        print("max abs difference ms", largest, worst)
    if availability:
        print("availability", missing)
    print(
        "all CSV active slots and 65535 incl unmatched",
        sum(int(r["nClicks"]) for r in rows.values()),
        sum(x == 65535 for r in rows.values() for x in a.pulses(r, True)),
    )


def main(root):
    a.verify(root)
    rows = a.read(root, "retag.csv")
    source(rows, exact_book(root))
    print(
        "bands in us [low, high): total usable identical missing decoy-eligible matches-on-those expected"
    )
    print("literal positive")
    original = count(rows, True)
    print("corrected")
    clean = count(rows, False)
    for panel in GROUPS:
        before = original[1][panel]
        after = clean[1][panel]
        print(
            panel,
            "dropped and new row pairs",
            sorted((i, j) for i, j, _, _ in before - after),
            sorted((i, j) for i, j, _, _ in after - before),
        )
    print(
        "links retained identically",
        sum(v[0] == "link" and clean[2].get(k) == v for k, v in original[2].items()),
    )
    for k, v in sorted(clean[2].items()):
        if v[0] == "link":
            print(k[:4], v[1:])
    print(
        "March contact IPI ms",
        *(
            a.pulses(rows[i])[j - 1]
            for i, j in [(2203, 4), (2204, 2), (2490, 4), (2491, 2)]
        ),
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
