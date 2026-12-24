"""Score the registered photo-ID retention comparison from the pinned workbook."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import mean

from openpyxl import load_workbook

PIN = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
Q_CODES = set("0123456")


def read_records(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise SystemExit("Input SHA-256 differs from the registration")
    book = load_workbook(path, read_only=True, data_only=True)
    lines = book["Pix"].iter_rows(values_only=True)
    header = next(lines)
    groups = defaultdict(list)
    counts = Counter()
    for row_number, values in enumerate(lines, 2):
        row = dict(zip(header, values))
        time = row["DateTime"]
        recorded = tuple(row[column] for column in ("Year", "Month", "Day", "Hour", "Min", "Sec"))
        counts["input"] += 1
        if (not isinstance(time, datetime) or recorded != time.timetuple()[:6]
                or time.time() != row["TrueTime"]):
            counts["clock excluded"] += 1
            continue
        encounter, cluster, team = (row[column] for column in ("Encounter", "Cluster", "Organization"))
        if team not in ("DAL", "AU") or encounter in (None, "") or cluster in (None, ""):
            counts["group excluded"] += 1
            continue
        identity, part, quality = row["IDN"], row["Part"], str(row["Q"])
        if type(identity) is not int or identity <= 0 or identity == 9999:
            counts["identity excluded"] += 1
            continue
        if quality not in Q_CODES or part in (None, "", "NOPIC", "BLANK", "NNF"):
            counts["category excluded"] += 1
            continue
        groups[time.date(), encounter, cluster, team].append((time, (part, quality), identity, row_number))
    book.close()
    counts["pre-tie groups"] = len(groups)
    for key, records in groups.items():
        time_counts = Counter(record[0] for record in records)
        counts["timestamp ties excluded"] += sum(n for n in time_counts.values() if n > 1)
        groups[key] = sorted(record for record in records if time_counts[record[0]] == 1)
    return groups, counts


def schedules(records):
    for position, anchor in enumerate(records[:-2]):
        cutoff = anchor[0] + timedelta(seconds=30)
        burst = records[position + 1]
        if burst[0] >= cutoff:
            continue
        latest = None
        for candidate in records[position + 2:]:
            if candidate[0] >= cutoff:
                break
            if candidate[1] == burst[1]:
                latest = candidate
        if latest is not None:
            return anchor, burst, latest, cutoff
    return None


def later_opportunities(records, anchor_id, cutoff):
    late = [row for row in records if cutoff <= row[0] < cutoff + timedelta(seconds=180)]
    clock_support = any((right[0] - left[0]).total_seconds() <= 60
                        for left, right in zip(late, late[2:]))
    witnesses = defaultdict(list)
    anchors = [record for record in late if record[2] == anchor_id]
    for left, right in zip(anchors, anchors[1:]):
        if (right[0] - left[0]).total_seconds() <= 60:
            for candidate in late:
                if left[0] < candidate[0] < right[0]:
                    witnesses[candidate[2]].append((left, candidate, right))
    return clock_support, witnesses


def compare(groups):
    windows = []
    clock_support = []
    pairs = []
    for key, records in groups.items():
        selection = schedules(records)
        if selection is None:
            continue
        anchor, burst, spaced, cutoff = selection
        windows.append(key)
        valid_clock, witnesses = later_opportunities(records, anchor[2], cutoff)
        if valid_clock:
            clock_support.append(key)
        if witnesses:
            pairs.append((key, anchor, burst, spaced, witnesses))
    return windows, clock_support, pairs


def summarize(pairs, bracket=60, spacing=0):
    day_rates = defaultdict(list)
    cells = Counter()
    zeros = Counter()
    for (day, *_), _, burst, spaced, witnesses in pairs:
        if (spaced[0] - burst[0]).total_seconds() < spacing:
            continue
        ids = [identity for identity, triples in witnesses.items()
               if any((right[0] - left[0]).total_seconds() <= bracket for left, _, right in triples)]
        if not ids:
            continue
        burst_hits = sum(identity == burst[2] for identity in ids)
        spaced_hits = sum(identity == spaced[2] for identity in ids)
        day_rates[day].append((burst_hits / len(ids), spaced_hits / len(ids)))
        cells.update((identity == burst[2], identity == spaced[2]) for identity in ids)
        zeros.update(name for name, hits in (("burst", burst_hits), ("spaced", spaced_hits)) if hits == 0)
    daily = {day: tuple(map(mean, zip(*rates))) for day, rates in sorted(day_rates.items())}
    return daily, cells, zeros


def rates(daily):
    if not daily:
        return None
    burst, spaced = map(mean, zip(*daily.values()))
    return {"burst": burst, "spaced": spaced, "difference": spaced - burst}


def resample(daily):
    by_year = defaultdict(list)
    for date, (burst, spaced) in daily.items():
        by_year[date.year].append(spaced - burst)
    years = sorted(by_year)
    if not years:
        return None
    generator = Random(9012)
    draws = sorted(mean(value for year in generator.choices(years, k=len(years)) for value in by_year[year])
                   for _ in range(5000))
    return draws[124], draws[4874]


def report(groups, counts):
    early, clock, pairs = compare(groups)
    daily, cells, zeros = summarize(pairs)
    by_anchor = defaultdict(set)
    for key, anchor, *_ in pairs:
        by_anchor[anchor[2]].add(key[0])
    dominant = max(map(len, by_anchor.values()), default=0)
    reduced = [pair for pair in pairs if len(by_anchor[pair[1][2]]) < dominant]
    years = sorted({day.year for day in daily})
    balance = Counter(key[3] for key, *_ in pairs)
    print("exclusions", json.dumps(counts, sort_keys=True))
    print("flow", len(early), len(clock), len({key[0] for key in clock}),
          len({key[0].year for key in clock}), len(pairs), len(daily), len(years), dict(balance))
    print("cells (neither, burst only, spaced only, both)", [cells[a, b] for a, b in
          ((False, False), (True, False), (False, True), (True, True))])
    print("zero coverage keys", dict(zeros))
    print("primary", rates(daily), "year bootstrap", resample(daily))
    for year in years:
        print("year", year, len([day for day in daily if day.year == year]),
              "drop", rates({day: values for day, values in daily.items() if day.year != year}))
    print("most frequent anchor (dates, tied IDs)", dominant,
          sum(len(days) == dominant for days in by_anchor.values()), "drop", rates(summarize(reduced)[0]))
    for name, kwargs in (("30s bracket", {"bracket": 30}), ("5s separation", {"spacing": 5})):
        subset, four_cells, _ = summarize(pairs, **kwargs)
        print(name, "dates", len(subset), "opportunities", four_cells.total(), rates(subset))
    return pairs


def save_private_audit(path, pairs):
    with path.open("w", encoding="utf-8") as output:
        for _, anchor, burst, spaced, witnesses in pairs:
            for companion, triples in witnesses.items():
                row = {"early_rows": [anchor[-1], burst[-1], spaced[-1]],
                       "late_rows": [[left[-1], shot[-1], right[-1]] for left, shot, right in triples],
                       "burst": companion == burst[2], "spaced": companion == spaced[2]}
                output.write(json.dumps(row) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--private-audit", type=Path, help="Write source row locators outside the repository")
    arguments = parser.parse_args()
    groups, counts = read_records(arguments.workbook)
    pairs = report(groups, counts)
    if arguments.private_audit:
        if arguments.private_audit.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
            parser.error("Keep private row locators outside the repository")
        save_private_audit(arguments.private_audit, pairs)


if __name__ == "__main__":
    main()
