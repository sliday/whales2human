#!/usr/bin/env python3
'''Check what the five scored photo schedules could have covered.'''

from collections import defaultdict
from datetime import timedelta
from itertools import combinations
from pathlib import Path
from runpy import run_path
import sys


def grouped_rows(path):
    xml = run_path(str(Path(__file__).with_name("check.py")))
    excel_time = xml["excel_time"]
    groups = defaultdict(lambda: defaultdict(list))
    for row in xml["parse_cells"](path):
        stamp = excel_time(row["A"])
        if stamp.timetuple()[:6] != tuple(row.get(column) for column in "KLMOPQ"):
            continue
        if stamp.time() != excel_time(row["R"]).time():
            continue
        encounter, cluster, team = (row.get(column) for column in ("B", "C", "T"))
        if encounter in (None, "") or cluster in (None, "") or team not in ("DAL", "AU"):
            continue
        whale, part, quality, calves = (row.get(column) for column in ("U", "H", "J", "G"))
        if type(whale) is not int or whale <= 0 or whale == 9999:
            continue
        if part in (None, "", "BLANK", "NOPIC", "NNF") or str(quality) not in set("0123456"):
            continue
        groups[stamp.date(), encounter, cluster, team][stamp].append(
            (stamp, whale, (part, str(quality)), calves))
    return groups


def compare(groups, pick=None):
    windows = 0
    scored = []
    for stamps in groups.values():
        rows = []
        for _, bucket in sorted(stamps.items()):
            if len(bucket) == 1:
                rows.extend(bucket)
            elif pick is not None and len({row[1] for row in bucket}) == 1:
                rows.append(pick(bucket))
        for i, anchor in enumerate(rows):
            cutoff = anchor[0] + timedelta(seconds=30)
            early = [row for row in rows[i:] if row[0] < cutoff]
            if len(early) < 3:
                continue
            burst = early[1]
            options = [row for row in early[2:] if row[2] == burst[2]]
            if options:
                spaced = options[-1]
                break
        else:
            continue
        windows += 1
        end = cutoff + timedelta(seconds=180)
        late = [row for row in rows if cutoff <= row[0] < end]
        confirmed = {middle[1] for left, middle, right in combinations(late, 3)
                     if left[1] == right[1] == anchor[1] != middle[1]
                     and right[0] - left[0] <= timedelta(seconds=60)}
        if confirmed:
            scored.append((anchor[0].date(), len(early), len({row[1] for row in early}),
                           len(confirmed), int(burst[1] in confirmed), int(spaced[1] in confirmed),
                           int((spaced[0] - burst[0]).total_seconds()),
                           tuple(sorted({str(row[3]) for row in early}))))
    return windows, sorted(scored)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: review_check.py PATH_TO_PINNED_XLSX")
    groups = grouped_rows(Path(sys.argv[1]))
    windows, scored = compare(groups)
    print("early windows", windows, "scored windows", len(scored))
    print("date early_records early_IDs opportunities burst spaced separation_s calves")
    for day, records, ids, opportunities, burst, spaced, separation, calves in scored:
        print(day, records, ids, opportunities, burst, spaced, separation, ",".join(calves))

    tied = [rows for stamps in groups.values() for rows in stamps.values() if len(rows) > 1]
    single_id = sum(len(rows) for rows in tied if len({row[1] for row in rows}) == 1)
    print("tied records", sum(map(len, tied)), "in single-ID ties", single_id)
    print("same-ID tie representative: early_windows scored_dates opportunities burst spaced")
    for label, pick in (("min_category", lambda rows: min(rows, key=lambda row: row[2])),
                        ("first_row", lambda rows: rows[0]),
                        ("last_row", lambda rows: rows[-1])):
        windows, scored = compare(groups, pick)
        totals = [sum(row[i] for row in scored) for i in (3, 4, 5)]
        print(label, windows, len({row[0] for row in scored}), *totals)
