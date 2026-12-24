"""Independently rebuild S23 dive forecasts and verify the primary replay."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import sys

EXPECTED_HASH = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"


def average(values):
    values = list(values)
    return math.fsum(values) / len(values)


def group(tag):
    year = "20" + tag[2:4]
    ordinal = tag[5:8]
    return year + ("-149/150" if tag in {"sw10_149a", "sw10_150a"} else "-" + ordinal)


def read_columns(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED_HASH:
        raise ValueError("S23 SHA-256 mismatch")
    per_tag = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as handle:
        rows = csv.reader(handle)
        headings = next(rows)
        columns = [headings.index(name) for name in
                   ("tagid", "sfromtot", "experiment", "depth", "ODBA", "buzz")]
        for row in rows:
            tag, tick, label, depth, effort, mark = (row[c] for c in columns)
            per_tag[tag].append((float(tick), label, float(depth), float(effort), int(mark)))
    return {tag: tuple(zip(*sorted(rows))) for tag, rows in per_tag.items()}


def enumerate_entries(table):
    observations = {}
    details = {}
    gaps = []
    for tag, (clock, label, depth, effort, mark) in sorted(table.items()):
        breaks = {j for j in range(1, len(clock)) if abs(clock[j] - clock[j - 1] - 60) > .05}
        gaps.extend((tag, j, round(clock[j - 1]), round(clock[j])) for j in sorted(breaks))
        for i in range(1, len(clock)):
            if not (label[i] == "Baseline" and depth[i - 1] < 100 <= depth[i] and i not in breaks):
                continue
            key = tag, i
            observations[key] = "prior_geometry"
            q = next((j for j in range(i - 2, -1, -1) if depth[j] >= 100), None)
            if q is None or not 3 <= i - q <= 90:
                continue
            p = q
            while p and p not in breaks and depth[p - 1] >= 100:
                p -= 1
            if p < 1 or i - 4 < p - 1 or q - p < 9:
                continue
            if any(p <= j <= i for j in breaks) or set(label[p - 1:i + 1]) != {"Baseline"}:
                continue
            if not all(math.isfinite(z) for z in depth[p - 1:i + 1]):
                continue
            need = list(range(p, q + 1)) + list(range(i - 4, i + 1))
            if any(mark[j] not in (0, 1) or not math.isfinite(effort[j]) for j in need):
                observations[key] = "covariates"
                continue
            details[key] = (p, q, i + 1, i + 10)
            if (i + 10 >= len(clock) or any(i < j <= i + 10 for j in breaks)
                    or set(label[i + 1:i + 11]) != {"Baseline"}
                    or any(b not in (0, 1) for b in mark[i + 1:i + 11])):
                observations[key] = "outcome_coverage"
                continue

            prior, recent = slice(p, q + 1), slice(i - 4, i + 1)
            inputs = [depth[i], depth[i] - depth[i - 2], average(effort[recent]),
                      sum(mark[recent]), q - p + 1, max(depth[prior]),
                      average(effort[prior]), i - q - 1, average(mark[prior])]
            observations[key] = (sum(mark[i + 1:i + 11]), inputs)
    return observations, details, gaps


def dot(a, b):
    return math.fsum(x * y for x, y in zip(a, b))


def qr_solve(columns, outcome):
    """Solve the augmented weighted design by modified Gram-Schmidt QR."""
    basis = []
    factor = [[0.0] * len(columns) for _ in columns]
    for j, column in enumerate(columns):
        column = list(column)
        for i, unit in enumerate(basis):
            factor[i][j] = dot(unit, column)
            column = [value - factor[i][j] * direction for value, direction in zip(column, unit)]
        factor[j][j] = math.sqrt(dot(column, column))
        basis.append([value / factor[j][j] for value in column])
    slopes = [0.0] * len(columns)
    for j in reversed(range(len(columns))):
        slopes[j] = (dot(basis[j], outcome) - dot(factor[j][j + 1:], slopes[j + 1:])) / factor[j][j]
    return slopes


def fit(training, weights, columns):
    outcomes, inputs = zip(*training)
    total = math.fsum(weights)
    scales = list(map(math.sqrt, weights))
    design = [scales + [0.0] * columns]
    standardizers = []
    for j, feature in enumerate(list(zip(*inputs))[:columns]):
        center = dot(feature, weights) / total
        spread = math.sqrt(dot([(x - center) ** 2 for x in feature], weights) / total)
        if min(feature) == max(feature):
            spread = 0.0
        standardizers.append((center, spread))
        normalized = [(x - center) / spread if spread else 0 for x in feature]
        design.append([x * weight for x, weight in zip(normalized, scales)]
                      + [float(j == k) for k in range(columns)])
    coefficients = qr_solve(design, [y * w for y, w in zip(outcomes, scales)] + [0.0] * columns)
    return coefficients, standardizers


def cross_validate(observations, meeting):
    folds = defaultdict(list)
    for key, value in observations.items():
        if not isinstance(value, str):
            folds[meeting(key[0])].append(key)
    estimates, statistics = {}, {}
    for held, keys in sorted(folds.items()):
        training, weights = [], []
        for other, reference in sorted(folds.items()):
            if other == held:
                continue
            training.extend(observations[key] for key in reference)
            weights.extend([1 / len(reference)] * len(reference))
        models = [fit(training, weights, width) for width in (8, 9)]
        reference_mean = dot([y for y, _ in training], weights) / math.fsum(weights)
        losses = []
        for key in keys:
            y, inputs = observations[key]
            predicted = []
            for coefficients, standardizers in models:
                inputs_z = [(x - center) / spread if spread else 0
                            for x, (center, spread) in zip(inputs, standardizers)]
                predicted.append(max(0, min(10, dot(coefficients, [1] + inputs_z))))
            estimates[key] = [y, *predicted, *(abs(y - p) for p in predicted)]
            losses.append([*estimates[key][3:], abs(y - reference_mean)])
        rival, augmented, mean_only = map(average, zip(*losses))
        statistics[held] = {
            "n": len(keys), "rival": rival, "augmented": augmented,
            "gain": rival - augmented, "slope": models[1][0][-1], "mean_only": mean_only,
        }
    return estimates, statistics


def close(actual, expected):
    if not math.isclose(actual, expected, rel_tol=0, abs_tol=1e-9):
        raise AssertionError((actual, expected))


def verify(path):
    source = read_columns(path)
    observations, details, gaps = enumerate_entries(source)
    assert [(tag, before, after) for tag, _, before, after in gaps] == [
        ("sw10_149a", 44700, 49800), ("sw10_150a", 40740, 41520)]
    command = [sys.executable, "-I", "-X", "utf8",
               str(Path(__file__).with_name("score.py")), str(path), "--machine"]
    primary = json.loads(subprocess.check_output(command, encoding="utf-8"))
    summary = primary["summary"]
    estimates, by_group = cross_validate(observations, group)

    actual = {(row[0], row[2]): row for row in primary["rows"]}
    assert actual.keys() == observations.keys()
    for key, observation in observations.items():
        row = actual[key]
        assert row[1] == group(row[0])
        expected_status = observation if isinstance(observation, str) else "scored"
        assert row[3] == expected_status
        if expected_status == "scored":
            assert row[4] == estimates[key][0]
            for a, b in zip(row[5:], estimates[key][1:]):
                close(a, b)

    assert len(estimates) == summary["n"]
    assert len(by_group) == summary["groups"]
    assert len(by_group) == len(summary["by_group"])
    for name, statistics in by_group.items():
        for metric, value in statistics.items():
            close(value, summary["by_group"][name][metric])
        reduced = {key: value for key, value in observations.items() if group(key[0]) != name}
        _, deletion = cross_validate(reduced, group)
        close(average(row["gain"] for row in deletion.values()), summary["omitted"][name])
    _, years = cross_validate(observations, lambda tag: group(tag)[:4])
    close(average(row["gain"] for row in years.values()), summary["year_gain"])
    for metric in ("rival", "augmented", "mean_only", "gain"):
        close(average(row[metric] for row in by_group.values()), summary[metric])
    rng = random.Random(20261223)
    gains = [row["gain"] for row in by_group.values()]
    draws = sorted(average(gains[rng.randrange(len(gains))] for _ in gains)
                   for _ in range(10000))
    for index, limit in zip((249, 9749), summary["interval"]):
        close(draws[index], limit)
    assert dict(Counter(str(values[0]) for values in estimates.values())) == summary["targets"]
    close(100 * summary["gain"] / summary["rival"], summary["percent"])
    changes = Counter("better" if a - b > 1e-9 else "worse" if b - a > 1e-9 else "ties"
                      for _, _, _, a, b in estimates.values())
    for name in ("better", "worse", "ties"):
        assert changes[name] == summary[name]
    assert sum(row["slope"] > 0 for row in by_group.values()) == summary["positive_slopes"]
    print(f"Verified {len(observations)} candidate dispositions, {len(estimates)} forecasts, "
          f"{len(by_group)} groups, both clock gaps, and all primary MAE and influence checks.")
    for label in ("scored", "outcome_coverage"):
        qualified = [key for key in details if actual[key][3] == label]
        if qualified:
            key = qualified[0]
            p, q, first, last = details[key]
            print(f"{label} trace: tag {key[0]}, decision row {key[1]}, "
                  f"prior rows {p}–{q}, follow-up {first}–{last} (zero-based).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    verify(parser.parse_args().csv)
