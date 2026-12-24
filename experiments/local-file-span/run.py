"""Score local cross-form span agreement in the pinned S782M catalogue."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, pairwise
from math import fsum
from pathlib import Path
from random import Random
from statistics import mean

DIGEST = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
WINDOW = 12
PANELS = ("primary", "consecutive", "unsorted", "both")


@dataclass(frozen=True)
class Coda:
    row: int
    number: int
    label: str
    clicks: int
    span: Fraction | None


def parse_span(row, clicks, exclusions):
    if row["codacontam"] != "clean":
        exclusions["flag"] += 1
    elif row["codatype"] in ("", "NA"):
        exclusions["label"] += 1
    elif not 3 <= clicks <= 10:
        exclusions["clicks"] += 1
    else:
        try:
            gaps = [Decimal(row[f"ICI{i}"]) for i in range(1, clicks)]
        except InvalidOperation:
            gaps = []
        if gaps and all(gap.is_finite() and gap > 0 for gap in gaps):
            return sum(map(Fraction, gaps))
        exclusions["gaps"] += 1
    return None


def load(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("Wrong S782M release")
    files = defaultdict(list)
    numbers = set()
    exclusions = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            day = date(*(int(row[name]) for name in ("year", "month", "day")))
            area, filename = row["loc"], row["file"]
            number, clicks = int(row["codanum"]), int(row["nclicks"])
            if not filename or area not in ("BAL", "HEL") or number in numbers:
                raise ValueError(f"Invalid structural key at CSV row {line}")
            numbers.add(number)
            span = parse_span(row, clicks, exclusions)
            files[day, area, filename].append(
                Coda(line, number, row["codatype"], clicks, span)
            )
    return files, len(numbers), exclusions


def candidate_cases(block, exclusions):
    positions = defaultdict(list)
    for rank, coda in enumerate(block):
        if coda.span is not None:
            positions[coda.label, coda.clicks].append(rank)
    repeated = {kind: ranks for kind, ranks in positions.items() if len(ranks) >= 2}
    for left, right in combinations(sorted(repeated), 2):
        if left[0] == right[0] or left[1] == right[1]:
            exclusions["same_label_or_count"] += 1
            continue
        a, b = repeated[left][0], repeated[left][-1]
        c, d = repeated[right][0], repeated[right][-1]
        shorter = abs(a - c) + abs(b - d)
        crossed = abs(a - d) + abs(b - c)
        if shorter >= crossed:
            exclusions["rank_distance_tie"] += 1
            continue
        left_change = block[b].span - block[a].span
        right_change = block[d].span - block[c].span
        product = left_change * right_change
        score = 1 + (product > 0) - (product < 0)
        yield (block[a].row, block[b].row, block[c].row, block[d].row), score


def scan(files, emit_cases):
    panels = {name: defaultdict(list) for name in PANELS}
    coverage = Counter()
    for key, annotations in sorted(files.items()):
        annotations.sort(key=lambda coda: coda.number)
        count = len(annotations)
        falls = sum(left.clicks > right.clicks for left, right in pairwise(annotations))
        frequencies = Counter(coda.clicks for coda in annotations)
        squared = sum(n * n for n in frequencies.values())
        unsorted = 4 * count * falls >= count * count - squared
        coverage["sorted_like_files"] += not unsorted
        full_blocks, tail = divmod(count, WINDOW)
        coverage["tail_rows"] += tail
        coverage["full_blocks"] += full_blocks
        for offset in range(full_blocks):
            start = offset * WINDOW
            block = annotations[start:start + WINDOW]
            consecutive = block[-1].number - block[0].number == WINDOW - 1
            coverage["nonconsecutive_blocks"] += not consecutive
            for rows, score in candidate_cases(block, coverage):
                key_with_block = (*key, offset + 1)
                panels["primary"][key_with_block].append(score)
                if consecutive:
                    panels["consecutive"][key_with_block].append(score)
                if unsorted:
                    panels["unsorted"][key_with_block].append(score)
                if consecutive and unsorted:
                    panels["both"][key_with_block].append(score)
                if emit_cases:
                    print("case", *rows, score, int(consecutive), int(unsorted), sep="\t")
    return panels, coverage


def reduce_level(values):
    groups = defaultdict(list)
    for key, value in values.items():
        groups[key[:-1]].append(value)
    return {key: mean(group) for key, group in groups.items()}


def bootstrap(values):
    rng = Random(1882)
    count = len(values)
    samples = sorted(fsum(values[rng.randrange(count)] for _ in values) / count
                     for _ in range(10_000))
    return samples[249], samples[9749]


def summarize(name, panel):
    file_scores = reduce_level({key: mean(Fraction(s, 2) for s in scores)
                                for key, scores in panel.items()})
    visits = reduce_level(file_scores)
    dates = reduce_level(visits)
    day_values = [float(value) for _, value in sorted(dates.items())]
    scores = Counter(s for items in panel.values() for s in items)
    total = scores.total()
    if not day_values:
        print(f"summary\t{name}\t0")
        return None
    point = mean(dates.values())
    lower, upper = bootstrap(day_values)
    date_total = sum(dates.values())
    omissions = [(date_total - x) / (len(dates) - 1) for x in dates.values()]
    regions = {area: mean(value for (_, region), value in visits.items() if region == area)
               for area in sorted({region for _, region in visits})}
    pooled = Fraction(scores[2] * 2 + scores[1], 2 * total)
    fields = [point, lower, upper, min(omissions), max(omissions), pooled]
    print("summary", name, len(dates), len(visits), len(file_scores), len(panel),
          scores[2], scores[0], scores[1], *(f"{float(x):.8f}" for x in fields), sep="\t")
    for area, value in regions.items():
        print("area", name, area, f"{float(value):.8f}", sep="\t")
    dates_by_support = Counter()
    for key, items in panel.items():
        dates_by_support[key[0]] += len(items)
    peak = min(dates_by_support, key=lambda day: (-dates_by_support[day], day))
    print("peak", name, peak, dates_by_support[peak], f"{float(dates[peak,]):.8f}", sep="\t")
    print("date_directions", name, sum(v > Fraction(1, 2) for v in dates.values()),
          sum(v < Fraction(1, 2) for v in dates.values()),
          sum(v == Fraction(1, 2) for v in dates.values()), sep="\t")
    return len(dates), len(panel), point, lower, min(omissions), regions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--cases", action="store_true", help="Print private source-row locators")
    args = parser.parse_args()
    files, rows, excluded = load(args.csv)
    panels, coverage = scan(files, args.cases)
    print("source", rows, len(files), len({day for day, *_ in files}), sep="\t")
    print("row_exclusions", *(f"{key}={excluded[key]}" for key in ("flag", "label", "clicks", "gaps")), sep="\t")
    print("scan_counts", *(f"{key}={value}" for key, value in sorted(coverage.items())), sep="\t")
    stats = {name: summarize(name, panels[name]) for name in PANELS}
    days, blocks, point, lower, leave_one, regions = stats["primary"]
    reliable_guards = [entry for name, entry in stats.items()
                       if name != "primary" and entry and entry[0] >= 12 and entry[1] >= 30]
    if days < 20 or blocks < 80:
        verdict = "insufficient support"
    elif point <= 0.50:
        verdict = "prediction failed"
    elif (point >= Fraction(55, 100) and min(lower, leave_one) > 0.50
          and len(regions) == 2 and min(regions.values()) > 0.50
          and all(guard[2] > 0.50 for guard in reliable_guards)):
        verdict = "exploratory support"
    else:
        verdict = "unresolved"
    print("verdict", verdict, sep="\t")


if __name__ == "__main__":
    main()
