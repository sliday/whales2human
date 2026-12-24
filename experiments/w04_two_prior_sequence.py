"""Compare W04 with latest, ordered-two and unordered-two prior lengths on S01."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from math import ceil, log
from pathlib import Path
from random import Random
from statistics import mean as avg, pstdev


SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}


@dataclass(frozen=True)
class Row:
    line: int
    role: str
    gaps: tuple
    marks: tuple


@dataclass(frozen=True)
class Case:
    day: str
    rec: str
    line: int
    pace: tuple
    sharp: bool
    latest: float
    older: float
    unordered_mean: float
    unordered_difference: float
    resumed: int
    seven: bool


def load(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected pinned S01 dialogue CSV")
    groups = defaultdict(list)
    with path.open(newline="", encoding="utf-8") as stream:
        for line, record in enumerate(csv.DictReader(stream), 2):
            rec = record["REC"]
            if rec[:6] not in DATES:
                continue
            count = int(record["nClicks"])
            gaps = tuple(1000 * Decimal(record[f"ICI{i}"]) for i in range(1, count))
            if count < 1 or any(gap <= 0 for gap in gaps):
                raise ValueError(f"Invalid marks at line {line}")
            marks = tuple(accumulate(gaps, initial=1000 * Decimal(record["TsTo"])))
            groups[rec].append(Row(line, record["Whale"].strip(), gaps, marks))
    return groups


def accepted_history(rows, onset, timeout):
    accepted = []
    for row in rows:
        if not onset - 30000 <= row.marks[0] < onset:
            continue
        visible = bisect_left(row.marks, onset)
        if visible and onset - row.marks[visible - 1] >= timeout:
            accepted.append((row, visible))
    return accepted


def cohort(groups, timeout=500):
    cases = []
    flows = defaultdict(Counter)
    for rec, rows in sorted(groups.items()):
        day = DATES[rec[:6]]
        flow = flows[day]
        clock = sorted((time, row.line) for row in rows for time in row.marks)
        times = [time for time, _ in clock]
        for row in rows:
            flow["input"] += 1
            if not row.role or len(row.marks) < 4:
                flow["incomplete_or_no_role"] += 1
                continue
            a, b, c = row.gaps[:3]
            if min(a, b) < 220 or not 15 <= c < 160:
                flow["outside_W04_gate"] += 1
                continue
            prefix = row.marks[:4]
            if any(line != row.line for t in prefix
                   for _, line in clock[bisect_left(times, t - 2):
                                        bisect_right(times, min(prefix[-1], t + 2))]):
                flow["competing_mark"] += 1
                continue
            prior = accepted_history(rows, row.marks[0], timeout)
            same = [(old, n) for old, n in prior if old.role == row.role]
            if len(same) < 2:
                flow["fewer_than_two_same_role"] += 1
                continue
            same.sort(key=lambda pair: pair[0].marks[0])
            chosen = same[-2:]
            if chosen[0][0].marks[0] == chosen[1][0].marks[0]:
                flow["tied_two_prior_starts"] += 1
                continue
            older, recent = chosen
            l_old, l_recent = older[1], recent[1]
            resumed = sum(n < len(old.marks) for old, n in prior)
            flow["score"] += 1
            flow["all_prior_history_instances"] += len(prior)
            flow["resuming_prior_instances"] += resumed
            cases.append(Case(day, rec, row.line,
                              (log(float(a)), log(float(b)), log(float(c))),
                              6 * c < a + b, float(l_recent), float(l_old),
                              (l_old + l_recent) / 2,
                              abs(l_old - l_recent), resumed,
                              len(row.marks) >= 7))
    return cases, flows


def solve(matrix, rhs):
    aug = [list(row) + [value] for row, value in zip(matrix, rhs)]
    n = len(rhs)
    for j in range(n):
        pivot = aug[j][j]
        for k in range(j, n + 1):
            aug[j][k] /= pivot
        for i in range(j + 1, n):
            factor = aug[i][j]
            for k in range(j, n + 1):
                aug[i][k] -= factor * aug[j][k]
    out = [0.] * n
    for i in reversed(range(n)):
        out[i] = aug[i][n] - sum(aug[i][j] * out[j] for j in range(i + 1, n))
    return out


def prediction(training, testing, model, *, include_sharp=True):
    def features(case):
        if model in ("A0", "A"):
            history = ()
        elif model == "B":
            history = (case.latest,)
        elif model == "C":
            history = (case.older, case.latest)
        elif model == "D":
            history = (case.unordered_mean, case.unordered_difference)
        else:
            raise ValueError(model)
        sharp = (case.sharp,) if include_sharp and model != "A0" else ()
        return case.pace + history + sharp

    raw = [features(case) for case in training]
    centers = [avg(col) for col in zip(*raw)]
    scales = [pstdev(col) or 1. for col in zip(*raw)]
    x = [[(v - m) / s for v, m, s in zip(row, centers, scales)] for row in raw]
    y = [float(case.seven) for case in training]
    intercept = avg(y)
    p = len(centers)
    matrix = [[sum(row[i] * row[j] for row in x) + (i == j)
               for j in range(p)] for i in range(p)]
    rhs = [sum(row[j] * (target - intercept) for row, target in zip(x, y))
           for j in range(p)]
    coef = solve(matrix, rhs)
    preds = []
    for case in testing:
        row = features(case)
        z = [(value - m) / s for value, m, s in zip(row, centers, scales)]
        preds.append(min(1., max(0., intercept + sum(a * b for a, b in zip(z, coef)))))
    return preds


def folds(cases):
    result = {}
    for day in sorted({case.day for case in cases}):
        train = [case for case in cases if case.day != day]
        test = [case for case in cases if case.day == day]
        if train and test:
            result[day] = {model: prediction(train, test, model)
                           for model in ("A0", "A", "B", "C", "D")}
            result[day]["cases"] = test
    return result


def brier(cases, preds):
    return avg((p - case.seven) ** 2 for case, p in zip(cases, preds))


def evaluate(cases, flows, label, details=False):
    print(f"\n{label}")
    for day, row in sorted(flows.items()):
        print("flow", day, *[f"{k}={v}" for k, v in sorted(row.items())])
    split = folds(cases)
    differences = {"B-C": [], "D-C": []}
    for day, result in sorted(split.items()):
        rows = result["cases"]
        scores = {model: brier(rows, result[model]) for model in ("A0", "A", "B", "C", "D")}
        differences["B-C"].append(scores["B"] - scores["C"])
        differences["D-C"].append(scores["D"] - scores["C"])
        print("date", day, f"n={len(rows)} sharp={sum(c.sharp for c in rows)} "
              f"seven={sum(c.seven for c in rows)}", *[f"{k}={v:.9f}" for k, v in scores.items()],
              f"sharp_gain_A0-A={scores['A0']-scores['A']:+.9f}",
              f"B-C={scores['B']-scores['C']:+.9f}", f"D-C={scores['D']-scores['C']:+.9f}")
        if details:
            for i, case in enumerate(rows):
                print("case", day, case.rec, case.line, int(case.sharp), int(case.seven),
                      *(f"{result[m][i]:.9f}" for m in ("A0", "A", "B", "C", "D")),
                      case.resumed)
    if not split:
        print("UNRESOLVED: no date-held-out folds")
        return
    equal = {m: avg(brier(v["cases"], v[m]) for v in split.values())
             for m in ("A0", "A", "B", "C", "D")}
    pool_cases = [case for result in split.values() for case in result["cases"]]
    pooled = {m: brier(pool_cases, [p for result in split.values() for p in result[m]])
              for m in ("A0", "A", "B", "C", "D")}
    print("equal_date", *[f"{m}={equal[m]:.9f}" for m in equal],
          f"sharp_gain_A0-A={equal['A0']-equal['A']:+.9f}",
          f"B-C={equal['B']-equal['C']:+.9f}", f"D-C={equal['D']-equal['C']:+.9f}")
    print("pooled", *[f"{m}={pooled[m]:.9f}" for m in pooled],
          f"sharp_gain_A0-A={pooled['A0']-pooled['A']:+.9f}",
          f"B-C={pooled['B']-pooled['C']:+.9f}", f"D-C={pooled['D']-pooled['C']:+.9f}")
    if label != "primary":
        return
    rng = Random(4031)
    intervals = {}
    for contrast, values in differences.items():
        draws = sorted(avg(rng.choices(values, k=len(values))) for _ in range(10000))
        intervals[contrast] = (draws[ceil(.025 * len(draws)) - 1],
                               draws[ceil(.975 * len(draws)) - 1])
        print("bootstrap", contrast, f"{intervals[contrast][0]:+.9f}",
              f"{intervals[contrast][1]:+.9f}")
    dominant = min(split, key=lambda day: (-len(split[day]["cases"]), day))
    reduced = [case for case in cases if case.day != dominant]
    reduced_split = folds(reduced)
    reduced_diffs = {}
    for contrast, (left, right) in {"B-C": ("B", "C"), "D-C": ("D", "C")}.items():
        reduced_diffs[contrast] = avg(
            brier(v["cases"], v[left]) - brier(v["cases"], v[right])
            for v in reduced_split.values()) if reduced_split else float("nan")
        print("omit_refit", contrast, dominant, f"{reduced_diffs[contrast]:+.9f}")
    support = (len(split) >= 4 and sum(c.sharp for c in cases) >= 20
               and sum(c.seven for c in cases) >= 20)
    positive = all(equal[left] - equal["C"] >= .005
                   and intervals[f"{left}-C"][0] > 0
                   and reduced_diffs[f"{left}-C"] > 0 for left in ("B", "D"))
    verdict = "UNRESOLVED"
    if support and positive:
        verdict = "HOLDS"
    elif support and any(equal[left] - equal["C"] <= 0 for left in ("B", "D")):
        verdict = "FAILS"
    print("support", int(support), "sharp", sum(c.sharp for c in cases),
          "sevens", sum(c.seven for c in cases), "dates", len(split), verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    groups = load(args.source)
    cases, flows = cohort(groups)
    evaluate(cases, flows, "primary", args.cases)
    later, late_flows = cohort(groups, timeout=1000)
    evaluate(later, late_flows, "history_timeout_1000ms", args.cases)


if __name__ == "__main__":
    main()
