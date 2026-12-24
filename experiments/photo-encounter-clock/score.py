"""Score the frozen photo-clock comparison without printing individual sightings."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from hashlib import sha256
from itertools import combinations
import json
from math import comb
from pathlib import Path
from random import Random
from statistics import mean, median, quantiles
from xml.etree import ElementTree as ET
from zipfile import ZipFile


NAMESPACE = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
PHOTO_SHA = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
CODA_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
EPOCH = date(1899, 12, 30)
SECONDS_PER_DAY = 86400
WINDOW = 7200
DRAWS = 64
CONTRASTS = ("date_minus_encounter", "date_minus_clock", "clock_minus_encounter",
             "thinning_change_in_clock_minus_encounter")


def integer_token(value):
    value = value.strip() if value else ""
    if value.isascii() and value.isdecimal() and int(value) > 0:
        return int(value)
    return None


def serial_clock(stamp, sheet_date):
    try:
        seconds = int((Decimal(stamp) * SECONDS_PER_DAY).to_integral_value(ROUND_HALF_UP))
        day, second = divmod(seconds, SECONDS_PER_DAY)
        if day >= 61 and Decimal(sheet_date) == day:
            return day, second
    except (InvalidOperation, ValueError, OverflowError):
        pass
    return None


def photos(path):
    grouped = defaultdict(set)
    audit = Counter()
    with ZipFile(path) as book:
        strings = [
            "".join(item.itertext())
            for item in ET.fromstring(book.read("xl/sharedStrings.xml"))
        ]
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
        for row in sheet.findall(".//m:row", NAMESPACE)[1:]:
            fields = {}
            for cell in row:
                column = cell.get("r").rstrip("0123456789")
                if column not in {"A", "B", "S", "U"}:
                    continue
                value = cell.findtext("m:v", "", NAMESPACE)
                kind = cell.get("t", "n")
                if value and kind == "s":
                    fields[column] = strings[int(value)]
                elif kind == "n":
                    fields[column] = value
            audit["rows"] += 1
            clock = serial_clock(fields.get("A", ""), fields.get("S", ""))
            encounter = integer_token(fields.get("B"))
            identity = integer_token(fields.get("U"))
            if clock is None:
                audit["excluded_clock"] += 1
            elif encounter is None:
                audit["excluded_encounter"] += 1
            elif identity is None:
                audit["excluded_id"] += 1
            else:
                day, second = clock
                record = (encounter, identity, second)
                audit["duplicate_photo_events"] += record in grouped[day]
                grouped[day].add(record)
    audit["eligible_photo_events"] = sum(map(len, grouped.values()))
    audit["photo_dates_before_pair_screen"] = len(grouped)
    return grouped, audit


def coda_days(path):
    with path.open(encoding="utf-8-sig", newline="") as data:
        return {
            (datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date() - EPOCH).days
            for row in csv.DictReader(data)
        }


def close(left, right):
    """Advance the earlier clock until one witness pair meets the inclusive rule."""
    i = j = 0
    while i < len(left) and j < len(right):
        gap = left[i] - right[j]
        if abs(gap) <= WINDOW:
            return True
        if gap < 0:
            i += 1
        else:
            j += 1
    return False


def count_pairs(events, on_miss=None):
    by_id = defaultdict(lambda: defaultdict(list))
    for encounter, identity, second in events:
        by_id[identity][encounter].append(second)
    all_seconds = {}
    for identity, encounters in by_id.items():
        for seconds in encounters.values():
            seconds.sort()
        all_seconds[identity] = sorted({second for seconds in encounters.values() for second in seconds})
    n_clock = n_encounter = 0
    for number, (a, b) in enumerate(combinations(sorted(by_id), 2), 1):
        if close(all_seconds[a], all_seconds[b]):
            n_clock += 1
            if any(close(by_id[a][enc], by_id[b][enc]) for enc in by_id[a].keys() & by_id[b].keys()):
                n_encounter += 1
            elif on_miss:
                on_miss(number, "encounter")
        elif on_miss:
            on_miss(number, "clock")
    return comb(len(by_id), 2), n_clock, n_encounter


def make_blocks(days):
    blocks = []
    for day in sorted(days):
        if not blocks or day - blocks[-1][-1] > 3:
            blocks.append([])
        blocks[-1].append(day)
    return blocks


def thin(events, rng):
    by_day = defaultdict(list)
    for day, choices in events:
        encounter, identity, seconds = choices
        by_day[day].append((encounter, identity, seconds[rng.randrange(len(seconds))]))
    return by_day


def estimate(rows):
    return {field: mean(row[field] for row in rows) for field in CONTRASTS}


def primary_uncertainty(rows_by_day, primary, blocks):
    groups = [[rows_by_day[day] for day in block if day in primary] for block in blocks]
    groups = [group for group in groups if group]
    if len(groups) < 2:
        return {"blocks": len(groups), "supported": False}
    rng = Random(1646)
    group_sums = [{field: sum(row[field] for row in group) for field in CONTRASTS} for group in groups]
    draws = {field: [] for field in CONTRASTS}
    for _ in range(10000):
        indices = [rng.randrange(len(groups)) for _ in groups]
        denominator = sum(len(groups[i]) for i in indices)
        for field, values in draws.items():
            values.append(sum(group_sums[i][field] for i in indices) / denominator)
    intervals = {}
    for field, values in draws.items():
        cuts = quantiles(values, n=40, method="inclusive")
        intervals[field] = [cuts[0], cuts[-1]]
    omissions = {field: [] for field in CONTRASTS}
    for omitted in range(len(groups)):
        remaining = [row for i, group in enumerate(groups) if i != omitted for row in group]
        for field, value in estimate(remaining).items():
            omissions[field].append(value)
    leave_one_out = {field: [min(values), max(values)] for field, values in omissions.items()}
    shift_low, shift_high = intervals[CONTRASTS[3]]
    supported = len(primary) >= 20 and len(groups) >= 8
    return {
        "blocks": len(groups), "supported": supported, "intervals_95": intervals,
        "leave_block_out_range": leave_one_out,
        "material_date_deficit": supported and intervals[CONTRASTS[0]][0] > .10
        and leave_one_out[CONTRASTS[0]][0] > .10,
        "boundary_deficit": supported and intervals[CONTRASTS[2]][0] > .05,
        "boundary_deficit_stable_after_thinning": supported and shift_low >= -.05 and shift_high <= .05,
    }


def run(photos_by_day, codas, misses=None):
    days = {day: events for day, events in photos_by_day.items()
            if len({identity for _, identity, _ in events}) >= 2}
    blocks = make_blocks(days)
    if misses:
        misses.writerow(("anonymous_day_number", "within_day_pair_number", "first_missing_check"))
    scores = {}
    choices = defaultdict(set)
    for date_number, (day, events) in enumerate(sorted(days.items()), 1):
        def log_miss(number, reason):
            misses.writerow((date_number, number, reason))

        pairs, clocks, encounters = count_pairs(events, log_miss if misses else None)
        n_encounters = len({encounter for encounter, _, _ in events})
        seconds = [second for _, _, second in events]
        scores[day] = {
            "pairs": pairs, "clock": clocks, "encounter": encounters,
            "multi_encounter": n_encounters > 1, "effort": len(events), "span": max(seconds) - min(seconds),
            CONTRASTS[0]: (pairs - encounters) / pairs, CONTRASTS[1]: (pairs - clocks) / pairs,
            CONTRASTS[2]: (clocks - encounters) / pairs,
        }
        for encounter, identity, second in events:
            choices[day, encounter, identity].add(second)
    ordered_choices = [(day, (encounter, identity, sorted(seconds)))
                       for (day, encounter, identity), seconds in sorted(choices.items())]
    rng = Random(1645)
    thinning = defaultdict(list)
    for _ in range(DRAWS):
        for day, events in thin(ordered_choices, rng).items():
            pairs, clocks, encounters = count_pairs(events)
            thinning[day].append((clocks / pairs, encounters / pairs))
    for day, scores_at_day in scores.items():
        pair_of_rates = thinning[day]
        scores_at_day["thin_clock"] = mean(clock for clock, _ in pair_of_rates)
        scores_at_day["thin_encounter"] = mean(encounter for _, encounter in pair_of_rates)
        scores_at_day[CONTRASTS[3]] = (
            scores_at_day["thin_clock"] - scores_at_day["thin_encounter"] - scores_at_day[CONTRASTS[2]]
        )

    primary = {day for day, row in scores.items() if row["multi_encounter"]}
    groups = {
        "all": set(scores), "multi_encounter": primary, "single_encounter": scores.keys() - primary,
        "coda_dates": scores.keys() & codas, "coda_multi_encounter": primary & codas,
        "multi_under_50": {day for day in primary if scores[day]["effort"] < 50},
        "multi_at_least_50": {day for day in primary if scores[day]["effort"] >= 50},
    }
    aggregates = {}
    for label, selected in groups.items():
        rows = [scores[day] for day in sorted(selected)]
        if not rows:
            aggregates[label] = {"dates": 0}
            continue
        total_pairs = sum(row["pairs"] for row in rows)
        aggregates[label] = {
            "dates": len(rows),
            "pairs": total_pairs,
            "clock": sum(row["clock"] for row in rows),
            "encounter": sum(row["encounter"] for row in rows),
            "dates_fully_corroborated": sum(row["encounter"] == row["pairs"] for row in rows),
            "dates_with_no_corroboration": sum(row["encounter"] == 0 for row in rows),
            "median_photo_span_seconds": median(row["span"] for row in rows),
            "max_pair_share_one_date": max(row["pairs"] for row in rows) / total_pairs,
            "thin_clock": mean(row["thin_clock"] for row in rows),
            "thin_encounter": mean(row["thin_encounter"] for row in rows),
            **estimate(rows),
        }
    return {"strata": aggregates, "uncertainty": primary_uncertainty(scores, primary, blocks)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("codas", type=Path)
    parser.add_argument("--misses", type=Path, help="optional anonymous miss ledger for private review")
    args = parser.parse_args()
    for path, expected in ((args.workbook, PHOTO_SHA), (args.codas, CODA_SHA)):
        if sha256(path.read_bytes()).hexdigest() != expected:
            parser.error("input checksum mismatch")
    grouped, audit = photos(args.workbook)
    days = coda_days(args.codas)
    if args.misses:
        with args.misses.open("x", encoding="utf-8", newline="") as output:
            result = run(grouped, days, csv.writer(output, lineterminator=chr(10)))
    else:
        result = run(grouped, days)
    print(json.dumps({"input_audit": dict(audit), "coda_dates_in_catalogue": len(days), **result}, indent=2))


if __name__ == "__main__":
    main()
