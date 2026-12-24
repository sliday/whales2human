"""Independently rebuild eligible pairs and exact Brier losses by enumeration."""

import csv
import hashlib
import itertools
import math
import re
import subprocess
import sys
from collections import Counter
from datetime import date
from fractions import Fraction
from pathlib import Path


CATEGORIES = ("1+1+3", "2+3", "5R1", "5R2", "5R3")


def load(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
    )
    with path.open(encoding="utf-8-sig", newline="") as stream:
        data = [row for row in csv.DictReader(stream) if 1 <= int(row["codaNUM2018"]) <= 4930]
    assert sorted(int(row["codaNUM2018"]) for row in data) == list(range(1, 4931))
    five = {}
    for row in data:
        if row["nClicks"] != "5":
            continue
        try:
            raw = [Fraction(row[f"ICI{i}"]) for i in range(1, 5)]
        except ValueError:
            continue
        if all(x > 0 for x in raw):
            five[row["codaNUM2018"]] = tuple(round(x * 10_000_000) for x in raw)
    duplicates = Counter(five.values())
    cells = {}
    for row in data:
        if row["Clan"] != "EC1" or row["Unit"] not in tuple("ADFJNRTUV"):
            continue
        day, month, year = map(int, re.split("[-/]", row["Date"]))
        cell = date(year, month, day), row["Unit"]
        types, short, all_ids = cells.setdefault(cell, ([], set(), set()))
        idn = row["IDN"].strip()
        tokens = {x for x in re.split(r"[^0-9]+", idn) if len(x) == 4 and x != "0000"}
        all_ids.update(tokens)
        if row["nClicks"] != "5":
            continue
        short.update(tokens)
        label = row["CodaType"].strip().upper()
        if idn in tokens and label in CATEGORIES and duplicates[five.get(row["codaNUM2018"])] == 1:
            types.append(label)
    return cells


def exact_brier(target, donor):
    m = len(donor)
    total = Fraction(0)
    for name in CATEGORIES:
        k = donor.count(name)
        y = Fraction(target.count(name), len(target))
        for j in range(max(0, 5 - (m - k)), min(5, k) + 1):
            p = Fraction(j, 5)
            chance = Fraction(math.comb(k, j) * math.comb(m - k, 5 - j), math.comb(m, 5))
            total += chance * (y * (1 - p)**2 + (1 - y) * p**2)
    return total


def pair_up(cells, roster_index, omit_5562):
    cells = {key: data for key, data in cells.items()
             if len(data[0]) >= 5 and (not omit_5562 or "5562" not in data[2])}
    trials = []
    for t in sorted(cells):
        td, tu = t
        best = None
        for own, other in itertools.permutations(cells, 2):
            od, ou = own
            rd, ru = other
            if not (ou == tu != ru and 4 <= (td-od).days <= 1825 and 4 <= (td-rd).days <= 1825):
                continue
            if abs((od-rd).days) > 90 or cells[t][roster_index] & (cells[own][roster_index] | cells[other][roster_index]):
                continue
            order = (-od.toordinal(), abs((od-rd).days), abs(len(cells[own][0])-len(cells[other][0])),
                     -rd.toordinal(), ru)
            if best is None or order < best[0]:
                best = order, own, other
        if best is not None:
            _, own, other = best
            target, own_types, other_types = [cells[k][0] for k in (t, own, other)]
            trials.append((t, own, other, len(target), exact_brier(target, own_types),
                           exact_brier(target, other_types)))
    return trials


def estimates(trials, groups):
    unit_blocks = Counter()
    records_per_block = Counter((t[0][1], groups[t[0][0]]) for t in trials)
    for unit, _ in records_per_block:
        unit_blocks[unit] += 1
    weights = [Fraction(1, len(unit_blocks) * unit_blocks[unit] * records_per_block[unit, groups[day]])
               for (day, unit), *_ in trials]
    if not weights:
        return float("nan"), float("nan"), float("nan")
    assert sum(weights) == 1
    same = sum(w * row[-2] for w, row in zip(weights, trials, strict=True))
    other = sum(w * row[-1] for w, row in zip(weights, trials, strict=True))
    return float(same), float(other), float(other - same)


def check_table(text, trials):
    days = sorted({row[0][0] for row in trials})
    anchors = [i for i, d in enumerate(days) if i == 0 or (d - days[i-1]).days > 3]
    groups = {d: max(i for i in anchors if days[i] <= d) for d in days}
    same, other, gain = estimates(trials, groups)
    donor_dates = Counter(cell[0] for row in trials for cell in row[1:3])
    units = {row[0][1] for row in trials}
    lines = text.splitlines()
    metrics = dict(line.split("=", 1) for line in lines if re.match(r"^\w+=", line))
    for key, expected in {"same": same, "other": other, "gain": gain, "chains": len(anchors),
                          "target_days": len(days), "target_codas": sum(x[3] for x in trials),
                          "donor_days": len(donor_dates), "units": len(units),
                          "max_donor_uses": max(donor_dates.values(), default=0),
                          "targets_also_donors": len(set(days) & donor_dates.keys())}.items():
        assert abs(float(metrics[key]) - expected) < 6e-10, (key, metrics, expected)
    printed = [line.split() for line in lines if re.match(r"^[A-Z]/\d{4}-", line)]
    for line, row in zip(printed, trials, strict=True):
        expected_cells = [f"{unit}/{day}" for day, unit in row[:3]]
        assert line[:3] == expected_cells and int(line[3]) == row[3]
        assert abs(float(line[4]) - float(row[-1] - row[-2])) < 6e-10
    for kind, omitted, keep in (
        ("drop_unit", units, lambda row, x: row[0][1] != x),
        ("drop_day", set(days) | donor_dates.keys(), lambda row, x: all(k[0] != x for k in row[:3])),
    ):
        actual = dict(x.split("=") for x in next(line for line in lines if line.startswith(kind)).split()[1:])
        assert actual.keys() == {str(x) for x in omitted}
        for x in omitted:
            value = estimates([row for row in trials if keep(row, x)], groups)[2]
            printed_value = actual[str(x)]
            if math.isnan(value):
                assert printed_value == "NA"
            else:
                assert abs(float(printed_value) - value) < 6e-10
    print(f"Verified {len(trials)} target unit-days on {len(anchors)} chains at gain {gain:+.9f}")


def main(path):
    cells = load(path)
    output = subprocess.check_output([sys.executable, "-I", "-X", "utf8",
                                      str(Path(__file__).with_name("score.py")), str(path)], text=True)
    for label, column, veto in (("five-click roster", 1, False), ("all-length roster", 2, False),
                                ("without 5562 unit-days", 1, True)):
        portion = output.split("\n" + label + "\n", 1)[1].split("\n\n", 1)[0]
        check_table(portion, pair_up(cells, column, veto))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
