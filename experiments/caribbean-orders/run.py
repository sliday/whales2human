"""Compare recording ranks within visits using the pinned S28V workbook."""
import hashlib
import math
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean

import openpyxl

SHA = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Recheck S28V release")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    source = list(book["FULL"].values)
    assert source[0][:14] == ("coda#", "REC", "SGUnit", "SGUnitNum", "THUnit", "FVUnit",
                              "Year", "Month", "Day", "LocName", "FVgvOLD", "FVgrp",
                              "NumClicks", "TotalDur")
    assert source[0][14:23] == tuple("ICI"+str(n) for n in range(1, 10))
    chosen = [(j, r) for j, r in enumerate(source[1:], 2) if r[6] in (2019, 2020)]
    ids = {r[0]: (r[1], r[11]) for _, r in chosen}
    assert len(ids) == len(chosen) == 6181
    csv = book["csv"].iter_rows(values_only=True, max_col=3)
    assert next(csv) == ("coda#", "recording", "grpvar")
    view = [(i, (f, g)) for i, f, g in csv if i in ids]
    assert len(view) == len(ids) and dict(view) == ids
    book.close()
    labels = defaultdict(set)
    clocks = defaultdict(set)
    locations = defaultdict(set)
    dates = set()
    bad_date, gap_counts, counts = set(), Counter(), Counter()
    pool = []
    for row, r in chosen:
        rec, unit, loc, group, n = r[1], r[5], r[9], r[11], r[12]
        assert rec and loc and unit and group and int(group) == group
        day = date(*r[6:9]).isoformat()
        dates.add(day)
        labels[rec].add((day, unit, group))
        locations[rec].add(loc)
        match = re.search(r"(\d{8})_(\d+)", rec)
        clocks[match.groups()].add(rec)
        if match[1] != day.replace("-", ""):
            bad_date.add(rec)
        if not isinstance(n, (float, int)) or not 3 <= n <= 10 or int(n) != n:
            counts["length"] += 1
            continue
        raw = r[14:14+int(n)-1]
        if not all(isinstance(x, (float, int)) and math.isfinite(x) and x > 0 for x in raw):
            counts["invalid"] += 1
            continue
        gaps = tuple(round(Decimal(str(x))*10000000) for x in raw)
        if min(gaps) <= 0:
            counts["zero"] += 1
            continue
        gap_counts[day, gaps] += 1
        pool.append(((day, loc, int(group)), rec, (day[:4], str(unit)), gaps, row))
    assert all(len(v) == 1 for v in labels.values())
    ambiguous = {r for r, loc in locations.items() if len(loc) > 1}
    repeated = {rec for choices in clocks.values() if len(choices) > 1 for rec in choices}
    print("rows", len(chosen), "recordings", len(labels), "days", len(dates),
          "groups", len({r[11] for _, r in chosen}), "excluded REC by reason",
          len(bad_date), len(ambiguous), len(repeated))
    clean, all_unique = [], []
    for item in pool:
        (day, _, _), rec, _, gaps, _ = item
        if gap_counts[day, gaps] != 1:
            counts["repeated vector"] += 1
            continue
        all_unique.append(item)
        if rec in bad_date:
            counts["REC day"] += 1
        elif rec in ambiguous:
            counts["REC area"] += 1
        elif rec in repeated:
            counts["shared time stem"] += 1
        else:
            clean.append(item)
    print("screened", counts, "retained", len(clean), "clicks", sum(len(i[3])+1 for i in clean),
          "recordings", len({i[1] for i in clean}), "groups", len({i[0] for i in clean}))
    print("dates", " ".join(sorted(dates)))
    return clean, all_unique


def middle_twice(values):
    a = sorted(values)
    return a[len(a)//2] + a[(len(a)-1)//2]


def pattern(gaps, stable):
    # In units of 0.1 microseconds, compare 4*x with 3*(twice median).
    flags = []
    for i, gap in enumerate(gaps):
        central = middle_twice(gaps[:i]+gaps[i+1:])
        if stable:
            lo = 4*(gap-10000) >= 3*(central+20000)
            hi = 4*(gap+10000) >= 3*(central-20000)
            if gap <= 10000 or lo != hi:
                return None
        flags.append(int(4*gap >= 3*central))
    return tuple(flags)


def cells(data, mode, avg, stable, minimum):
    durations = defaultdict(list)
    units = {}
    for group, rec, unit, gaps, _ in data:
        code = () if mode == "count" else pattern(gaps, stable)
        if code is None:
            continue
        label = (len(gaps)+1, code)
        durations[group, rec, label].append(sum(gaps))
        assert units.setdefault(group, unit) == unit
    table = defaultdict(lambda: defaultdict(dict))
    for (g, rec, form), v in durations.items():
        if len(v) >= minimum:
            table[g][rec][form] = Fraction(sum(v), len(v)) if avg else middle_twice(v)
    return table, units, durations


def comparisons(table, mode, verbose):
    results, raw, used = [], Counter(), set()
    considered = 0
    for group, recordings in sorted(table.items()):
        for a, b in combinations(sorted(recordings), 2):
            considered += 1
            left, right = recordings[a], recordings[b]
            labels = sorted(left.keys() & right.keys())
            signs = {k: (left[k] > right[k]) - (left[k] < right[k]) for k in labels}
            k = Counter()
            for x, y in combinations(labels, 2):
                if mode == "guard" and x[0] == y[0]:
                    continue
                val = signs[x]*signs[y]
                k[val] += 1
                used.update((group, rec, form) for rec in (a, b) for form in (x, y))
                if verbose:
                    print("case", group, a, b, x, y, val)
            if k:
                points2 = 2*k[1]+k[0]
                results.append((group, a, b, points2, k.total()))
                raw.update(k)
    print("recording pairs considered", considered, "eligible", len(results),
          "agree", raw[1], "opposite", raw[-1], "tie", raw[0])
    return results, used


def summarize(results, units, extra):
    by_date = defaultdict(list)
    for group, _, _, points, total in results:
        by_date[group[0]].append(Fraction(points, 2*total))
    daily = {day: mean(v) for day, v in sorted(by_date.items())}
    average = mean(daily.values())
    pooled = Fraction(sum(v[-2] for v in results), 2*sum(v[-1] for v in results))
    print("dates", len(daily), "recording pairs", len(results), "comparisons",
          sum(v[-1] for v in results), "date/pair/comparison",
          *(f"{100*float(v):.6f}" for v in
            [average, mean(x for vs in by_date.values() for x in vs), pooled]))
    if len(daily) > 1:
        loo = [(float((len(daily)*average-val)/(len(daily)-1)), date) for date, val in daily.items()]
        print("date omissions", min(loo), max(loo))
    if not extra:
        return
    for d, value in daily.items():
        print("day", d, len(by_date[d]), float(value))
    print("date direction", Counter((v > .5)-(v < .5) for v in daily.values()))
    for year in ("2019", "2020"):
        values = [s for d, s in daily.items() if d.startswith(year)]
        print(year, len(values), float(mean(values)) if values else None)
    omit = []
    for code in sorted({units[g] for g, *_ in results}):
        reduced = defaultdict(list)
        for g, a, b, points, total in results:
            if units[g] != code:
                reduced[g[0]].append(Fraction(points, 2*total))
        if reduced:
            omit.append((float(mean(mean(v) for v in reduced.values())), code))
    if omit:
        print("unit omissions", len(omit), min(omit), max(omit))


def randomize(table, scores):
    # Assign integer weights proportional to 1/(pairs on date * contrasts in pair).
    rng = random.Random(1882)
    groups, offsets, sample = [], {}, []
    for g, records in sorted(table.items()):
        for label in sorted({form for d in records.values() for form in d}):
            start = len(sample)
            for f in sorted(records):
                if label in records[f]:
                    offsets[g, f, label] = len(sample)
                    sample.append(records[f][label])
            groups.append((start, len(sample)))
    freq = Counter(row[0][0] for row in scores)
    mult = math.lcm(*(freq[g[0]]*n for g, _, _, _, n in scores))
    matches, observed = [], 0
    for g, a, b, p2, n in scores:
        shared = sorted(table[g][a].keys() & table[g][b].keys())
        weight = mult//(freq[g[0]]*n)
        matches.append((weight, n, [(offsets[g, a, k], offsets[g, b, k]) for k in shared]))
        observed += weight*p2

    def statistic(y):
        value = 0
        for weight, n, labels in matches:
            # Sum over unordered pairs of signs via half the off-diagonal square.
            s = q = 0
            for i, j in labels:
                diff = (y[i] > y[j]) - (y[i] < y[j])
                s += diff
                q += diff*diff
            value += weight*(n+(s*s-q)//2)
        return value
    assert observed == statistic(sample)
    count = 0
    for _ in range(1999):
        test = []
        for first, end in groups:
            vals = sample[first:end]
            rng.shuffle(vals)
            test.extend(vals)
        count += statistic(test) >= observed
    print("as high", count, "of 1999, plus-one probability", (1+count)/2000)


def main():
    clean, full = load(Path(sys.argv[1]))
    for name, data, avg, stable, minimum in (
            ("primary", clean, False, False, 1),
            ("mean span", clean, True, False, 1),
            ("stable", clean, False, True, 1),
            ("replicated cells", clean, False, False, 2),
            ("literal REC", full, False, False, 1)):
        for mode in ("count", "main", "guard"):
            if stable and mode == "count":
                continue
            print("analysis", name, mode)
            table, units, durations = cells(data, mode, avg, stable, minimum)
            results, used = comparisons(table, mode, "--cases" in sys.argv and name == "primary")
            print("contributing cells", len(used), "singleton", sum(len(durations[k]) == 1 for k in used),
                  "calls", sum(len(durations[k]) for k in used))
            if results:
                summarize(results, units, name == "primary")
                if name == "primary" and mode == "main":
                    randomize(table, results)


if __name__ == "__main__":
    main()
