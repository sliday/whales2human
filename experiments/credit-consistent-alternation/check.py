"""Independent CSV join and variable-elimination recount."""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path


def read(path, expected, is_retag):
    assert sha256(path.read_bytes()).hexdigest() == expected
    tags, fields = defaultdict(list), {}
    with path.open(encoding="utf-8", newline="") as handle:
        for i, row in enumerate(csv.DictReader(handle), 2):
            tag = row["Tag"] if is_retag else row["REC"][:6]
            if tag == "sw133b":
                continue
            n = int(row["nClicks"])
            resolution = Decimal("0.000000001")
            start = Decimal(row["TsTo"]).quantize(resolution)
            limit = 40 if is_retag else 3
            gaps = tuple(Decimal(row[f"ICI{k}"] or "0").quantize(resolution)
                         for k in range(1, min(n, limit+1)))
            if is_retag:
                encounter = row["Date"][-4:] + "-" + tag[2:5]
                raw = row["Focal"].strip()
                if raw:
                    try:
                        parsed = Decimal(raw)
                        raw = str(int(parsed)) if parsed in (0, 1) else "?"
                    except InvalidOperation:
                        raw = "?"
                else:
                    raw = "?"
                fields[i] = raw
            else:
                encounter = ""
            tags[(encounter, tag)].append((start, i, n, row["REC"], gaps))
    return {k: sorted(v) for k, v in tags.items()}, fields


def paired_indices(first, second, crosswalk=False):
    by_number = defaultdict(list)
    for j, record in enumerate(second):
        by_number[record[2]].append(j)
    first_partners, second_partners = defaultdict(list), defaultdict(list)
    threshold = Decimal("0.001" if crosswalk else "0.002")
    for i, (start, _, count, _, gaps) in enumerate(first):
        if count < 4 or (not crosswalk and count > 41):
            continue
        for j in by_number[count]:
            other = second[j]
            if crosswalk and abs(start-other[0]) > threshold:
                continue
            if all(min(x, y) > 0 and abs(x-y) <= threshold
                   for x, y in zip(gaps, other[4])):
                first_partners[i].append(j)
                second_partners[j].append(i)
    return {i: js[0] for i, js in first_partners.items()
            if len(js) == len(second_partners[js[0]]) == 1}


def block_starts(series):
    repeated = {a[0] for a, b in zip(series, series[1:]) if a[0] == b[0]}
    for i in range(len(series)-3):
        segment = series[i:i+4]
        times = [r[0] for r in segment]
        names = {r[3] for r in segment}
        if len(names) == 1 and next(iter(names)).strip() and not repeated.intersection(times):
            if all(0 < v-u <= 8 for u, v in zip(times, times[1:])):
                yield i


def select(tags):
    pair_by_day = {}
    for (day, a), x in sorted(tags.items()):
        for (other_day, b), y in sorted(tags.items()):
            if day != other_day or a >= b:
                continue
            initial = paired_indices(x, y)
            joined = {}
            for i, j in initial.items():
                for h, k in initial.items():
                    dx, dy = x[i][0]-x[h][0], y[j][0]-y[k][0]
                    if 0 < dx <= 60 and 0 < dy <= 60 and abs(dx-dy) <= Decimal("0.100"):
                        joined[i] = j
                        break
            right = set(block_starts(y))
            windows = {}
            for i in block_starts(x):
                j = joined.get(i, -1)
                if j in right and all(joined.get(i+k) == j+k for k in range(1, 4)):
                    windows[i] = j
            if windows and (day not in pair_by_day or len(windows) > len(pair_by_day[day][2])):
                pair_by_day[day] = a, b, windows
    return pair_by_day


def code(word):
    a,b,c,d = word
    if "U" in word or a == d:
        return 0
    if b == d and c == a:
        return 1
    if b == a and c == d:
        return -1
    return 0


def solve(domains, factors, direction):
    """Eliminate variables with the smallest current factor neighborhood."""
    factors = list(factors)
    remaining = set(domains)
    while remaining:
        neighborhoods = defaultdict(set)
        for keys, _ in factors:
            for k in keys:
                neighborhoods[k].update(keys)
        v = min(remaining, key=lambda x: (len(neighborhoods[x]), x))
        remaining.remove(v)
        incident = [j for j, (keys, _) in enumerate(factors) if v in keys]
        scope = tuple(sorted(neighborhoods[v] - {v}))
        if not incident:
            continue
        table = {}
        for other in product(*(domains[k] for k in scope)):
            bindings = dict(zip(scope, other))
            totals = []
            for label in domains[v]:
                bindings[v] = label
                totals.append(sum(factors[j][1][tuple(bindings[k] for k in factors[j][0])]
                                  for j in incident))
            table[other] = direction(totals)
        discard = set(incident)
        factors = [f for i, f in enumerate(factors) if i not in discard]
        factors.append((scope, table))
    return sum(table[()] for _, table in factors)


def extrema(windows, x, y, flags, released=None):
    allowed = {"10": "A", "01": "B", "11": "AB"}
    domains = {}
    factors = []
    for i, j in windows.items():
        scope = tuple(range(i, i+4))
        for k, key in enumerate(scope):
            pair = flags[x[key][1]] + flags[y[j+k][1]]
            domains[key] = "ABU" if key == released else allowed.get(pair, "ABU")
        factors.append((scope, {a: code(a) for a in product(*(domains[k] for k in scope))}))
    return (len(windows), solve(domains, factors, min), solve(domains, factors, max),
            sum(len(set(table.values())) > 1 for _, table in factors))


def restrict(windows, x, y, a, b):
    left, right = paired_indices(x, a, True), paired_indices(y, b, True)
    left_starts, right_starts = set(block_starts(a)), set(block_starts(b))
    return {i:j for i,j in windows.items()
            if left.get(i) in left_starts and right.get(j) in right_starts
            and all(left.get(i+k) == left[i]+k and right.get(j+k) == right[j]+k
                    for k in range(1, 4))}


def test():
    domains = {0:"AB", 1:"ABU", 2:"A", 3:"B", 4:"AB"}
    scopes = [(0,1,2,3), (1,2,3,4)]
    factors = [(s, {w:code(w) for w in product(*(domains[i] for i in s))}) for s in scopes]
    reference = [sum(code(tuple(w[k] for k in s)) for s in scopes)
                 for w in product(*domains.values())]
    assert solve(domains, factors, min) == min(reference)
    assert solve(domains, factors, max) == max(reference)
    print("independent self-test passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", nargs="?", type=Path)
    parser.add_argument("dialogues", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    opt = parser.parse_args()
    if opt.self_test:
        test()
        return
    retag, flags = read(opt.retag, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", True)
    original, _ = read(opt.dialogues, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2", False)
    primary, sensitivity, cases = [], [], []
    for day, (a, b, windows) in sorted(select(retag).items()):
        x,y = retag[day,a], retag[day,b]
        main = extrema(windows, x, y, flags)
        sub = extrema(restrict(windows, x, y, original["",a], original["",b]), x, y, flags)
        print(day, "primary", *main, "S01", *sub)
        primary.append(main)
        cases.append((windows, x, y, main))
        if sub[0]:
            sensitivity.append(sub)
    for label, runs in [("primary", primary), ("S01", sensitivity)]:
        print(label, "equal-date exact fractions", *(sum(Fraction(r[k], r[0]) for r in runs)/len(runs)
                                                      for k in (1, 2)))

    lower = sum(Fraction(r[1], r[0]) for r in primary)
    if lower > 0:
        # With zero edits ruled out, any one-event witness proves minimality.
        one_change = False
        for windows, x, y, main in cases:
            fixed = {i+k for i,j in windows.items() for k in range(4)
                     if flags[x[i+k][1]] + flags[y[j+k][1]] in ("01", "10")}
            for key in sorted(fixed):
                relaxed = extrema(windows, x, y, flags, released=key)
                if lower + Fraction(relaxed[1]-main[1], main[0]) <= 0:
                    one_change = True
                    break
            if one_change:
                break
        print("one single-credit change can reverse bound", one_change)


if __name__ == "__main__":
    main()
