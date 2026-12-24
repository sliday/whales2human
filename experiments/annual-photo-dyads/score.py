"""Registered annual co-photography comparison using only a pinned workbook."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import date, timedelta
from itertools import chain, combinations
from math import ceil, isfinite
from pathlib import Path
from random import Random
from statistics import mean
from xml.etree import ElementTree as ET
from zipfile import ZipFile

SHA = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
EPOCH = date(1899, 12, 30)
FIELDS = ("DateTime", "Encounter", "IDN", "Males")


def read_workbook(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected sighting workbook hash")
    with ZipFile(path) as archive:
        book = ET.fromstring(archive.read("xl/workbook.xml"))
        attributes = book.find("{*}workbookPr")
        if attributes is not None and attributes.get("date1904") in ("1", "true"):
            raise ValueError("Expected the Excel 1900 calendar")
        if [item.get("name") for item in book.findall(".//{*}sheet")] != ["Pix"]:
            raise ValueError("Expected the pinned Pix sheet")
        strings = [
            "".join(node.text or "" for node in item.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"))
            for item in ET.fromstring(archive.read("xl/sharedStrings.xml"))
        ]
        with archive.open("xl/worksheets/sheet1.xml") as sheet:
            yield from read_rows(sheet, strings)


def read_rows(sheet, strings):
    columns = {}
    for _, item in ET.iterparse(sheet, events=("end",)):
        if not item.tag.endswith("}row"):
            continue
        if not columns:
            for cell in item:
                value = cell.find("{*}v")
                if value is not None and cell.get("t") == "s" and strings[int(value.text)] in FIELDS:
                    columns[cell.get("r").rstrip("0123456789")] = strings[int(value.text)]
            if set(columns.values()) != set(FIELDS):
                raise ValueError("Missing required workbook fields")
        else:
            values = {}
            for cell in item:
                name = columns.get(cell.get("r").rstrip("0123456789"))
                value = cell.find("{*}v")
                if name is not None and value is not None:
                    kind = cell.get("t", "n")
                    text = strings[int(value.text)] if kind == "s" else value.text
                    values[name] = kind, text
            yield values
        item.clear()


def number(row, field, kinds):
    kind, text = row.get(field, ("", ""))
    if kind not in kinds:
        raise ValueError
    value = float(text)
    if not isfinite(value):
        raise ValueError
    return value


def read_rosters(path):
    rosters, rows = defaultdict(set), Counter()
    for row in read_workbook(path):
        try:
            day = EPOCH + timedelta(days=int(number(row, "DateTime", ("n",))))
            if not 2005 <= day.year <= 2016:
                raise ValueError
        except (ValueError, OverflowError):
            rows["invalid_date"] += 1
            continue
        try:
            encounter = number(row, "Encounter", ("n", "s"))
            whale = number(row, "IDN", ("n", "s"))
            if not (encounter > 0 and encounter.is_integer() and whale > 0 and whale.is_integer()):
                raise ValueError
        except ValueError:
            rows["invalid_encounter_or_id"] += 1
            continue
        try:
            if number(row, "Males", ("n", "s")) != 0:
                raise ValueError
        except ValueError:
            rows["male_flag_or_missing"] += 1
            continue
        roster = rosters[day, int(encounter)]
        rows["duplicate_id_in_roster" if whale in roster else "retained_membership"] += 1
        roster.add(int(whale))
    return dict(sorted(rosters.items())), dict(rows)


def group_schedules(rosters):
    months = defaultdict(list)
    annual_counts = defaultdict(Counter)
    for (day, _encounter), members in rosters.items():
        months[day.year, day.month].append(members)
        annual_counts[day.year].update(members)
    return dict(sorted(months.items())), dict(annual_counts)


def co_counts(months, candidates):
    counts = Counter()
    for (year, _month), rosters in months.items():
        active = candidates.get(year, set())
        for roster in rosters:
            counts.update((year, a, b) for a, b in combinations(sorted(roster), 2) if (a, b) in active)
    return counts


def margins(rosters):
    return tuple(map(len, rosters)), Counter(chain.from_iterable(rosters))


def draw_counts(observed, candidates, seed):
    rng = Random(seed)
    months = {key: [set(roster) for roster in obs] for key, obs in observed.items()}
    original_margins = {key: margins(rosters) for key, rosters in months.items()}
    for sweep in range(1, 64 + 4 * (128 + 256) + 1):
        for rosters in months.values():
            count = len(rosters)
            if count < 2:
                continue
            for _ in range(count):
                left, right = rng.sample(range(count), 2)
                first, second = rosters[left], rosters[right]
                common = first & second
                different = sorted(first ^ second)
                rng.shuffle(different)
                split = len(first) - len(common)
                rosters[left] = common.union(different[:split])
                rosters[right] = common.union(different[split:])
        if sweep > 64 and (sweep - 64) % 4 == 0:
            if any(margins(rosters) != original_margins[key] for key, rosters in months.items()):
                raise ValueError("Null draw changed an observation margin")
            yield co_counts(months, candidates)


def eligible_ids(annual_counts):
    eligible = {}
    for first in range(2005, 2016):
        if first not in annual_counts or first + 1 not in annual_counts:
            continue
        whales = sorted(
            whale for whale, count in annual_counts[first].items()
            if count >= 3 and annual_counts[first + 1][whale] >= 3
        )
        eligible[first] = list(combinations(whales, 2))
    return eligible


def condition(path):
    rosters, exclusions = read_rosters(path)
    months, annual_counts = group_schedules(rosters)
    attendance = eligible_ids(annual_counts)
    candidates = defaultdict(set)
    for year, pairs in attendance.items():
        candidates[year].update(pairs)
        candidates[year + 1].update(pairs)
    draws = [list(draw_counts(months, candidates, seed)) for seed in (660001, 660002)]
    reference = draws[0][:128] + draws[1][:128]
    means, scales, chain_differences = {}, {}, {}
    for year, pairs in candidates.items():
        for a, b in sorted(pairs):
            key = year, a, b
            scale = 2 / (annual_counts[year][a] + annual_counts[year][b])
            counts = [draw[key] for draw in reference]
            if len(counts) - max(Counter(counts).values()) < 8:
                continue
            means[key] = mean(counts) * scale
            scales[key] = scale
            chain_differences[key] = abs(mean(counts[:128]) - mean(counts[128:])) * scale
    links = {}
    print("rows:", dict(sorted(exclusions.items())))
    print(f"rosters={len(rosters)} months={len(months)} years={len(annual_counts)}")
    print("link attendance_dyads mobile_dyads whales used")
    for year, pairs in attendance.items():
        selected = [(a, b) for a, b in pairs if (year, a, b) in means and (year + 1, a, b) in means]
        whales = len({whale for pair in selected for whale in pair})
        used = len(selected) >= 10 and whales >= 8
        print(f"{year}-{year + 1} {len(pairs)} {len(selected)} {whales} {int(used)}")
        if used:
            links[year] = selected
    if len(links) < 4:
        print("inconclusive: fewer than four supported year links")
        return None
    keys = {(y, a, b) for year, pairs in links.items() for a, b in pairs for y in (year, year + 1)}
    discrepancy = mean(chain_differences[key] for key in sorted(keys))
    print(f"mean_chain_reference_difference={discrepancy:.9f}")
    if discrepancy > 0.035:
        print("inconclusive: reference chains disagree")
        return None
    return months, candidates, links, means, scales, [draw[128:] for draw in draws]


def losses(counts, links, means, scales):
    result = {}
    for year, pairs in links.items():
        rows = []
        for a, b in pairs:
            prior, later = (year, a, b), (year + 1, a, b)
            target = counts[later] * scales[later]
            baseline = means[later]
            history = min(1, max(0, baseline + (counts[prior] * scales[prior] - means[prior]) / 4))
            rows.append((a, b, (target - baseline) ** 2, (target - history) ** 2))
        result[year] = rows
    return result


def errors(table):
    return tuple(mean(mean(row[index] for row in group) for group in table.values()) for index in (2, 3))


def gain(table):
    baseline, history = errors(table)
    return baseline - history


def nearest_rank(sorted_values, fraction):
    return sorted_values[ceil(fraction * len(sorted_values)) - 1]


def score(conditioned, details):
    months, candidates, links, means, scales, null_chains = conditioned
    observed = losses(co_counts(months, candidates), links, means, scales)
    baseline, history = errors(observed)
    observed_gain = baseline - history
    print(f"dyad_links={sum(map(len, links.values()))} links={len(links)}")
    print(f"baseline={baseline:.9f} history={history:.9f} gain={observed_gain:.9f}")
    by_year = {year: gain({year: rows}) for year, rows in observed.items()}
    print("gain_by_year_link:", {year: round(value, 9) for year, value in by_year.items()})
    years = {y for year in links for y in (year, year + 1)}
    deletions = [gain({year: rows for year, rows in observed.items() if y not in (year, year + 1)}) for y in sorted(years)]
    attendance = Counter(whale for pairs in links.values() for pair in pairs for whale in pair)
    dominant = min(attendance, key=lambda whale: (-attendance[whale], whale))
    remaining = {year: [r for r in rows if dominant not in r[:2]] for year, rows in observed.items()}
    whale_deletion = gain({year: rows for year, rows in remaining.items() if rows})
    print(f"delete_year_gain=[{min(deletions):.9f}, {max(deletions):.9f}]")
    print(f"delete_most_represented_whale={whale_deletion:.9f} removed_dyad_links={attendance[dominant]}")
    null_gains = [[gain(losses(draw, links, means, scales)) for draw in draws] for draws in null_chains]
    tails = [(1 + sum(value >= observed_gain for value in draws)) / (len(draws) + 1) for draws in null_gains]
    pooled = sorted(chain.from_iterable(null_gains))
    print(f"null_gain=[{nearest_rank(pooled, 0.025):.9f}, {nearest_rank(pooled, 0.975):.9f}]")
    print("null_tail=" + ", ".join(f"{tail:.9f}" for tail in tails))
    print(f"history_worse={sum(row[3] > row[2] for rows in observed.values() for row in rows)}")
    supportive = observed_gain >= 0.0025 and max(tails) <= 0.05 and min(deletions) > 0 and whale_deletion > 0
    print("verdict=" + ("supportive (exploratory)" if supportive else "unsupported"))
    if details is not None:
        with details.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(("first_year", "id_a", "id_b", "baseline_loss", "history_loss"))
            writer.writerows((year, *row) for year, rows in observed.items() for row in rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--photo", type=Path, required=True)
    parser.add_argument("--gate", action="store_true", help="Report support without observed dyad scores")
    parser.add_argument("--details", type=Path, help="Optional private local loss table")
    args = parser.parse_args()
    conditioned = condition(args.photo)
    if conditioned is not None and not args.gate:
        score(conditioned, args.details)


if __name__ == "__main__":
    main()
