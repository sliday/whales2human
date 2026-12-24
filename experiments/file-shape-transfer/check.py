"""Independently reconstruct the registered shape test and compare every case."""
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import fsum, isclose, log
from pathlib import Path
from random import Random
import subprocess
import sys


def read_catalogue(path):
    expected = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise SystemExit("S782M release hash mismatch")
    counters = dict(rows=0, other_length=0, invalid=0, duplicates=0, flagged=0, retained=0)
    eligible = []
    names = "nclicks year month day loc grpvar file codatype codacontam ICI1 ICI2 ICI3".split()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        columns = tuple(header.index(name) for name in names)
        for row in reader:
            counters["rows"] += 1
            length, year, month, day, area, visit, file, label, flag, *raw = (
                row[column] for column in columns
            )
            if length != "4":
                counters["other_length"] += 1
                continue
            try:
                clock = date(int(year), int(month), int(day)).isoformat()
                gaps = tuple(Fraction(Decimal(value)) for value in raw)
            except (ValueError, OverflowError, InvalidOperation):
                counters["invalid"] += 1
                continue
            if min(gaps) <= 0 or not (area and visit and file and label):
                counters["invalid"] += 1
                continue
            eligible.append(((clock, area, visit), file, label, flag, gaps))

    repeats = Counter((visit[:2], gaps) for visit, _, _, _, gaps in eligible)
    kept = defaultdict(list)
    for visit, file, label, flag, gaps in eligible:
        if repeats[visit[:2], gaps] > 1:
            counters["duplicates"] += 1
        elif flag != "clean":
            counters["flagged"] += 1
        else:
            kept[visit, label, file].append(gaps)
            counters["retained"] += 1
    return kept, counters


def log_ratios(gaps):
    return [fsum(log(float(value / other)) for other in gaps) / len(gaps) for value in gaps]


def position_vectors(gaps):
    a, b, c = gaps
    return [log_ratios(v) for v in (gaps, (a + b, c), (a, b + c))]


def order_median(values):
    ordered = sorted(values)
    return (ordered[(len(ordered) - 1) // 2] + ordered[len(ordered) // 2]) / 2


def cell_profiles(rows):
    calls = [position_vectors(gaps) for gaps in rows]
    return [
        [order_median(call[panel][position] for call in calls) for position in range(len(vector))]
        for panel, vector in enumerate(calls[0])
    ]


def shape_contrasts(cells):
    by_form = defaultdict(dict)
    visits = defaultdict(set)
    for (visit, label, file), rows in cells.items():
        visits[visit].add(file)
        if len(rows) >= 2:
            by_form[visit, label][file] = cell_profiles(rows)
    by_pair = defaultdict(dict)
    for (visit, label), files in by_form.items():
        for first, second in combinations(sorted(files), 2):
            by_pair[visit, first, second][label] = [
                [b - a for a, b in zip(left, right)]
                for left, right in zip(files[first], files[second])
            ]
    qualified = {pair: by_type for pair, by_type in by_pair.items() if len(by_type) >= 2}
    called = {
        (visit, label, file)
        for (visit, first, second), types in qualified.items()
        for label in types for file in (first, second)
    }
    universe = sum(len(files) * (len(files) - 1) // 2 for files in visits.values())
    counts = dict(
        visits=len(visits), files=sum(map(len, visits.values())), file_pairs=universe,
        excluded_file_pairs=universe - len(qualified), scored_file_pairs=len(qualified),
        scored_calls=sum(len(cells[key]) for key in called),
        targets=sum(map(len, qualified.values())),
    )
    return qualified, counts


def score_cases(pairs):
    outcomes = {}
    for (visit, first, second), profiles in sorted(pairs.items()):
        for label, target in sorted(profiles.items()):
            cases = []
            for panel, gap_changes in enumerate(target):
                residuals = ([], [], [])
                for g, observed in enumerate(gap_changes):
                    donors = [x[panel][g] for key, x in profiles.items() if key != label]
                    step = fsum(donors) / (2 * len(donors))
                    for errors, prediction in zip(residuals, (step, 0, -step)):
                        errors.append(abs(observed - prediction))
                cases.append([fsum(values) / len(values) for values in residuals])
            outcomes[(*visit, first, second, label)] = cases
    return outcomes


def weighted(cases):
    pair_sizes = Counter(key[:-1] for key in cases)
    day_pairs = Counter(key[0] for key in pair_sizes)
    by_day = defaultdict(list)
    for key, errors in cases.items():
        by_day[key[0]].append((errors, pair_sizes[key[:-1]] * day_pairs[key[0]]))
    days = {}
    for day, rows in sorted(by_day.items()):
        days[day] = [
            [fsum(errors[i][j] / denominator for errors, denominator in rows) for j in range(3)]
            for i in range(3)
        ]
    means = [
        [fsum(row[i][j] for row in days.values()) / len(days) for j in range(3)]
        for i in range(3)
    ]
    return days, means, dict(day_pairs)


def check_numbers(a, b):
    if isinstance(a, (tuple, list)):
        assert len(a) == len(b)
        for left, right in zip(a, b):
            check_numbers(left, right)
    elif isinstance(a, dict):
        assert a.keys() == b.keys()
        for key in a:
            check_numbers(a[key], b[key])
    else:
        assert isclose(a, b, rel_tol=0, abs_tol=1e-12), (a, b)


def synthetic_checks():
    raw = (Fraction(1, 10), Fraction(3, 20), Fraction(1, 5))
    a, b, c = raw
    d = Fraction(1, 100)
    original = position_vectors(raw)
    check_numbers(position_vectors(tuple(3 * gap for gap in raw)), original)
    check_numbers(position_vectors((a + d, b - d, c))[1], original[1])
    check_numbers(position_vectors((a, b + d, c - d))[2], original[2])
    assert original[0] != position_vectors((a + d, b - d, c))[0]
    assert original[0] != position_vectors((a, b + d, c - d))[0]


def main(path):
    synthetic_checks()
    cells, counters = read_catalogue(path)
    pairs, coverage = shape_contrasts(cells)
    outcomes = score_cases(pairs)
    data = subprocess.run(
        [sys.executable, "-I", "-X", "utf8", str(Path(__file__).with_name("run.py")),
         str(path), "--json"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    )
    primary = json.loads(data.stdout)
    assert counters | coverage == primary["counts"]
    check_numbers(outcomes, {tuple(key): errors for key, errors in primary["cases"]})
    for scope in ("all", "BAL", "HEL"):
        selected = {k: v for k, v in outcomes.items() if scope == "all" or k[1] == scope}
        by_date, overall, count = weighted(selected)
        check_numbers(by_date, primary["daily"][scope])
        check_numbers(overall, primary["overall"][scope])
        assert count == primary["daily_pair_counts"][scope]
        if scope == "all":
            delta = {key: values[0][1] - values[0][0] for key, values in by_date.items()}
    n = len(delta)
    rng = Random(1882)
    sample = list(delta.values())
    boot = sorted(fsum(sample[rng.randrange(n)] for _ in sample) / n for _ in range(10_000))
    check_numbers([boot[249], boot[9749]], primary["ci"])
    check_numbers(
        {d: fsum(v for k, v in delta.items() if k != d) / (n - 1) for d in delta},
        primary["omission"],
    )
    print(f"Checked {len(outcomes)} held-type cases, all three panels and {n} calendar dates.")
    print("Independent scaling and interior-mark deletion checks passed.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
