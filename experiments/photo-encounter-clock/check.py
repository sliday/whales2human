"""Independently recount pair corroboration by sweeping a two-hour window."""

from collections import Counter, defaultdict, deque
from csv import DictReader
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from json import dumps
from math import comb
from pathlib import Path
from random import Random
import re
from statistics import mean
import sys
from xml.dom import minidom
from zipfile import ZipFile


def load(workbook):
    """Decode the four relevant columns without using the scorer's parser."""
    with ZipFile(workbook) as archive:
        string_xml = minidom.parseString(archive.read("xl/sharedStrings.xml"))
        strings = [
            "".join(text.firstChild.data for text in node.getElementsByTagName("t") if text.firstChild)
            for node in string_xml.getElementsByTagName("si")
        ]
        photo_xml = minidom.parseString(archive.read("xl/worksheets/sheet1.xml"))
    days = defaultdict(set)
    for row in photo_xml.getElementsByTagName("row")[1:]:
        fields = {}
        for cell in row.getElementsByTagName("c"):
            values = cell.getElementsByTagName("v")
            if not values:
                continue
            column = re.match(r"[A-Z]+", cell.getAttribute("r"))[0]
            if column not in "A B S U".split():
                continue
            value = values[0].firstChild.data if values[0].firstChild else ""
            if value and cell.getAttribute("t") == "s":
                value = strings[int(value)]
            fields[column] = value.strip()
        if not all(re.fullmatch(r"[0-9]+", fields.get(key, "")) for key in ("B", "U")):
            continue
        encounter, identity = int(fields["B"]), int(fields["U"])
        if not encounter or not identity:
            continue
        try:
            serial, second = divmod(int(Fraction(fields["A"]) * 86400 + Fraction(1, 2)), 86400)
            if serial >= 61 and Fraction(fields["S"]) == serial:
                days[serial].add((encounter, identity, second))
        except (KeyError, ValueError):
            continue
    return days


def within_window(observations):
    """Return pairs seen in the preceding two hours of any photo event."""
    active = Counter()
    earlier = deque()
    seen = set()
    for second, identity in sorted(observations):
        while earlier and second - earlier[0][0] > 7200:
            _, outside = earlier.popleft()
            active[outside] -= 1
            if active[outside] == 0:
                del active[outside]
        for neighbor in active.keys() - {identity}:
            seen.add(tuple(sorted((identity, neighbor))))
        earlier.append((second, identity))
        active[identity] += 1
    return seen


def pair_counts(events):
    across = within_window((second, identity) for _, identity, second in events)
    within = set()
    for _, group in groupby(sorted(events), key=lambda row: row[0]):
        within.update(within_window((second, identity) for _, identity, second in group))
    if not within <= across:
        raise ValueError("encounter counts are not a subset of clock counts")
    return len(across), len(within)


def percentiles(values):
    ordered = sorted(values)
    return [ordered[i] * (1 - offset) + ordered[i + 1] * offset for i, offset in
            ((249, .975), (9749, .025))]


def recount(workbook, codas):
    all_days = load(workbook)
    with Path(codas).open(encoding="utf-8-sig", newline="") as stream:
        dates = set()
        for row in DictReader(stream):
            d, m, y = map(int, re.split("[-/]", row["Date"]))
            dates.add((date(y, m, d) - date(1899, 12, 30)).days)
    pair_totals = {day: comb(len({identity for _, identity, _ in events}), 2)
                   for day, events in all_days.items()}
    days = sorted(day for day, pairs in pair_totals.items() if pairs)
    full = {day: pair_counts(all_days[day]) for day in days}
    multi = [day for day in days if len({encounter for encounter, _, _ in all_days[day]}) >= 2]
    reductions = defaultdict(list)
    rng = Random(1645)
    keys = {}
    for day in days:
        grouped = groupby(sorted(all_days[day]), key=lambda row: row[:2])
        keys[day] = [(key, [second for _, _, second in group]) for key, group in grouped]
    for _ in range(64):
        for day in days:
            reduced = [(encounter, identity, rng.choice(seconds))
                       for (encounter, identity), seconds in keys[day]]
            reductions[day].append(pair_counts(reduced))
    blocked = defaultdict(list)
    previous = None
    section = 0
    for day in days:
        if previous is not None and day - previous > 3:
            section += 1
        if day in multi:
            blocked[section].append(day)
        previous = day

    def contrast(day):
        clock, encounter = full[day]
        total = pair_totals[day]
        thin_gap = mean(clock - encounter for clock, encounter in reductions[day])
        return ((total - encounter) / total, (total - clock) / total,
                (clock - encounter) / total, (thin_gap - clock + encounter) / total)

    primary = {day: contrast(day) for day in multi}
    groups = list(blocked.values())
    rng = Random(1646)
    samples = []
    for _ in range(10000):
        selected = [primary[day] for _ in groups for day in rng.choice(groups)]
        samples.append(tuple(map(mean, zip(*selected))))
    omitted = [
        tuple(map(mean, zip(*(primary[day] for day in multi if day not in block))))
        for block in groups
    ]

    def subset(selected):
        return {
            "dates": len(selected),
            "pairs": sum(pair_totals[day] for day in selected),
            "clock": sum(full[day][0] for day in selected),
            "encounter": sum(full[day][1] for day in selected),
        }

    return {
        "all": subset(days), "multi_encounter": subset(multi),
        "single_encounter": subset([day for day in days if day not in multi]),
        "coda_dates": subset([day for day in days if day in dates]),
        "coda_multi_encounter": subset([day for day in multi if day in dates]),
        "multi_under_50": subset([day for day in multi if len(all_days[day]) < 50]),
        "multi_at_least_50": subset([day for day in multi if len(all_days[day]) >= 50]),
        "primary_blocks": len(groups),
        "primary_contrasts": list(map(mean, zip(*primary.values()))),
        "primary_intervals_95": list(map(percentiles, zip(*samples))),
        "primary_omission_ranges": [[min(values), max(values)] for values in zip(*omitted)],
    }


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: check.py WORKBOOK.xlsx DominicaCodas.csv")
    versions = (
        "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    )
    for path, expected in zip(sys.argv[1:], versions):
        if sha256(Path(path).read_bytes()).hexdigest() != expected:
            raise SystemExit("input checksum mismatch")
    print(dumps(recount(*sys.argv[1:]), indent=2))


if __name__ == "__main__":
    main()
