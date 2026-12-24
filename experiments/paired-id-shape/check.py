"""Independent XML, exact normalized-distance and date-permutation recount."""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import log
from pathlib import Path
from statistics import median
from xml.etree import ElementTree
from zipfile import ZipFile


PINS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
)
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
TOLERANCE = Decimal("0.00101")
TIE = Fraction(1, 10 ** 12)
UNITS = ("F", "J", "U")


def workbook(path):
    with ZipFile(path) as archive:
        shared = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
        strings = ["".join(tag.text or "" for tag in item.iter(NS + "t")) for item in shared]
        root = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        sheet = next(item for item in root.iter(NS + "sheet") if item.attrib["name"] == "FULL")
        rid = next(v for k, v in sheet.attrib.items() if k.endswith("}id"))
        relationships = ElementTree.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        target = next(item.attrib["Target"] for item in relationships if item.attrib["Id"] == rid)
        target = target[1:] if target.startswith("/") else "xl/" + target
        keys = None
        for _, node in ElementTree.iterparse(archive.open(target), events=("end",)):
            if node.tag != NS + "row":
                continue
            fields = {}
            for cell in node:
                value = cell.findtext(NS + "v")
                if value is not None:
                    if cell.get("t") == "s":
                        value = strings[int(value)]
                elif cell.get("t") == "inlineStr":
                    value = "".join(tag.text or "" for tag in cell.iter(NS + "t"))
                if value is not None:
                    column = cell.attrib["r"].rstrip("0123456789")
                    fields[column] = value.strip()
            if keys is None:
                keys = fields
            else:
                yield {key: fields.get(col, "") for col, key in keys.items()}
            node.clear()


def archive_days(rows, xlsx):
    days = defaultdict(dict)
    counts = Counter()
    for row in rows:
        counts["rows"] += 1
        try:
            if xlsx:
                y, m, d = [int(row[key]) for key in ("Year", "Month", "Day")]
            else:
                d, m, y = map(int, row["Date"].replace("-", "/").split("/"))
            day = date(y, m, d)
        except (ValueError, TypeError):
            counts["invalid_date"] += 1
            continue
        if y not in range(2005, 2011):
            counts["outside_years"] += 1
            continue
        if row["NumClicks" if xlsx else "nClicks"].strip() != "5":
            counts["other_count"] += 1
            continue
        try:
            gaps = tuple(Decimal(row[f"ICI{k}"]) for k in (1, 2, 3, 4))
        except InvalidOperation:
            counts["invalid_gaps"] += 1
            continue
        if any(not gap.is_finite() or gap <= 0 for gap in gaps):
            counts["invalid_gaps"] += 1
            continue
        if gaps in days[day]:
            counts["repeated_vectors"] += 1 + (days[day][gaps] is not None)
            days[day][gaps] = None
        else:
            fields = ("SGUnit", "REC") if xlsx else ("Unit", "CodaType", "IDN")
            days[day][gaps] = tuple(row[field].strip() for field in fields)
    unique = {day: {g: labels for g, labels in rows.items() if labels is not None}
              for day, rows in days.items()}
    counts["eligible_vectors"] = sum(map(len, unique.values()))
    return unique, counts


def matched_panels(s01, s28v):
    labeled = []
    units_of_code = defaultdict(set)
    counts = Counter(cross_unit_code=0)
    for day, marks in s01.items():
        target = s28v.get(day, {})
        # Index by a millisecond-like interval bin, then check every true neighbor.
        buckets = defaultdict(list)
        for vector in target:
            buckets[int(vector[0] // TOLERANCE)].append(vector)
        links = []
        for g in marks:
            k = int(g[0] // TOLERANCE)
            for neighboring in (k - 1, k, k + 1):
                for h in buckets.get(neighboring, ()):
                    if max(map(abs, (a - b for a, b in zip(g, h)))) <= TOLERANCE:
                        links.append((g, h))
        left_counts = Counter(g for g, _ in links)
        right_counts = Counter(h for _, h in links)
        counts["unmatched"] += len(marks) - len(left_counts)
        accepted = [(g, h) for g, h in links if left_counts[g] == right_counts[h] == 1]
        counts["ambiguous"] += len(left_counts) - len(accepted)
        counts["reciprocal"] += len(accepted)
        for g, h in accepted:
            unit, form, code = marks[g]
            xunit, rec = target[h]
            if not rec or unit not in UNITS or unit != xunit:
                counts["rec_or_unit"] += 1
                continue
            if len(code) != 4 or set(code) - set("0123456789") or code == "0000":
                counts["code"] += 1
                continue
            if not form or "NOISE" in form.upper():
                counts["form"] += 1
                continue
            labeled.append((unit, form, day, rec, code, g))
            units_of_code[code].add(unit)

    calls = defaultdict(lambda: defaultdict(list))
    for unit, form, day, rec, code, g in labeled:
        if len(units_of_code[code]) == 1:
            calls[unit, form, day, rec][code].append(g)
            counts["eligible_labels"] += 1
        else:
            counts["cross_unit_code"] += 1

    # Sorting the full set of candidate excerpts gives the winner without in-place updates.
    groups = defaultdict(list)
    for (unit, form, day, rec), marks in calls.items():
        for a, b in combinations(sorted(marks), 2):
            sizes = len(marks[a]), len(marks[b])
            if min(sizes) >= 2:
                groups[unit, form, a, b, day].append(
                    (-min(sizes), -sum(sizes), rec, marks[a], marks[b])
                )
    options = defaultdict(dict)
    for (unit, form, a, b, day), excerpts in groups.items():
        options[unit, form, a, b][day] = min(excerpts)
    ordered = sorted(options, key=lambda k: (k[0], -len(options[k]), *k[1:]))
    winners = {}
    for key in ordered:
        unit, form = key[:2]
        winners.setdefault(unit, (form, {day: panel[-2:] for day, panel in options[key].items()}))
    return winners, counts


def normalized(marks, rounded=False):
    sums = [Fraction(0)] * 4
    for gaps in marks:
        if rounded:
            gaps = [Fraction(max(1, round(Fraction(gap) * 1000)), 1000) for gap in gaps]
        else:
            gaps = list(map(Fraction, gaps))
        total = sum(gaps)
        for i, gap in enumerate(gaps):
            sums[i] += gap / total
    return [x / len(marks) for x in sums]


def vote(donors, targets, shape, rounded=False):
    if shape:
        a, b, c, d = [normalized(rows, rounded) for rows in donors + targets]
        # The crossed-minus-genuine contrast summed by coordinate.
        difference = sum(abs(w - z) + abs(x - y) - abs(w - y) - abs(x - z)
                         for w, x, y, z in zip(a, b, c, d)) / 2
    else:
        a, b, c, d = [median([log(sum(gaps)) for gaps in rows]) for rows in donors + targets]
        difference = abs(a - d) + abs(b - c) - abs(a - c) - abs(b - d)
    return 1 if abs(difference) <= TIE else 2 if difference > 0 else 0


def recount(panels):
    votes = {unit: {
        (d1, d2): (vote(days[d1], days[d2], True), vote(days[d1], days[d2], True, True),
                   vote(days[d1], days[d2], False))
        for d1, d2 in combinations(sorted(days), 2)
    } for unit, (_, days) in panels.items()}

    def weighted(which=0, stop_date=None, stop_unit=None):
        totals = []
        for unit, pairs in votes.items():
            if unit != stop_unit:
                keep = [mark[which] for days, mark in pairs.items() if stop_date not in days]
                totals.append(Fraction(sum(keep), 2 * len(keep)))
        return sum(totals) / len(totals)

    normal = weighted()
    # The total vote under a binary relabeling changes only on crossed-date edges.
    all_days = sorted(set().union(*(days for _, days in panels.values())))
    bit = {day: 1 << i for i, day in enumerate(all_days)}
    edges = [
        (bit[d1], bit[d2], Fraction(1 - outcomes[0], len(votes) * len(pairs)))
        for pairs in votes.values() for (d1, d2), outcomes in pairs.items()
    ]
    total = 1 << len(bit)
    tail_count = sum(sum(delta for a, b, delta in edges if bool(mask & a) != bool(mask & b)) >= 0
                     for mask in range(total))
    omit_dates = {day: weighted(stop_date=day) for day in all_days}
    omit_units = {unit: weighted(stop_unit=unit) for unit in votes}
    influence = max(abs(x - normal) for x in omit_dates.values())
    gate = (normal >= Fraction(65, 100) and tail_count * 20 <= total
            and min(omit_dates.values()) > Fraction(1, 2)
            and min(omit_units.values()) > Fraction(1, 2))
    return {
        "verdict": "pass" if gate else "fail",
        "date_pairs": len(edges),
        "shape": str(normal),
        "crossed_shape": str(1 - normal),
        "rounded_shape": str(weighted(1)),
        "span": str(weighted(2)),
        "tail": [tail_count, total],
        "leave_date": [str(min(omit_dates.values())), str(max(omit_dates.values()))],
        "largest_date_influence": [day.isoformat() for day, val in omit_dates.items()
                                   if abs(val - normal) == influence],
        "leave_unit": {unit: str(val) for unit, val in omit_units.items()},
        "pairs": [[unit, a.isoformat(), b.isoformat(), *v]
                  for unit, pairs in votes.items() for (a, b), v in pairs.items()],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s28v", type=Path)
    parser.add_argument("--coverage-only", action="store_true")
    args = parser.parse_args()
    for path, expected in zip((args.s01, args.s28v), PINS):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise SystemExit(f"Unexpected input version: {path.name}")
    with args.s01.open(encoding="utf-8-sig", newline="") as file:
        s01, counts_a = archive_days(csv.DictReader(file), False)
    s28v, counts_b = archive_days(workbook(args.s28v), True)
    panels, counts_matched = matched_panels(s01, s28v)
    output = {
        "attrition": {"S01": counts_a, "S28V": counts_b, "crosswalk": counts_matched},
        "panels": {
            unit: {"type": form, "dates": len(days),
                   "codas": sum(len(aa) + len(bb) for aa, bb in days.values())}
            for unit, (form, days) in panels.items()
        },
        "coverage": all(unit in panels and len(panels[unit][1]) >= 3 for unit in UNITS),
    }
    if output["coverage"] and not args.coverage_only:
        output.update(recount(panels))
    print(json.dumps(output, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
