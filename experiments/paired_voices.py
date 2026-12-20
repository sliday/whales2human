"""Audit whether both tags record one opening or a possible exchange at departure."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path
from runpy import run_path
from statistics import median
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
base = run_path(str(HERE / "departure.py"))
clock = run_path(str(HERE / "other_tag.py"))
TOL = Decimal(".002")


class Mark(NamedTuple):
    row: int
    start: Decimal
    gaps: tuple
    role: str

    @property
    def fifth(self):
        if len(self.gaps) >= 4 and min(self.gaps[:4]) > 0:
            return self.start + sum(self.gaps[:4])
        return None


def inputs(root):
    depth, exits, tables = {}, defaultdict(list), defaultdict(lambda: defaultdict(list))
    for path in base["inputs"](root, False):
        if path.suffix == ".csv":
            src = path.parent.name
            with path.open(encoding="utf-8-sig", newline="") as stream:
                for i, r in enumerate(csv.DictReader(stream), 2):
                    gaps = tuple(Decimal(r.get(f"ICI{k}") or "0") for k in range(1, int(r["nClicks"])))
                    role = ("W" if r["Whale"] == "1" else "N") if src == "S01" else (
                        {"1.0": "W", "0.0": "N"}.get(r["Focal"], "?"))
                    tables[src][r["REC"][:6]].append(Mark(i, Decimal(r["TsTo"]), gaps, role))
        else:
            tag = "sw" + path.name[5:9]
            depth[tag], hz = base["pressure"](path, tag)
            if hz != 10:
                raise ValueError(f"Check sampling rate: {tag}")
            exits[tag] = [int(i) for i, result in base["departures"](depth[tag], hz) if result == "deep"]
    with (HERE / "departure-events.csv").open(newline="") as stream:
        reference = [(r["tag"], int(r["sample"])) for r in csv.DictReader(stream)]
    if sorted(reference) != sorted((tag, i) for tag, seq in exits.items() for i in seq):
        raise ValueError("Check the original exits")
    for table in tables.values():
        for rows in table.values():
            rows.sort(key=lambda c: c.start)
    return depth, exits, tables


def align(exits, table):
    anchors, clocks = {}, {}
    for tag, samples in exits.items():
        anchors[tag] = [(c.row, c.start, c.gaps[:4]) for c in table[tag] if c.fifth is not None
                        and all(c.fifth < Decimal(i)/10-120 or c.start > Decimal(i)/10+120
                                for i in samples)]
    for a, b in (("sw119a", "sw119b"), ("sw078a", "sw078c"), ("sw090a", "sw090b")):
        matches = clock["align"](a, b, anchors, TOL, False)
        offset = median(y[1]-x[1] for x, y in matches)
        left, right = zip(*matches)
        clocks[a, b] = offset, [(min(t[1] for t in side), max(t[1] for t in side))
                                 for side in (left, right)]
    return clocks


def windows(exits, depth, clocks, margin):
    results = []
    for (a, b), (offset, spans) in clocks.items():
        paired = [(x, y) for x, y in product(exits[a], exits[b])
                  if abs(Decimal(y-x)/10 - offset) <= margin]
        for j in (0, 1):
            if len({pair[j] for pair in paired}) != len(paired):
                raise ValueError("Ambiguous departure pairing")
        single = [(x, None) for x in exits[a] if all(x != p[0] for p in paired)]
        single += [(None, y) for y in exits[b] if all(y != p[1] for p in paired)]
        for x, y in paired + single:
            zero = max(Decimal(i)/10 - t for i, t in ((x, 0), (y, offset)) if i is not None)
            times = (zero, zero+offset)
            if any((t-60)*10 < 4 or (t+70)*10 >= len(depth[tag])
                   for tag, t in zip((a, b), times)):
                print("Incomplete", a, b, x, y)
                continue
            inside = all(lo <= t-60 and hi >= t+70 for (lo, hi), t in zip(spans, times))
            results.append((a, b, x, y, zero, offset, inside))
    return results


def compatible(x, y, offset, full=False):
    if x.fifth is None or y.fifth is None or abs(y.start-x.start-offset) > Decimal(".5"):
        return False
    if full and (len(x.gaps) != len(y.gaps) or min(x.gaps + y.gaps) <= 0):
        return False
    n = len(x.gaps) if full else 4
    return all(abs(u-v) < TOL for u, v in zip(x.gaps[:n], y.gaps[:n]))


def links(left, right, offset):
    return clock["unique"]([(x, y) for x, y in product(left, right) if compatible(x, y, offset)])


def reply(cue, rows, offset, depths):
    next_rows = [[c for c in table if first.fifth < c.start <= first.fifth+8]
                 for table, first in zip(rows, cue)]
    if not all(next_rows):
        return "missing next mark"
    second = tuple(candidates[0] for candidates in next_rows)
    if second not in links(*next_rows, offset):
        return "unmatched next start"
    for table, first, after in zip(rows, cue, second):
        for mark in (first, after):
            if any(c != mark and mark.start <= c.start <= mark.fifth for c in table):
                return "competing starts"
    rates = []
    for depth, mark in zip(depths, cue):
        i = int(mark.start*10)
        rates.append(round(float(depth[i-10] - depth[i-60])/5, 6))
    roles = "".join(c.role for c in cue)
    later = "".join(c.role for c in second)
    return (tuple(c.row for c in cue), roles, tuple(rates), tuple(c.row for c in second), later,
            tuple(str(n.start-c.fifth) for c, n in zip(cue, second)),
            compatible(*second, offset, full=True), "reversed" if later == roles[::-1] else "no reversal")


def audit(events, table, depth, shift, details):
    counts, decisions = defaultdict(Counter), {}
    for a, b, x, y, zero, offset, inside in events:
        kind = "paired" if x is not None and y is not None else "isolated"
        rows = (table[a], table[b])
        sides = [[c for c in seq if c.fifth is not None and c.fifth-c.start < Decimal(".5")
                  and 0 <= c.fifth-t-shift < 60] for seq, t in zip(rows, (zero, zero+offset))]
        found = links(*sides, offset)
        strict = sum(compatible(u, v, offset, full=True) for u, v in found)
        roles = Counter(u.role+v.role for u, v in found)
        decoys = sum(len(links(*sides, offset+j)) for j in range(-10, 11) if j)
        single = [(u, v) for u, v in found if u.role+v.role in ("WN", "NW")]
        counts[kind].update(events=1, bracketed=int(inside), linked=int(bool(found)),
                            bracketed_linked=int(inside and bool(found)),
                            left=len(sides[0]), right=len(sides[1]), shared=len(found),
                            full=strict, decoys=decoys, **roles)
        key = (a, b, x, y)
        if details:
            print("window", *key, inside, [len(s) for s in sides], len(found), strict, dict(roles))
            for u, v in found:
                print("  match", u.row, v.row, u.role+v.role, len(u.gaps)+1, len(v.gaps)+1,
                      "residual", v.start-u.start-offset, "full", compatible(u, v, offset, True))
        if single:
            decisions[key] = reply(single[0], rows, offset, (depth[a], depth[b]))
            print("  contact", *key, decisions[key])
    for kind, results in counts.items():
        print(kind, dict(results))
    return decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    depth, exits, tables = inputs(args.root)
    offsets = align(exits, tables["S01"])
    available = {tag for pair in offsets for tag in pair}
    print("Exits without aligned peer", sum(len(v) for k, v in exits.items() if k not in available))
    events = windows(exits, depth, offsets, 60)
    if events != windows(exits, depth, offsets, 120):
        raise ValueError("Check the pairing margin sensitivity")
    print("Same pairs at 60 and 120 s")
    for shift in (0, -2, 2):
        for src, table in sorted(tables.items()):
            print(src, "window shift", shift)
            audit(events, table, depth, shift, args.details)
