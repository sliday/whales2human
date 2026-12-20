"""T01. Test five-click tempo against prior movement on the same tag."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from math import floor
from pathlib import Path
from runpy import run_path
from typing import NamedTuple

phase = run_path(str(Path(__file__).with_name("phase.py")))
base = phase["base"]


class Call(NamedTuple):
    row: int
    tag: str
    wearer: bool
    start: Decimal
    length: int
    gaps: tuple


def read(path):
    original = path.parent.name == "S01"
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for i, record in enumerate(csv.DictReader(stream), 2):
            length = int(record["nClicks"])
            stop = length if original else min(length, 5)
            gaps = tuple(Decimal(record[f"ICI{k}"] or "0") for k in range(1, stop))
            wearer = record["Whale"] == "1" if original else record["Focal"] == "1.0"
            yield Call(i, record["REC"][:6], wearer, Decimal(record["TsTo"]), length, gaps)


def distance(a, b):
    return max(abs(x - y) for x, y in zip(a, b))


def select(call, original, retagged, rivals, depth, hz):
    if not call.wearer or call.length < 5 or min(call.gaps[:4]) <= 0:
        return "role or opening"
    matches = [r for r in retagged if r.length == call.length
               and abs(r.start - call.start) < Decimal(".001")
               and distance(call.gaps[:4], r.gaps) < Decimal(".002")]
    if len(matches) != 1 or not matches[0].wearer:
        return "role or match unresolved"
    if any(r.tag != call.tag and distance(call.gaps, r.gaps) < Decimal(".002") for r in rivals):
        return "double credit"
    span = sum(call.gaps[:4])
    end = call.start + span
    if call.start < 60 or floor(end * hz) >= len(depth):
        return "edge"
    overlap = [r for r in original if r.row != call.row and call.start - 60 <= r.start <= end]
    if any(r.start >= call.start for r in overlap):
        return "competing start"
    last = floor((call.start - 1) * hz)
    first = floor((call.start - 6) * hz)
    speed = float(depth[last] - depth[first]) / 5
    return not overlap, span < Decimal(".5"), speed, matches[0].row


def report(label, events):
    tags = defaultdict(list)
    for date, call, fast, speed in events:
        tags[date, call.tag].append((call, fast, speed))
    days = defaultdict(Counter)
    examples, complete = [], []
    for (day, tag), rows in tags.items():
        counts = Counter((fast, rate >= .9) for _, fast, rate in rows)
        n = len(rows)
        alarms = counts[True, True] + counts[True, False]
        actual = counts[True, True] + counts[False, True]
        expected = n - alarms - actual + Fraction(2*alarms*actual, n)
        days[day].update(counts)
        days[day].update(n=n, expected=expected)
        for (a, _, va), (b, _, vb) in combinations([r for r in rows if r[1]], 2):
            if abs(a.start - b.start) < 60:
                continue
            if a.length == b.length and distance(a.gaps, b.gaps) < Decimal(".002"):
                complete.append((tag, a.row, b.row, (va >= .9) != (vb >= .9)))
            if (va >= .9) != (vb >= .9):
                examples.append((distance(a.gaps[:4], b.gaps[:4]), tag, a.row, b.row, va, vb))
    print(label, len(events), "openings on", len(days), "dates")
    effects, total = [], Counter()
    keys = [(True, True), (True, False), (False, True), (False, False)]
    for day, c in sorted(days.items()):
        total.update(c)
        effects.append((c[True, True] + c[False, False] - c["expected"]) / c["n"])
        print(day, c["n"], "TP FP FN TN", *(c[k] for k in keys),
              f"expected={float(c['expected']):.3f}")
    if effects:
        print("Totals TP FP FN TN", *(total[k] for k in keys),
              f"expected={float(total['expected']):.3f}", phase["compare"](effects))
    if examples:
        delta, tag, a, b, va, vb = min(examples)
        print(f"Closest conflict {tag} rows {a}/{b} max gap difference={delta*1000} ms",
              f"rates={va:.5f}/{vb:.5f} m/s")
    print("Exploratory full matches", len(complete), "opposite classes",
          [pair[:3] for pair in complete if pair[3]])


def inspect_pair(original, retagged, depth, hz):
    """Audit the two complete five-click calls found after the main test."""
    earlier = {c.row: c for c in original}
    checks = {c.row: c for c in retagged}
    print("sw085a gap difference (ms)", distance(earlier[1778].gaps, earlier[1889].gaps)*1000)
    for row, other in ((1778, 1750), (1889, 1859)):
        call, check = earlier[row], checks[other]
        if not (call.wearer and check.wearer and call.length == check.length == 5
                and call.start == check.start and call.gaps == check.gaps):
            raise ValueError(f"Check the role and timing on S01 row {row}")
        prev = max((c for c in original if c.start < call.start), key=lambda c: c.start)
        i = floor(call.start * hz)
        rate = [(depth[j-hz] - depth[j-6*hz])/5 for j in range(i-2*hz, i+2*hz+1)]
        print(f"S01 {row} S22 {other} prior row {prev.row} margin",
              f"{call.start - prev.start - sum(prev.gaps)} s, depth={depth[i]:.5f} m,",
              f"max over 180 s={max(depth[i:i+180*hz+1]):.5f} m,",
              f"rates with 2 s shifts={min(rate):+.5f} to {max(rate):+.5f} m/s")


def main(root, extra, details):
    calls, rivals, files = defaultdict(list), defaultdict(list), {}
    for path in base["inputs"](root, extra):
        if path.suffix == ".csv":
            for call in read(path):
                source = path.parent.name
                calls[source, call.tag].append(call)
                if source == "S01" and call.wearer:
                    rivals[call.tag[:5], call.length].append(call)
        else:
            tag = "sw" + path.name[5:9]
            if tag not in ("sw103a", "sw114a", "sw133a"):
                files[tag] = path
    counts, events, records = defaultdict(Counter), defaultdict(list), []
    for tag, path in sorted(files.items()):
        day = datetime.strptime(path.name[2:4] + tag[2:5], "%y%j").date().isoformat()
        group = "primary" if day < "2015-04-01" else "spent"
        depth, fs = base["pressure"](path, tag)
        original = calls["S01", tag]
        if tag == "sw085a":
            inspect_pair(original, calls["S22", tag], depth, int(fs))
        for c in original:
            result = select(c, original, calls["S22", tag], rivals[tag[:5], c.length],
                            depth, Decimal(str(fs)))
            if isinstance(result, str):
                counts[group][result] += 1
                continue
            strict, fast, speed, match = result
            counts[group]["strict" if strict else "recent start"] += 1
            event = day, c, fast, speed
            events[group+"-wide"].append(event)
            if strict:
                events[group+"-strict"].append(event)
            row = (group, day, tag, c.row, int(strict), int(fast), int(speed >= .9))
            records.append(tuple(map(str, row)))
            if details:
                print(*row, f"speed={speed:.5f} S22={match} span={sum(c.gaps[:4])}")
    for group, reasons in counts.items():
        print("Selection", group, sum(reasons.values()), dict(reasons))
    for label, rows in sorted(events.items()):
        report(label, rows)
    phase["verify"]("context-events.csv", records, extra)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--extra", action="store_true")
    args = parser.parse_args()
    main(args.root, args.extra, args.details)
