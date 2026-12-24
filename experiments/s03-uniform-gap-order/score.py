"""Replay the frozen T-229 ordered versus sorted gap comparison."""

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import hashlib
import io
from itertools import combinations_with_replacement
import json
import os
from pathlib import Path
import random
from statistics import fmean

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np


DIGEST = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
EXCLUSIONS = ("invalid key", "repeated key", "gap count or validity",
              "repeated gaps", "label coverage or agreement")


@dataclass(frozen=True)
class Coda:
    line: int
    day: str
    gaps: tuple
    label: int


def identity(row, line):
    day = row["date"].strip()
    key = row["codanum"].strip()
    if len(day) != 8 or not day.isascii() or not day.isdigit() or not key:
        return None
    try:
        parsed = datetime.strptime(day, "%Y%m%d").date()
    except ValueError:
        return None
    if date(2023, 2, 15) <= parsed <= date(2023, 5, 4):
        return line, day, key, row
    return None


def parse_gaps(row):
    fields = [row[f"ICI{k}"].strip() for k in range(1, 26)]
    n = next((k for k, value in enumerate(fields) if value in ("", "NA")), 25)
    if not 2 <= n <= 6 or any(value not in ("", "NA") for value in fields[n:]):
        return None
    try:
        gaps = tuple(Decimal(value) for value in fields[:n])
    except InvalidOperation:
        return None
    if all(gap.is_finite() and gap > 0 for gap in gaps):
        return gaps
    return None


def read_source(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("S03 SHA-256 mismatch")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    excluded = {reason: [] for reason in EXCLUSIONS}
    identified = []
    for line, row in enumerate(rows, 2):
        item = identity(row, line)
        if item is None:
            excluded["invalid key"].append(line)
        else:
            identified.append(item)
    keys = Counter((day, key) for _, day, key, _ in identified)
    parsed = []
    for line, day, key, row in identified:
        if keys[day, key] > 1:
            excluded["repeated key"].append(line)
            continue
        gaps = parse_gaps(row)
        if gaps is None:
            excluded["gap count or validity"].append(line)
        else:
            parsed.append((line, day, row, gaps))
    copies = Counter((day, gaps) for _, day, _, gaps in parsed)
    retained = []
    for line, day, row, gaps in parsed:
        if copies[day, gaps] > 1:
            excluded["repeated gaps"].append(line)
            continue
        label = row["autovbycoda"].strip()
        if label not in ("a", "i") or row["autovpkcodastr"].strip() != label * (len(gaps) + 1):
            excluded["label coverage or agreement"].append(line)
        else:
            retained.append(Coda(line, day, gaps, int(label == "a")))
    return rows, retained, excluded


def features(gaps, rounded):
    if rounded:
        gaps = tuple(gap.quantize(Decimal("0.001")) for gap in gaps)
    logged = np.log(np.array(gaps, dtype=float))
    mean = logged.mean()
    residuals = logged - mean
    base = [mean, *sorted(residuals)]
    products = [a * b for a, b in combinations_with_replacement(base, 2)]
    return [*base, *products], residuals.tolist()


def fit(matrix, labels, weights):
    mean = weights @ matrix
    centered = matrix - mean
    sd = np.sqrt(weights @ (centered ** 2))
    sd[sd < 1e-12] = 1
    standardized = centered / sd
    intercept = weights @ labels
    weighted = standardized.T * weights
    beta = np.linalg.solve(
        weighted @ standardized + 0.05 * np.eye(matrix.shape[1]),
        weighted @ (labels - intercept),
    )
    return mean, sd, intercept, beta


def predict(matrix, model):
    mean, sd, intercept, beta = model
    return intercept + (matrix - mean) / sd @ beta


def score_pairs(a, i):
    margins = a[:, None] - i
    ties = np.abs(margins) <= 1e-12
    return int(np.sum(margins > 1e-12)), int(np.sum(ties)), margins


def evaluate(rows, rounded=False):
    by_n = defaultdict(list)
    for coda in rows:
        by_n[len(coda.gaps) + 1].append(coda)
    days = defaultdict(lambda: {"calls": 0, "pairs": 0, "wins": [0, 0, 0], "ties": [0, 0, 0]})
    abstentions = Counter({"one label": 0, "weak training": 0})
    diagnostics = []
    omitted_rows = []
    for n, records in sorted(by_n.items()):
        dates = np.array([coda.day for coda in records])
        labels = np.array([coda.label for coda in records])
        parts = [features(coda.gaps, rounded) for coda in records]
        base = np.array([unordered for unordered, _ in parts])
        ordered = np.array([unordered + residual for unordered, residual in parts])
        reversed_order = np.array([unordered + residual[::-1] for unordered, residual in parts])
        for day in sorted(set(dates)):
            test = dates == day
            if len(set(labels[test])) < 2:
                reason = "one label"
            else:
                counts = Counter(dates[~test])
                training_labels = Counter(labels[~test])
                reason = None
                if (sum(counts.values()) < 20 or len(counts) < 3
                        or min(training_labels[0], training_labels[1]) < 5):
                    reason = "weak training"
            if reason is not None:
                abstentions[reason] += int(test.sum())
                omitted_rows.extend([records[k].line, day, n, reason] for k in np.flatnonzero(test))
                continue
            weights = np.array([1 / (len(counts) * counts[d]) for d in dates[~test]])
            base_fit = fit(base[~test], labels[~test], weights)
            order_fit = fit(ordered[~test], labels[~test], weights)
            predicted = (
                predict(base[test], base_fit), predict(ordered[test], order_fit),
                predict(reversed_order[test], order_fit),
            )
            is_a = labels[test] == 1
            a_lines = [records[k].line for k in np.flatnonzero(test & (labels == 1))]
            i_lines = [records[k].line for k in np.flatnonzero(test & (labels == 0))]
            summary = days[day]
            summary["calls"] += int(test.sum())
            summary["pairs"] += len(a_lines) * len(i_lines)
            for k, p in enumerate(predicted):
                wins, ties, margins = score_pairs(p[is_a], p[~is_a])
                summary["wins"][k] += wins
                summary["ties"][k] += ties
                if not rounded and k != 2:
                    diagnostics.extend([day, n, a_lines[a], i_lines[i], k, margins[a, i]]
                                       for a, i in zip(*np.where(margins <= 1e-12)))
    return dict(sorted(days.items())), dict(abstentions), diagnostics, sorted(omitted_rows)


def summarize(days):
    aucs = [[(wins + ties / 2) / day["pairs"] for wins, ties in zip(day["wins"], day["ties"])]
            for day in days.values()]
    gains = [ordered - base for base, ordered, _ in aucs]
    if not gains:
        return {}
    seed = random.Random(229)
    bootstrap = sorted(fmean(seed.choices(gains, k=len(gains))) for _ in range(10_000))
    return {
        "dates": len(gains), "calls": sum(day["calls"] for day in days.values()),
        "pairs": sum(day["pairs"] for day in days.values()),
        "auc": [fmean(column) for column in zip(*aucs)], "gain": fmean(gains),
        "interval": [bootstrap[249], bootstrap[9749]],
        "omissions": {date: fmean(gains[:j] + gains[j+1:])
                      for j, date in enumerate(days) if len(gains) > 1},
    }


def run(path, diagnostics_path=None):
    raw, rows, excluded = read_source(path)
    days, abstentions, diagnostics, omitted_rows = evaluate(rows)
    rounded, _, _, _ = evaluate(rows, rounded=True)
    primary = summarize(days)
    rounded_summary = summarize(rounded)
    decision = "inconclusive"
    if primary and primary["dates"] >= 10 and primary["calls"] >= 60:
        low, high = primary["interval"]
        if primary["gain"] >= 0.05 and low > 0 and min(primary["omissions"].values()) > 0:
            decision = "supports planned gain"
        elif high < 0.05:
            decision = "planned gain excluded for these models"
    if diagnostics_path is not None:
        payload = {
            "excluded_lines": excluded,
            "pair_miss_columns": ["date", "click count", "a line", "i line", "model (0 sorted, 1 ordered)", "a minus i"],
            "pair_misses_and_ties": diagnostics, "abstention_columns": ["line", "date", "click count", "reason"],
            "abstentions": omitted_rows,
        }
        diagnostics_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return {
        "input_calls": len(raw), "eligible_calls": len(rows),
        "eligible_a": sum(coda.label for coda in rows),
        "exclusions": {reason: len(lines) for reason, lines in excluded.items()},
        "abstentions": abstentions, "dates": days, "primary": primary,
        "rounded_dates": rounded, "rounded": rounded_summary, "decision": decision,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--diagnostics", type=Path, help="Optional private case records")
    args = parser.parse_args()
    print(json.dumps(run(args.input, args.diagnostics), indent=2))
