#!/usr/bin/env python3
"""Independent recount of T-2076 with a second permutation stream."""
import argparse
import csv
import datetime
from fractions import Fraction
import hashlib
import math
import random
import statistics
from pathlib import Path
from collections import Counter, defaultdict


def parse_day(text):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.datetime.strptime(text.strip(), fmt).date().isoformat()
        except ValueError:
            continue
    raise AssertionError(f"bad date: {text!r}")


def read_calls(filename):
    expected = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
    if hashlib.sha256(Path(filename).read_bytes()).hexdigest() != expected:
        raise SystemExit("unexpected S01 SHA-256")
    calls, identifiers = [], set()
    with open(filename, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["Clan"].strip() != "EC1" or row["nClicks"].strip() != "5":
                continue
            u, t, ident = row["Unit"].strip(), row["CodaType"].strip(), row["codaNUM2018"].strip()
            if len(u) != 1 or not t or "NOISE" in t.upper():
                continue
            try:
                v = [float(row["ICI"+str(i)]) for i in range(1, 5)]
                day = parse_day(row["Date"])
            except (ValueError, KeyError):
                continue
            if not all(math.isfinite(x) and x > 0 for x in v):
                continue
            if ident in identifiers:
                continue
            identifiers.add(ident)
            gaps = tuple(Fraction(row["ICI" + str(i)]) for i in range(1, 5))
            calls.append([day, u, t, [math.log(x) for x in v], ident, gaps])
    return calls


def average_ranks(values):
    indexed = sorted(enumerate(values), key=lambda q: q[1])
    ranks = [0.0] * len(values)
    start = 0
    while start < len(indexed):
        end = start
        while end + 1 < len(indexed) and indexed[end+1][1] == indexed[start][1]:
            end += 1
        r = (start + 1 + end + 1) / 2
        for k in range(start, end+1):
            ranks[indexed[k][0]] = r
        start = end + 1
    return ranks


def spearman(x, y):
    a, b = average_ranks(x), average_ranks(y)
    ax, by = sum(a)/len(a), sum(b)/len(b)
    xy = sum((i-ax)*(j-by) for i, j in zip(a, b))
    xx = sum((i-ax)**2 for i in a)
    yy = sum((j-by)**2 for j in b)
    return xy / math.sqrt(xx*yy)


def rho_for(calls, units, scales):
    catalog = {u: set() for u in units}
    dimensions = {u: [[] for _ in range(4)] for u in units}
    for row in calls:
        unit, label, vec = row[1:4]
        catalog[unit].add(label)
        for j, value in enumerate(vec):
            dimensions[unit][j].append(value)
    medians = {u: [statistics.median(dimensions[u][j]) for j in range(4)] for u in units}
    x, y = [], []
    for i, u in enumerate(units):
        for v in units[i+1:]:
            x.append(len(catalog[u] & catalog[v]) / len(catalog[u] | catalog[v]))
            y.append(-math.sqrt(sum(((medians[u][j]-medians[v][j])/scales[j])**2 for j in range(4))))
    return spearman(x, y)


def evaluate(calls):
    units = sorted({r[1] for r in calls})
    by_day = defaultdict(list)
    for i, row in enumerate(calls):
        by_day[row[0]].append(i)
    scales = []
    for j in range(4):
        vals = [r[3][j] for r in calls]
        q1, _, q3 = statistics.quantiles(vals, n=4, method="inclusive")
        span = q3 - q1
        if not span:
            span = statistics.pstdev(vals)
        if not span:
            raise AssertionError("zero spread")
        scales.append(span)
    observed = rho_for(calls, units, scales)
    mix = [ix for ix in by_day.values() if len({calls[i][1] for i in ix}) > 1]
    rng = random.Random(91092)
    exceed = 0
    for _ in range(9999):
        shuffled_calls = [r[:] for r in calls]
        for ix in mix:
            old = [calls[i][1] for i in ix]
            new = old[:]
            while new == old:
                rng.shuffle(new)
            for i, unit in zip(ix, new):
                shuffled_calls[i][1] = unit
        exceed += rho_for(shuffled_calls, units, scales) >= observed
    print(f"independent rows={len(calls)} units={len(units)} dates={len(by_day)} mixed_dates={len(mix)} pairs={len(units)*(len(units)-1)//2}")
    print(f"independent movable_rows={sum(map(len, mix))}")
    print(f"independent rho={observed:.8f} p_one_sided={(1+exceed)/10000:.6f} null_ge={exceed}/9999")
    checks = []
    for unit in units:
        remaining = [r for r in calls if r[1] != unit]
        r = rho_for(remaining, [u for u in units if u != unit], scales)
        checks.append(f"{unit}:{r:.6f}")
    print("independent leave_one_unit_rho=" + ", ".join(checks))


def review(calls):
    dates = defaultdict(list)
    for i, row in enumerate(calls):
        dates[row[0]].append(i)
    used_later = {"2015-04-01", "2015-04-07", "2015-04-10", "2016-04-24", "2016-05-12", "2016-05-13"}
    counts = Counter()
    excluded = set()
    example = False
    bound = Fraction(1, 500)
    for day, members in dates.items():
        ordered = sorted(members, key=lambda i: calls[i][5][0])
        for j, left in enumerate(ordered):
            a = calls[left]
            for right in ordered[j + 1:]:
                b = calls[right]
                if b[5][0] - a[5][0] > bound:
                    break
                if a[1] == b[1] or max(abs(x - y) for x, y in zip(a[5][1:], b[5][1:])) > bound:
                    continue
                counts[day] += 1
                excluded.add(left)
                excluded.add(right)
                example |= {a[4], b[4]} == {"6969", "7268"}
    print("independent candidate_pairs", sorted(counts.items()), "removed", len(excluded),
          "example_6969_7268", example)
    years = Counter(row[0][:4] for row in calls)
    print("independent years", min(years), max(years),
          "rows_2014_to_2016", sum(years[y] for y in ("2014", "2015", "2016")))
    print("independent later date rows", [(d, len(dates[d])) for d in sorted(used_later)])
    print("independent original movable on candidate-copy dates", sum(len(dates[d]) for d in counts))
    print("independent exclude_candidate_copies")
    evaluate([row for i, row in enumerate(calls) if i not in excluded])
    print("independent exclude_six_reused_dates")
    evaluate([row for row in calls if row[0] not in used_later])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--review", action="store_true")
    args = parser.parse_args()
    calls = read_calls(args.input)
    if args.review:
        review(calls)
    else:
        evaluate(calls)


if __name__ == "__main__":
    main()
