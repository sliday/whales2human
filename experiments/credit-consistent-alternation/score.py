"""Exact bounds on four-coda order under consistent caller choices."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path


S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
NS = 1_000_000_000
MS = 1_000_000


@dataclass(frozen=True)
class Mark:
    line: int
    onset: int
    rec: str
    count: int
    gaps: tuple


def ticks(value):
    return round(Decimal(value) * NS)


def source(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected digest for {path.name}")
    with path.open(encoding="utf-8", newline="") as handle:
        return dict(enumerate(csv.DictReader(handle), 2))


def ordinal_day(tag, row):
    return str(date(int(row["Date"][-4:]), 1, 1) + timedelta(days=int(tag[2:5]) - 1))


def records(rows, retag):
    by_tag = defaultdict(list)
    days = {}
    for line, row in rows.items():
        tag = row["Tag"] if retag else row["REC"][:6]
        if tag == "sw133b":
            continue
        count = int(row["nClicks"])
        limit = 40 if retag else 3
        gaps = tuple(ticks(row[f"ICI{i}"] or "0") for i in range(1, min(count, limit + 1)))
        by_tag[tag].append(Mark(line, ticks(row["TsTo"]), row["REC"], count, gaps))
        if retag:
            days[tag] = ordinal_day(tag, row)
    for marks in by_tag.values():
        marks.sort(key=lambda m: (m.onset, m.line))
    return by_tag, days


def unique_links(left, right, matches):
    candidates = [(i, j) for i, a in enumerate(left) for j, b in enumerate(right) if matches(a, b)]
    li = Counter(i for i, _ in candidates)
    rj = Counter(j for _, j in candidates)
    return [(i, j) for i, j in candidates if li[i] == rj[j] == 1]


def equal_gaps(a, b, tolerance):
    return all(x > 0 and y > 0 and abs(x-y) <= tolerance for x, y in zip(a, b))


def full_match(a, b):
    return 4 <= a.count <= 41 and a.count == b.count and equal_gaps(a.gaps, b.gaps, 2*MS)


def same_view(a, b):
    return (a.count == b.count and a.count >= 4 and abs(a.onset - b.onset) <= MS
            and equal_gaps(a.gaps[:3], b.gaps, MS))


def anchor_links(left, right):
    candidates = unique_links(left, right, full_match)
    reference = [(i, j, left[i].onset, right[j].onset) for i, j in candidates]
    return {(i, j) for i, j, x, y in reference if any(
        0 < x - p <= 60*NS and 0 < y - q <= 60*NS and abs((x-p) - (y-q)) <= 100*MS
        for _, _, p, q in reference)}


def tied_marks(marks):
    times = Counter(m.onset for m in marks)
    return {m.line for m in marks if times[m.onset] > 1}


def valid_run(marks, start, ties):
    selected = marks[start:start+4]
    return (len(selected) == 4 and bool(selected[0].rec.strip())
            and all(m.rec == selected[0].rec and m.line not in ties for m in selected)
            and all(0 < b.onset - a.onset <= 8*NS for a, b in zip(selected, selected[1:])))


def find_windows(tags, days):
    selected = {}
    for a, b in combinations(sorted(tags), 2):
        if days[a] != days[b]:
            continue
        left, right = tags[a], tags[b]
        links = anchor_links(left, right)
        ties_left, ties_right = tied_marks(left), tied_marks(right)
        windows = {}
        for i, j in sorted(links):
            if all((i+k, j+k) in links for k in (1, 2, 3)):
                if valid_run(left, i, ties_left) and valid_run(right, j, ties_right):
                    windows[i] = j
        day = days[a]
        if windows and (day not in selected or len(windows) > len(selected[day][2])):
            selected[day] = a, b, windows
    return selected


def credit(value):
    try:
        flag = Decimal(value)
    except InvalidOperation:
        return None
    return int(flag) if flag in (0, 1) else None


def credit_options(left, right):
    return {(1, 0): "A", (0, 1): "B", (1, 1): "AB"}.get((left, right), "ABU")


def window_score(word):
    if word in ("ABAB", "BABA"):
        return 1
    if word in ("AABB", "BBAA"):
        return -1
    return 0


def options_for(windows, left, right, flags):
    return {i+k: credit_options(flags[left[i+k].line], flags[right[j+k].line])
            for i, j in windows.items() for k in range(4)}


def optimize(options, ends, direction=1, allow_edits=False):
    """Retain a witness for the best signed score at each budget and suffix."""
    states = {("", 0): (0, "")}
    for i, choices in sorted(options.items()):
        next_states = {}
        alphabet = "ABU" if allow_edits and len(choices) == 1 else choices
        for (suffix, spent), (total, witness) in states.items():
            for letter in alphabet:
                word = suffix + letter
                cost = spent + (letter not in choices)
                value = total + (direction * window_score(word) if i in ends else 0)
                key, candidate = (word[-3:], cost), (value, witness + letter)
                if key not in next_states or candidate < next_states[key]:
                    next_states[key] = candidate
        states = next_states
    by_budget = {}
    for (_, budget), item in states.items():
        if budget not in by_budget or item < by_budget[budget]:
            by_budget[budget] = item
    return by_budget


def bounds(windows, left, right, flags):
    options = options_for(windows, left, right, flags)
    ends = {i+3 for i in windows}
    least, witness = optimize(options, ends)[0]
    greatest = -optimize(options, ends, direction=-1)[0][0]
    split = [sorted({window_score("".join(word)) for word in product(
                     *(options[i+k] for k in range(4)))}) for i in windows]
    return dict(n=len(windows), variables=sum(len(x) > 1 for x in split),
                uncertain=sum(len(x) > 1 for x in options.values()), marks=len(options),
                lo=least, hi=greatest, loose_lo=sum(x[0] for x in split),
                loose_hi=sum(x[-1] for x in split)), witness


def crosswalk_windows(windows, retag_a, retag_b, original_a, original_b):
    maps = [dict(unique_links(x, y, same_view))
            for x, y in ((retag_a, original_a), (retag_b, original_b))]
    ties = [tied_marks(group) for group in (original_a, original_b)]

    def persists(i, map_by_index, series, tied):
        j = map_by_index.get(i, -1)
        return j >= 0 and all(map_by_index.get(i+k) == j+k for k in (1, 2, 3)) and valid_run(series, j, tied)

    return {i: j for i, j in windows.items()
            if persists(i, maps[0], original_a, ties[0]) and persists(j, maps[1], original_b, ties[1])}


def rates(days, prefix=""):
    return tuple(sum((Fraction(d[prefix+name], d["n"]) for d in days), Fraction(0)) / len(days)
                 for name in ("lo", "hi")) if days else (None, None)


def format_rates(interval):
    return ", ".join(f"{float(x):+.6f}" if x is not None else "NA" for x in interval)


def summarize(label, metric):
    print(label)
    for day, counts in sorted(metric.items()):
        print(day, " ".join(f"{name}={value}" for name, value in counts.items()))
    print("equal-date", format_rates(rates(list(metric.values()))))
    print("independent windows", format_rates(rates(list(metric.values()), "loose_")))
    for omitted in sorted(metric):
        print("omit", omitted, format_rates(rates([v for k, v in metric.items() if k != omitted])))
    if len(metric) < 3 or sum(v["n"] for v in metric.values()) < 30 or not any(v["variables"] for v in metric.values()):
        verdict = "inconclusive: support"
    elif rates(list(metric.values()))[0] <= 0:
        verdict = "not robust: a nonpositive assignment exists"
    elif any(rates([v for k, v in metric.items() if k != omitted])[0] <= 0 for omitted in metric):
        verdict = "not robust to date omission"
    else:
        verdict = "positive for every admissible assignment and date omission"
    print(verdict)
    return verdict


def merge_encounters(days):
    out = defaultdict(Counter)
    for day, counts in days.items():
        group = "2015-03-31/04-01" if day in ("2015-03-31", "2015-04-01") else day
        out[group].update(counts)
    return out


def min_edits(selected, tags, flags):
    pooled = {0: Fraction(0)}
    for a, b, windows in selected.values():
        fit = optimize(options_for(windows, tags[a], tags[b], flags), {i+3 for i in windows},
                       allow_edits=True)
        new = {}
        for used, total in pooled.items():
            for cost, (score, _) in fit.items():
                k, value = used + cost, total + Fraction(score, len(windows))
                if k not in new or value < new[k]:
                    new[k] = value
        pooled = new
    return min((cost for cost, value in pooled.items() if value <= 0), default=None)


def self_test():
    options = {0: "A", 1: "AB", 2: "AB", 3: "B", 4: "A", 6: "ABU",
               7: "B", 8: "AB", 9: "B"}
    ends = {3, 4, 9}
    for relaxed in (False, True):
        reference = {}
        letters = [("ABU" if len(x) == 1 and relaxed else x) for x in options.values()]
        for word in product(*letters):
            assign = dict(zip(options, word))
            budget = sum(assign[i] not in valid for i, valid in options.items())
            val = sum(window_score("".join(assign[k] for k in range(i-3, i+1))) for i in ends)
            reference[budget] = min(reference.get(budget, val), val)
        assert {k: q[0] for k, q in optimize(options, ends, allow_edits=relaxed).items()} == reference
    print("self-test passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path, nargs="?")
    parser.add_argument("dialogues", type=Path, nargs="?")
    parser.add_argument("--private-witness", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    retag, s01 = source(args.retag, S19A), source(args.dialogues, S01)
    tags, days = records(retag, True)
    original, _ = records(s01, False)
    selected = find_windows(tags, days)
    flags = {line: credit(row["Focal"]) for line, row in retag.items()}
    primary, sensitivity, witnesses = {}, {}, {}
    for day, (a, b, windows) in sorted(selected.items()):
        left, right = tags[a], tags[b]
        primary[day], witness = bounds(windows, left, right, flags)
        linked = crosswalk_windows(windows, left, right, original[a], original[b])
        if linked:
            sensitivity[day], _ = bounds(linked, left, right, flags)
        key_to_other = {i+k: j+k for i, j in windows.items() for k in range(4)}
        assignment = dict(zip(sorted(key_to_other), witness))
        witnesses[day] = {"links": [(left[i].line, right[j].line, assignment[i])
                                      for i, j in sorted(key_to_other.items())],
                          "nonalternating_windows": [(left[i].line, right[j].line,
                              "".join(assignment[k] for k in range(i, i+4)))
                              for i, j in windows.items() if
                              window_score("".join(assignment[k] for k in range(i, i+4))) <= 0]}
    summarize("primary", primary)
    summarize("S01 crosswalk sensitivity", sensitivity)
    for label, metric in (("primary", primary), ("S01", sensitivity)):
        groups = merge_encounters(metric)
        print("equal-encounter", label, len(groups), format_rates(rates(list(groups.values()))))
        for omitted in sorted(groups):
            print("omit encounter", label, omitted, format_rates(rates(
                [v for k, v in groups.items() if k != omitted])))
    lo, _ = rates(list(primary.values()))
    if lo is not None and lo > 0:
        print("minimum single-credit changes", min_edits(selected, tags, flags))
    if args.private_witness:
        args.private_witness.write_text(json.dumps(witnesses, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
