"""Independently read S03 and recount scores using augmented least squares."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, ROUND_HALF_EVEN, InvalidOperation
from hashlib import sha256
from itertools import groupby, product
import json
from math import fsum, log, sqrt
import os
from pathlib import Path
from random import Random
from subprocess import check_output
import sys

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np


def load(path):
    assert sha256(path.read_bytes()).hexdigest() == (
        "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
    )
    with path.open(encoding="utf-8-sig", newline="") as handle:
        records = [{key: value.strip() for key, value in row.items()}
                   for row in csv.DictReader(handle)]
    keyed = defaultdict(list)
    exclusions = Counter(dict.fromkeys(("invalid key", "repeated key", "gap count or validity",
                                        "repeated gaps", "label coverage or agreement"), 0))
    for row in records:
        token = row["date"]
        try:
            stamped = date.fromisoformat(token) if len(token) == 8 else None
        except ValueError:
            stamped = None
        if stamped is None or not date(2023, 2, 15) <= stamped <= date(2023, 5, 4) or not row["codanum"]:
            exclusions["invalid key"] += 1
        else:
            keyed[token, row["codanum"]].append(row)
    timed = defaultdict(list)
    for key, members in keyed.items():
        if len(members) != 1:
            exclusions["repeated key"] += len(members)
            continue
        row, = members
        gap_fields = [row["ICI" + str(i)] for i in range(1, 26)]
        present = [i for i, item in enumerate(gap_fields) if item not in {"", "NA"}]
        if len(present) not in range(2, 7) or present != list(range(len(present))):
            exclusions["gap count or validity"] += 1
            continue
        try:
            intervals = tuple(Decimal(gap_fields[i]) for i in present)
        except InvalidOperation:
            exclusions["gap count or validity"] += 1
            continue
        if all(x.is_finite() and x > 0 for x in intervals):
            timed[key[0], intervals].append(row)
        else:
            exclusions["gap count or validity"] += 1
    observations = []
    for (day, intervals), members in timed.items():
        if len(members) != 1:
            exclusions["repeated gaps"] += len(members)
            continue
        row, = members
        codes = row["autovpkcodastr"]
        label = row["autovbycoda"]
        if len(codes) == len(intervals) + 1 and set(codes) == {label} and label in {"a", "i"}:
            observations.append((day, int(label == "a"), intervals))
        else:
            exclusions["label coverage or agreement"] += 1
    return len(records), observations, dict(exclusions)


def describe(gaps, rounded):
    if rounded:
        gaps = [x.quantize(Decimal("0.001"), rounding=ROUND_HALF_EVEN) for x in gaps]
    logs = list(map(log, gaps))
    tempo = fsum(logs) / len(logs)
    relative = [value - tempo for value in logs]
    symbols = [tempo] + sorted(relative)
    base = symbols + [left * right for i, left in enumerate(symbols) for right in symbols[i:]]
    return base, base + relative, base + list(reversed(relative))


def model_predict(train, observed, counts, test):
    weights = np.array([1 / (len(counts) * counts[d]) for d in observed[:, 0]])
    y = observed[:, 1].astype(float)
    averages = np.average(train, axis=0, weights=weights)
    spreads = np.sqrt(np.average((train - averages) ** 2, axis=0, weights=weights))
    spreads = np.where(spreads < 1e-12, 1.0, spreads)
    z = (train - averages) / spreads
    weighted_design = np.column_stack([np.ones(len(train)), z]) * np.sqrt(weights[:, None])
    ridge_rows = np.column_stack([np.zeros(train.shape[1]), np.eye(train.shape[1])]) * sqrt(0.05)
    coefficient, *_ = np.linalg.lstsq(
        np.vstack([weighted_design, ridge_rows]),
        np.r_[y * np.sqrt(weights), np.zeros(train.shape[1])],
        rcond=None,
    )
    return coefficient[0] + ((test - averages) / spreads) @ coefficient[1:]


def count_win(probabilities, positives, negatives):
    wins = ties = 0
    for left, right in product(positives, negatives):
        margin = probabilities[left] - probabilities[right]
        wins += margin > 1e-12
        ties += abs(margin) <= 1e-12
    return wins, ties


def recount(rows, rounded):
    output = defaultdict(lambda: dict(calls=0, pairs=0, wins=[0] * 3, ties=[0] * 3))
    abstain = Counter({"one label": 0, "weak training": 0})
    key = lambda row: len(row[2])
    for _, entries in groupby(sorted(rows, key=key), key=key):
        calls = list(entries)
        specs = [describe(gaps, rounded) for _, _, gaps in calls]
        specs_by_variant = tuple(np.asarray(x) for x in zip(*specs))
        for day in sorted({row[0] for row in calls}):
            tests = [i for i, r in enumerate(calls) if r[0] == day]
            training = [i for i, r in enumerate(calls) if r[0] != day]
            by_date = Counter(calls[i][0] for i in training)
            train_classes = Counter(calls[i][1] for i in training)
            positives = [j for j, i in enumerate(tests) if calls[i][1]]
            negatives = [j for j, i in enumerate(tests) if not calls[i][1]]
            if not positives or not negatives:
                abstain["one label"] += len(tests)
                continue
            if len(training) < 20 or len(by_date) < 3 or any(train_classes[k] < 5 for k in (0, 1)):
                abstain["weak training"] += len(tests)
                continue
            observed = np.asarray([calls[i][:2] for i in training])
            stat = output[day]
            stat["calls"] += len(tests)
            stat["pairs"] += len(positives) * len(negatives)
            for test_model, train_model in enumerate((0, 1, 1)):
                predictions = model_predict(specs_by_variant[train_model][training], observed,
                                            by_date, specs_by_variant[test_model][tests])
                wins, ties = count_win(predictions, positives, negatives)
                stat["wins"][test_model] += int(wins)
                stat["ties"][test_model] += int(ties)
    return dict(sorted(output.items())), dict(abstain)


def confirm_summary(days, summary):
    auc = [[(z + t / 2) / d["pairs"] for z, t in zip(d["wins"], d["ties"])] for d in days.values()]
    assert summary["dates"] == len(days)
    assert summary["calls"] == sum(d["calls"] for d in days.values())
    assert summary["pairs"] == sum(d["pairs"] for d in days.values())
    assert np.allclose(summary["auc"], np.mean(auc, axis=0), rtol=0, atol=1e-12)
    differences = [ordered - baseline for baseline, ordered, _ in auc]
    mean = fsum(differences) / len(days)
    assert abs(summary["gain"] - mean) < 1e-12
    rng = Random(229)
    draws = sorted(fsum(differences[int(rng.random() * len(days))] for _ in days) / len(days)
                   for _ in range(10_000))
    interval = draws[249], draws[9749]
    assert np.allclose(summary["interval"], interval, rtol=0, atol=1e-12)
    assert set(summary["omissions"]) == set(days)
    for j, day in enumerate(days):
        assert abs(summary["omissions"][day] - (mean * len(days) - differences[j]) / (len(days) - 1)) < 1e-12


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    args = parser.parse_args()
    scorer = Path(__file__).with_name("score.py")
    expected = json.loads(check_output([sys.executable, "-I", "-X", "utf8", str(scorer),
                                        "--input", str(args.input)], text=True))
    count, records, exclusions = load(args.input)
    assert expected["input_calls"] == count and expected["eligible_calls"] == len(records)
    assert expected["eligible_a"] == sum(label for _, label, _ in records)
    assert expected["exclusions"] == exclusions
    for mode, key, summary_key in ((False, "dates", "primary"), (True, "rounded_dates", "rounded")):
        dates, omissions = recount(records, mode)
        assert dates == expected[key]
        if not mode:
            assert omissions == expected["abstentions"]
        confirm_summary(dates, expected[summary_key])
    print("OK: independent eligibility, all date pair counts, AUC, intervals and omissions agree.")
