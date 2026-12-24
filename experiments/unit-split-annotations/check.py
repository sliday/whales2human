#!/usr/bin/env python3
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import re
import runpy


def direct_counts(first, second):
    outcomes = Counter()
    for (a1, a2, a3), (b1, b2, b3) in product(first, second):
        outcomes[a1 == b1, a2 == b2, a3 == b3] += 1
    return (
        sum(n for tests, n in outcomes.items() if any(tests)),
        sum(n for (old, sg, _), n in outcomes.items() if old and not sg),
        sum(n for (old, sg, _), n in outcomes.items() if sg and not old),
        sum(n for (old, _, fv), n in outcomes.items() if old and not fv),
        sum(n for (old, _, fv), n in outcomes.items() if fv and not old),
    )


def independent_match(history, full, primitives, tolerance, pattern):
    key = primitives["positive_key"]
    integer = primitives["integer"]
    value = primitives["number"]
    s01_date = primitives["s01_date"]
    workbook_date = primitives["workbook_date"]
    old = [(key(row["codaNUM2018"]), row) for row in history]
    new = [(key(row.get("coda#", "")), row) for row in full]
    old_counts = Counter(k for k, _ in old)
    new_counts = Counter(k for k, _ in new)
    new_unique = {k: row for k, row in new if k is not None and new_counts[k] == 1}
    calls = defaultdict(list)
    for k, a in old:
        if old_counts[k] > 1 or k not in new_unique:
            continue
        b = new_unique[k]
        day = workbook_date(b)
        count = integer(b.get("NumClicks", ""))
        if day is None or not 2005 <= day.year <= 2016 or s01_date(a) != day:
            continue
        if count not in range(5, 11) or count != integer(a["nClicks"]) or not b.get("REC", "").strip():
            continue
        intervals = [f"ICI{i}" for i in range(1, count)]
        gaps = [(value(a.get(name, "")), value(b.get(name, ""))) for name in intervals]
        if any(x is None or y is None or min(x, y) <= 0 or abs(Fraction(x) - Fraction(y)) > tolerance
               for x, y in gaps):
            continue
        labels = tuple(row.get(field, "").strip().upper()
                       for row, field in ((a, "Unit"), (b, "SGUnit"), (b, "FVUnit")))
        if all(re.fullmatch(pattern, label) and label not in ("ZZZ", "UNK") for label in labels):
            calls[day].append(labels)
    return calls


def independent_gap_match(history, full, primitives, tolerance, pattern):
    def blocks(rows, key_field, get_day, click_field):
        key = primitives["positive_key"]
        keys = [key(row.get(key_field, "")) for row in rows]
        counts = Counter(keys)
        result = defaultdict(list)
        for row, k in zip(rows, keys):
            if k is None or counts[k] != 1:
                continue
            day = get_day(row)
            count = primitives["integer"](row.get(click_field, ""))
            if day is None or not 2005 <= day.year <= 2016 or count not in range(5, 11):
                continue
            gaps = [primitives["number"](row.get(f"ICI{i}", "")) for i in range(1, count)]
            if all(value is not None and value > 0 for value in gaps):
                result[day, count].append((row, gaps))
        return result

    left = blocks(history, "codaNUM2018", primitives["s01_date"], "nClicks")
    right = blocks(full, "coda#", primitives["workbook_date"], "NumClicks")
    tolerance = Fraction(tolerance)
    decimal_tol = primitives["Decimal"](tolerance.numerator) / tolerance.denominator
    calls = defaultdict(list)
    for block in left.keys() & right.keys():
        from_left, from_right = defaultdict(list), Counter()
        for i, (_, a) in enumerate(left[block]):
            for j, (_, b) in enumerate(right[block]):
                if abs(a[0] - b[0]) <= decimal_tol and all(
                    abs(Fraction(x) - Fraction(y)) <= tolerance for x, y in zip(a, b)
                ):
                    from_left[i].append(j)
                    from_right[j] += 1
        for i, targets in from_left.items():
            if len(targets) != 1 or from_right[targets[0]] != 1:
                continue
            a, _ = left[block][i]
            b, _ = right[block][targets[0]]
            if not b.get("REC", "").strip():
                continue
            labels = tuple(row.get(field, "").strip().upper()
                           for row, field in ((a, "Unit"), (b, "SGUnit"), (b, "FVUnit")))
            if all(re.fullmatch(pattern, label) and label not in ("ZZZ", "UNK") for label in labels):
                calls[block[0]].append(labels)
    return calls


def verify_movement():
    original = [("F", "F", "A")]
    other = [("F", "X", "X"), ("A", "F", "A"), ("Q", "X", "X")]
    expected = (2, 1, 1, 1, 1)
    if direct_counts(original, other) != expected:
        raise AssertionError("Synthetic disagreement directions")
    renamed = [tuple("NEW" + label for label in row) for row in original + other]
    if direct_counts(renamed[:1], renamed[1:]) != expected:
        raise AssertionError("Synthetic relabeling invariance")


def main():
    parser = argparse.ArgumentParser(description="Check counts by enumerating coda pairs.")
    parser.add_argument("s01", type=Path)
    parser.add_argument("s28v", type=Path)
    parser.add_argument("--as-planned", action="store_true", help="use the original exact-key rule")
    args = parser.parse_args()
    verify_movement()
    p = runpy.run_path(str(Path(__file__).with_name("run.py")))
    history, full = p["inputs"](args.s01, args.s28v)
    groups = p["recording_groups"](full)
    for mode, tolerance, pattern in p["MODES"]:
        comparator = independent_match if args.as_planned else independent_gap_match
        independently_matched = comparator(history, full, p, Fraction(tolerance), pattern)
        calls, _ = p["match"](history, full, tolerance, pattern, args.as_planned)
        if {d: Counter(rows) for d, rows in calls.items()} != {
            d: Counter(rows) for d, rows in independently_matched.items()
        }:
            raise AssertionError(f"{mode}: matched date-label counts differ")
        direct = {}
        for a, b in combinations(sorted(independently_matched), 2):
            if groups[a] != groups[b]:
                tally = direct_counts(independently_matched[a], independently_matched[b])
                if tally[0] >= 20:
                    direct[a, b] = tally
        if direct != p["score"](calls, groups):
            raise AssertionError(f"{mode}: date-pair comparisons differ")
        print(f"{mode}: independently recounted {len(direct)} date pairs")
        if direct:
            total = tuple(map(sum, zip(*direct.values())))
            difference = sum(Fraction(fa + fe - sa - se, n) for n, sa, se, fa, fe in direct.values())
            print(f"Pair counts: {total}. Equal date-pair excess {float(difference / len(direct)):+.6f}")


if __name__ == "__main__":
    main()
