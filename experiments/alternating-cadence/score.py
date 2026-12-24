"""Score the frozen four-onset recurrence test with an exact conditional null."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, pairwise
from math import comb, lcm
from pathlib import Path
from statistics import mean


HASHES = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
)
SECTIONS = {"sw061b002", "sw061b003", "sw061b004"}


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"Input checksum mismatch: {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def date_label(text):
    try:
        normalized = text.strip().replace("מרץ", "03").replace("מאי", "05")
        return datetime.strptime(normalized, "%d-%m-%Y").date().isoformat()
    except ValueError:
        return None


def number(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def train(row):
    try:
        role = int(row["Whale"])
        n = int(row["nClicks"])
        if role > 0 and 2 <= n <= 41:
            gaps = tuple(number(row[f"ICI{i}"]) for i in range(1, n))
            if all(gap is not None and gap > 0 for gap in gaps):
                return role, gaps
    except ValueError:
        pass
    return None


def recordings(retag, source):
    sections = defaultdict(set)
    for row in source:
        if row["REC"] in SECTIONS:
            sections[row["TsTo"].strip()].add(row["REC"])
    records = defaultdict(list)
    discarded = Counter()
    for line, row in enumerate(retag, 2):
        date, tag, rec = date_label(row["Date"]), row["Tag"], row["REC"]
        if not date:
            discarded["unknown-date rows"] += 1
            continue
        if not rec:
            discarded["empty-REC rows"] += 1
            continue
        collapsed = rec == "sw061b00"
        if collapsed:
            matches = sections[row["TsTo"].strip()]
            if tag != "sw061b" or len(matches) != 1:
                raise SystemExit(f"No unique section for S19A line {line}")
            rec = next(iter(matches))
            discarded["section-recovered rows"] += 1
        records[date, tag, rec].append((number(row["TsTo"]), line, train(row), collapsed))
    return records, discarded


def sequences(rows, counts):
    counts["input rows"] += len(rows)
    if any(t is None for t, *_ in rows):
        counts["unplaced-start REC"] += 1
        counts["unplaced-start REC rows"] += len(rows)
        return
    starts = Counter(t for t, *_ in rows)
    current = []
    for t, line, annotation, _ in sorted(rows):
        why = None
        if starts[t] > 1:
            why = "tied rows"
        elif not annotation:
            why = "invalid-call rows"
        elif current:
            prev_t, _, prev_role, prev_gaps = current[-1]
            if t <= prev_t + sum(prev_gaps):
                why = "overlap/touch breaks"
            elif annotation[0] == prev_role:
                why = "same-role breaks"
            elif t - prev_t > 8:
                why = "over-eight-second breaks"
        if why:
            counts[why] += 1
            if current:
                yield current
            current = []
        if starts[t] == 1 and annotation:
            current.append((t, line, *annotation))
    if current:
        yield current


def blocks(records, *, last=False, drop_collapsed=False, offset=0,
           fine_middle=False, screen=False):
    day_tags = defaultdict(set)
    for day, tag, _ in records:
        day_tags[day].add(tag)
    selected = {day: (max(tags) if last else min(tags)) for day, tags in day_tags.items()}
    cells = defaultdict(list)
    counts = Counter()
    for (day, tag, rec), rows in sorted(records.items()):
        if tag != selected[day]:
            continue
        if drop_collapsed and rows[0][-1]:
            counts["removed collapsed rows"] += len(rows)
            continue
        for seq in sequences(rows, counts):
            counts["sequences"] += 1
            counts["offset rows"] += min(offset, len(seq))
            for start in range(offset, len(seq), 4):
                block = seq[start:start + 4]
                if len(block) < 4:
                    counts["partial rows"] += len(block)
                    continue
                roles = [row[2] for row in block]
                if roles[:2] != roles[2:] or roles[0] == roles[1]:
                    counts["nonalternating blocks"] += 1
                    continue
                close = any(
                    a[2] != b[2] and len(a[3]) >= 2 and len(b[3]) >= 2
                    and all(abs(x-y) <= Decimal(".002") for x, y in zip(a[3][:2], b[3][:2]))
                    for a, b in combinations(block, 2)
                )
                if screen and close:
                    counts["similar-opening blocks"] += 1
                    continue
                first, middle, final = (b[0]-a[0] for a, b in pairwise(block))
                stratum = (middle <= 2, int(middle) if fine_middle else None)
                cells[day, tag, rec, *roles[:2], stratum].append(
                    (first <= 2, final <= 2, tuple(row[1] for row in block))
                )
    return selected, cells, counts


def distribution(rows):
    n = len(rows)
    a = sum(row[0] for row in rows)
    b = sum(row[1] for row in rows)
    return Counter({
        n-a-b+2*k: comb(a, k)*comb(n-a, b-k)
        for k in range(max(0, a+b-n), min(a, b)+1)
    })


def convolve(a, b):
    out = Counter()
    for i, x in a.items():
        for j, y in b.items():
            out[i+j] += x*y
    return out


def summarize(label, records, details=False, **settings):
    print(label)
    tags, cells, counts = blocks(records, **settings)
    print("selection", dict(sorted(counts.items())), "eligible REC", len({key[:3] for key in cells}))
    by_date = defaultdict(list)
    for key, rows in sorted(cells.items()):
        by_date[key[0]].append(rows)
        if details:
            for first, final, lines in rows:
                print("block", *key[:5], int(key[5][0]), int(first), int(final), *lines)
    daily = {}
    for day, tag in sorted(tags.items()):
        n = hits = variable = movable = 0
        dist = Counter({0: 1})
        for rows in by_date[day]:
            w = distribution(rows)
            dist = convolve(dist, w)
            n += len(rows)
            hits += sum(first == last for first, last, _ in rows)
            variable += len(w) > 1
            movable += len(rows) * (len(w) > 1)
        expected = Fraction(sum(k*v for k, v in dist.items()), dist.total())
        print(day, tag, n, hits, f"{float(expected):.6f}", len(by_date[day]), variable, movable)
        if n:
            daily[day] = n, hits, expected, variable, dist
    if not daily:
        return
    scale = lcm(*(row[0] for row in daily.values()))
    pooled = Counter({0: 1})
    observed = 0
    deltas = {}
    for day, (n, hits, expected, _, dist) in daily.items():
        weight = scale // n
        pooled = convolve(pooled, {k*weight: v for k, v in dist.items()})
        observed += hits * weight
        deltas[day] = (hits - expected) / n
    tail = Fraction(sum(v for k, v in pooled.items() if k >= observed), pooled.total())
    informative = sum(row[3] > 0 for row in daily.values())
    effect = mean(deltas.values())
    omissions = {day: mean(delta for other, delta in deltas.items() if other != day)
                 for day in deltas if len(deltas) > 1}
    print("total", sum(row[0] for row in daily.values()), sum(row[1] for row in daily.values()),
          f"{float(sum(row[2] for row in daily.values())):.6f}",
          "dates", len(daily), "informative", informative)
    print(f"equal-date excess {float(effect):+.8f}; exact upper tail {float(tail):.8f}")
    print("omit-date excess", " ".join(f"{day}={float(x):+.8f}" for day, x in omissions.items()))
    if label == "primary":
        if informative < 4:
            verdict = "scope insufficient"
        elif effect <= 0:
            verdict = "retire directional claim"
        elif effect >= Fraction(1, 20) and min(omissions.values()) > 0 and tail <= Fraction(1, 20):
            verdict = "candidate"
        else:
            verdict = "inconclusive"
        print("verdict", verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("s01", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    records, counts = recordings(read(args.retag, HASHES[0]), read(args.s01, HASHES[1]))
    print("input checks", dict(sorted(counts.items())))
    summarize("primary", records, args.details)
    summarize("excluding collapsed REC", records, drop_collapsed=True)
    summarize("last tag", records, last=True)
    for offset in (1, 2, 3):
        summarize(f"offset {offset}", records, offset=offset)
    summarize("finer middle class", records, fine_middle=True)
    summarize("distinct opening screen", records, screen=True)


if __name__ == "__main__":
    main()
