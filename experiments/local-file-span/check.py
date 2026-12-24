"""Reconstruct every selected quartet and independently aggregate its score."""

import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation, localcontext
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import mean
from subprocess import run
from sys import argv, executable

DIGEST = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"


def reconstruct(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("Wrong S782M release")
    recordings = defaultdict(dict)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row_number, row in enumerate(csv.DictReader(stream), 2):
            day = date(int(row["year"]), int(row["month"]), int(row["day"]))
            recordings[day, row["loc"], row["file"]][int(row["codanum"])] = row_number, row
    cases = {}
    fits = ("primary", "consecutive", "unsorted", "both")
    tables = {name: defaultdict(dict) for name in fits}
    with localcontext() as context:
        context.prec = 50
        for (day, region, file), keyed_rows in recordings.items():
            ids = sorted(keyed_rows)
            count = len(ids)
            lengths = [int(keyed_rows[key][1]["nclicks"]) for key in ids]
            expected_falls = sum(i != j for i, j in combinations(lengths, 2)) / count
            adjacent_falls = sum(lengths[i] < lengths[i - 1] for i in range(1, count))
            unsorted = adjacent_falls >= expected_falls / 2
            for block_no, start in enumerate(range(0, count - 11, 12), 1):
                block_ids = ids[start:start + 12]
                consecutive = block_ids == list(range(block_ids[0], block_ids[0] + 12))
                bounds = defaultdict(list)
                for position, key in enumerate(block_ids):
                    row_number, row = keyed_rows[key]
                    clicks = int(row["nclicks"])
                    label = row["codatype"]
                    if row["codacontam"] != "clean" or label in ("", "NA") or not 3 <= clicks <= 10:
                        continue
                    try:
                        gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, clicks))
                    except InvalidOperation:
                        continue
                    if all(value.is_finite() and value > 0 for value in gaps):
                        bounds[label, clicks].append((position, row_number, sum(gaps)))
                short_list = [(form, endpoints[0], endpoints[-1])
                              for form, endpoints in sorted(bounds.items()) if len(endpoints) > 1]
                for (a, a1, a2), (b, b1, b2) in combinations(short_list, 2):
                    if a[0] == b[0] or a[1] == b[1]:
                        continue
                    # Nearer pairing has a strict edge exactly when the two rank ranges overlap.
                    if max(a1[0], b1[0]) >= min(a2[0], b2[0]):
                        continue
                    sign_a = (a2[2] > a1[2]) - (a2[2] < a1[2])
                    sign_b = (b2[2] > b1[2]) - (b2[2] < b1[2])
                    outcome = 1 + sign_a * sign_b
                    locators = a1[1], a2[1], b1[1], b2[1]
                    cases[locators] = outcome, int(consecutive), int(unsorted)
                    for name, enabled in zip(fits, (True, consecutive, unsorted, consecutive and unsorted)):
                        if enabled:
                            tables[name][day, region, file].setdefault(block_no, []).append(outcome)
    return cases, tables


def calculate(files):
    visit = defaultdict(list)
    pooled = Counter()
    day_rows = Counter()
    for (day, region, file), blocks in files.items():
        for scores in blocks.values():
            pooled.update(scores)
            day_rows[day] += len(scores)
        visit[day, region].append(mean(mean(scores) / 2 for scores in blocks.values()))
    by_region = defaultdict(list)
    by_day = defaultdict(list)
    for (day, region), values in visit.items():
        site_day = mean(values)
        by_region[region].append(site_day)
        by_day[day].append(site_day)
    days = {day: mean(by_day[day]) for day in sorted(by_day)}
    point = mean(days.values())
    leave_one = [(point * len(days) - value) / (len(days) - 1) for value in days.values()]
    picker = Random(1882)
    population = tuple(days.values())
    sampling = sorted(mean(population[picker.randrange(len(population))] for _ in population)
                      for _ in range(10_000))
    counts = (len(days), len(visit), len(files), sum(len(b) for b in files.values()),
              pooled[2], pooled[0], pooled[1])
    metrics = (point, sampling[249], sampling[9749], min(leave_one), max(leave_one),
               (pooled[2] + pooled[1] / 2) / pooled.total())
    top = min(day_rows, key=lambda day: (-day_rows[day], day))
    return counts, metrics, {k: mean(v) for k, v in by_region.items()}, (top, day_rows[top], days[top])


def main(path):
    expected, panels = reconstruct(path)
    script = Path(__file__).with_name("run.py")
    analyzed = run([executable, "-I", "-X", "utf8", str(script), str(path), "--cases"],
                   check=True, capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
    lines = [line.split("\t") for line in analyzed]
    actual = {tuple(map(int, parts[1:5])): tuple(map(int, parts[5:]))
              for parts in lines if parts[0] == "case"}
    assert len(actual) == sum(parts[0] == "case" for parts in lines), "Repeated case locators"
    assert actual == expected, "Selected quartets or their scores disagree"
    summaries = {parts[1]: parts[2:] for parts in lines if parts[0] == "summary"}
    peaks = {parts[1]: parts[2:] for parts in lines if parts[0] == "peak"}
    regions = {(parts[1], parts[2]): float(parts[3]) for parts in lines if parts[0] == "area"}
    for name, files in panels.items():
        counts, metrics, areas, peak = calculate(files)
        assert tuple(map(int, summaries[name][:7])) == counts, f"{name} counts"
        for computed, reported in zip(metrics, summaries[name][7:], strict=True):
            assert abs(computed - float(reported)) < 5.01e-9, f"{name} scores"
        for area, value in areas.items():
            assert abs(value - regions[name, area]) < 5.01e-9, f"{name} area"
        assert peaks[name][:2] == [peak[0].isoformat(), str(peak[1])], f"{name} peak counts"
        assert abs(float(peaks[name][2]) - peak[2]) < 5.01e-9, f"{name} peak score"
    print(f"Checked {len(expected)} quartets and {len(panels)} panels, including bootstrap endpoints.")


if __name__ == "__main__":
    main(Path(argv[1]))
