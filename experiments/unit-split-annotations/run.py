#!/usr/bin/env python3
import argparse
from bisect import bisect_left, bisect_right
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import combinations
from math import sqrt
from pathlib import Path
import re
from statistics import fmean
from xml.etree import ElementTree as ET
from zipfile import ZipFile


S01_HASH = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
S28V_HASH = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
LABELS = ("Unit", "SGUnit", "FVUnit")
UNIT = r"[A-Z]+[0-9]*"
COMPOUND_UNIT = UNIT + r"(?:[-/](?:[A-Z]+[0-9]*|[0-9]+))*"
MODES = (
    ("primary", Decimal("0.00101"), UNIT),
    ("literal compounds", Decimal("0.00101"), COMPOUND_UNIT),
    ("0.10 ms tolerance", Decimal("0.00010"), UNIT),
)


def inputs(csv_path, workbook_path):
    for path, expected in ((csv_path, S01_HASH), (workbook_path, S28V_HASH)):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected release: {path.name}")
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        history = list(csv.DictReader(stream))
    return history, list(full_rows(workbook_path))


def full_rows(path):
    # The verified workbook maps FULL via rId2 to sheet2.xml.
    with ZipFile(path) as archive:
        strings = ET.fromstring(archive.read("xl/sharedStrings.xml"))
        shared = ["".join(t.text or "" for t in item.findall(".//{*}t")) for item in strings]
        with archive.open("xl/worksheets/sheet2.xml") as sheet:
            columns = None
            for _, element in ET.iterparse(sheet, events=("end",)):
                if not element.tag.endswith("}row"):
                    continue
                values = {}
                for cell in element:
                    value = cell.find("{*}v")
                    if value is None or value.text is None:
                        continue
                    col = cell.attrib["r"].rstrip("0123456789")
                    values[col] = shared[int(value.text)] if cell.get("t") == "s" else value.text
                if columns is None:
                    columns = values
                    if list(columns.values())[:14] != [
                        "coda#", "REC", "SGUnit", "SGUnitNum", "THUnit", "FVUnit",
                        "Year", "Month", "Day", "LocName", "FVgvOLD", "FVgrp",
                        "NumClicks", "TotalDur",
                    ]:
                        raise ValueError("Unexpected FULL header")
                else:
                    yield {columns[col]: value for col, value in values.items() if col in columns}
                element.clear()


def number(value):
    try:
        value = Decimal(value.strip())
        return value if value.is_finite() else None
    except InvalidOperation:
        return None


def integer(value):
    value = number(value)
    return int(value) if value is not None and value == value.to_integral_value() else None


def positive_key(value):
    key = integer(value)
    return key if key is not None and key > 0 else None


def parse_date(parts):
    try:
        return date(*parts)
    except (ValueError, TypeError):
        return None


def s01_date(row):
    parts = re.split(r"[-/]", row["Date"].strip())
    return parse_date([integer(part) for part in reversed(parts)])


def workbook_date(row):
    return parse_date([integer(row.get(field, "")) for field in ("Year", "Month", "Day")])


def in_scope(day):
    return day is not None and 2005 <= day.year <= 2016


def recording_groups(full):
    by_recording = defaultdict(set)
    for row in full:
        day = workbook_date(row)
        rec = row.get("REC", "").strip()
        if in_scope(day) and rec:
            by_recording[rec].add(day)
    group = {}

    def root(day):
        while group[day] != day:
            day = group[day]
        return day

    for days in by_recording.values():
        for day in days:
            group.setdefault(day, day)
        roots = {root(day) for day in days}
        first = min(roots)
        for day in roots:
            group[day] = first
    return {day: root(day) for day in group}


def by_key(rows, field):
    indexed = defaultdict(list)
    for row in rows:
        key = positive_key(row.get(field, ""))
        if key is not None:
            indexed[key].append(row)
    return indexed


def gaps(row, count):
    values = tuple(number(row.get(f"ICI{i}", "")) for i in range(1, count))
    return values if all(value is not None and value > 0 for value in values) else ()


def valid_label(label, pattern):
    return label not in {"UNK", "ZZZ"} and re.fullmatch(pattern, label) is not None


def eligible_rows(rows, key_field, date_of, click_field):
    counts = Counter(positive_key(row.get(key_field, "")) for row in rows)
    for row in rows:
        day = date_of(row)
        key = positive_key(row.get(key_field, ""))
        count = integer(row.get(click_field, ""))
        vector = gaps(row, count) if count in range(5, 11) else ()
        if not in_scope(day):
            issue = "date outside scope"
        elif key is None or counts[key] != 1:
            issue = "invalid or duplicate key"
        elif count not in range(5, 11):
            issue = "count ineligible"
        elif not vector:
            issue = "gap screen failed"
        else:
            issue = ""
        yield row, day, count, vector, issue


def reciprocal_matches(history, full, tolerance, audit):
    candidate_blocks = defaultdict(list)
    for row, day, count, vector, issue in eligible_rows(full, "coda#", workbook_date, "NumClicks"):
        if not issue:
            candidate_blocks[day, count].append((vector[0], vector, row))
    first_gaps = {}
    for block, rows in candidate_blocks.items():
        rows.sort(key=lambda item: item[0])
        first_gaps[block] = [item[0] for item in rows]

    reverse_counts = Counter()
    singles = []
    for row, day, count, vector, issue in eligible_rows(history, "codaNUM2018", s01_date, "nClicks"):
        status = audit[day.isoformat() if day else "invalid date"]
        if issue:
            status[issue] += 1
            continue
        block = day, count
        starts = first_gaps.get(block, [])
        lo = bisect_left(starts, vector[0] - tolerance)
        hi = bisect_right(starts, vector[0] + tolerance)
        candidates = []
        for j in range(lo, hi):
            _, proposed, other = candidate_blocks[block][j]
            if all(abs(a - b) <= tolerance for a, b in zip(vector, proposed)):
                reverse_counts[block, j] += 1
                candidates.append((j, other))
        if len(candidates) == 1:
            j, other = candidates[0]
            singles.append((row, day, other, (block, j)))
        else:
            status["several FULL candidates" if candidates else "no FULL candidate"] += 1
    for row, day, other, index in singles:
        if reverse_counts[index] == 1:
            yield row, day, other
        else:
            audit[day.isoformat()]["nonunique reverse match"] += 1


def key_matches(history, full, tolerance, audit):
    old, current = by_key(history, "codaNUM2018"), by_key(full, "coda#")
    for row in history:
        day = s01_date(row)
        status = audit[day.isoformat() if day else "invalid date"]
        key = positive_key(row["codaNUM2018"])
        if not in_scope(day):
            status["S01 date outside scope"] += 1
            continue
        if key is None or key not in current:
            status["FULL key absent or invalid"] += 1
            continue
        if len(old[key]) != 1 or len(current[key]) != 1:
            status["duplicate key"] += 1
            continue
        other, = current[key]
        if day != workbook_date(other):
            status["date disagreement"] += 1
            continue
        count = integer(row["nClicks"])
        if count not in range(5, 11) or count != integer(other.get("NumClicks", "")):
            status["count ineligible or discordant"] += 1
            continue
        a, b = gaps(row, count), gaps(other, count)
        if not a or not b or max(abs(x - y) for x, y in zip(a, b)) > tolerance:
            status["gap screen failed"] += 1
            continue
        yield row, day, other


def match(history, full, tolerance, pattern, as_planned=False):
    by_day = defaultdict(list)
    audit = defaultdict(Counter)
    pair_source = key_matches if as_planned else reciprocal_matches
    for row, day, other in pair_source(history, full, tolerance, audit):
        status = audit[day.isoformat()]
        if not other.get("REC", "").strip():
            status["missing recording"] += 1
            continue
        status["verified match"] += 1
        labels = tuple(value.strip().upper() for value in (
            row["Unit"], other.get("SGUnit", ""), other.get("FVUnit", ""),
        ))
        invalid = [field for field, label in zip(LABELS, labels) if not valid_label(label, pattern)]
        if invalid:
            status["ineligible unit"] += 1
            status.update(f"ineligible {field}" for field in invalid)
            continue
        status["complete units"] += 1
        by_day[day].append(labels)
    return by_day, audit


def count_pairs(left, right):
    support = sg_admit = sg_exclude = fv_admit = fv_exclude = 0
    for a, n in Counter(left).items():
        for b, m in Counter(right).items():
            same, sg_same, fv_same = (x == y for x, y in zip(a, b))
            weight = n * m
            support += weight * (same or sg_same or fv_same)
            sg_admit += weight * (same and not sg_same)
            sg_exclude += weight * (sg_same and not same)
            fv_admit += weight * (same and not fv_same)
            fv_exclude += weight * (fv_same and not same)
    return support, sg_admit, sg_exclude, fv_admit, fv_exclude


def score(by_day, groups, count=count_pairs):
    scores = {}
    for left, right in combinations(sorted(by_day), 2):
        if groups[left] == groups[right]:
            continue
        tally = count(by_day[left], by_day[right])
        if tally[0] >= 20:
            scores[left, right] = tally
    return scores


def report(scores, groups, details):
    n = len(scores)
    if not n:
        print("No eligible date pairs. Abstain.")
        return
    days = {day for pair in scores for day in pair}
    active_groups = {groups[day] for day in days}
    totals = tuple(map(sum, zip(*scores.values())))
    print(f"Dates {len(days)}, recording groups {len(active_groups)}, date pairs {n}")
    print("Pair counts (support, SG admit, SG exclude, FV admit, FV exclude):", *totals)
    sg = fmean((t[1] + t[2]) / t[0] for t in scores.values())
    fv = fmean((t[3] + t[4]) / t[0] for t in scores.values())
    deltas = {pair: (t[3] + t[4] - t[1] - t[2]) / t[0] for pair, t in scores.items()}
    delta = fmean(deltas.values())
    print(f"Equal date-pair disagreement: SG {sg:.6f}, FV {fv:.6f}, excess {delta:+.6f}")
    directions = tuple(fmean(t[i] / t[0] for t in scores.values()) for i in range(1, 5))
    print("Equal date-pair rates by direction:", *(f"{rate:.6f}" for rate in directions))
    print("Discordant date pairs:", sum(any(t[1:]) for t in scores.values()))
    if details:
        for (left, right), tally in scores.items():
            if any(tally[1:]):
                print("discordance", left, right, *tally)
    leave = {}
    for group in sorted(active_groups):
        kept = [effect for pair, effect in deltas.items() if all(groups[d] != group for d in pair)]
        if kept:
            leave[group] = fmean(kept)
    if len(leave) < len(active_groups) or len(days) < 10 or len(active_groups) < 10:
        print("Insufficient support. Abstain.")
        return
    mean_leave = fmean(leave.values())
    se = sqrt((len(leave) - 1) / len(leave) * sum((v - mean_leave)**2 for v in leave.values()))
    low, high = delta - 1.96 * se, delta + 1.96 * se
    worst = max(leave, key=lambda group: abs(leave[group] - delta))
    print(f"Descriptive 95% interval [{low:+.6f}, {high:+.6f}]")
    print(f"Delete-group range [{min(leave.values()):+.6f}, {max(leave.values()):+.6f}]")
    print(f"Largest influence: {worst}, excess without group {leave[worst]:+.6f}")
    if low > 0.10 and min(leave.values()) > 0.10:
        print("Material excess.")
    elif high < 0.10:
        print("Material excess ruled out on this sample.")
    else:
        print("Material excess unresolved.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s28v", type=Path)
    parser.add_argument("--details", action="store_true", help="list date coverage and discordant pairs")
    parser.add_argument("--as-planned", action="store_true", help="use the original exact-key rule")
    args = parser.parse_args()
    history, full = inputs(args.s01, args.s28v)
    groups = recording_groups(full)
    print(f"Version checks passed: {len(history)} S01 and {len(full)} FULL rows")
    for mode, tolerance, pattern in MODES:
        print(mode)
        calls, audit = match(history, full, tolerance, pattern, args.as_planned)
        total = Counter()
        for day in sorted(audit):
            total.update(audit[day])
            if args.details:
                print("coverage", day, dict(sorted(audit[day].items())))
        print("Join and unit screen:", dict(sorted(total.items())))
        report(score(calls, groups), groups, args.details)


if __name__ == "__main__":
    main()
