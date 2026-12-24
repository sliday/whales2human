"""Replay the frozen T-1288 turn-clock comparison."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import accumulate, groupby
from math import log1p
import os
from pathlib import Path
from statistics import median

for thread_setting in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[thread_setting] = "1"

import numpy as np

DIALOGUE_HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
RETAG_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass(frozen=True)
class Mark:
    line: int
    start: Decimal
    width: Decimal
    role: int

    @property
    def end(self):
        return self.start + self.width


def read_rows(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input checksum mismatch: {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def date_index(rows):
    result = defaultdict(set)
    for row in rows:
        raw = row["Date"].strip().replace("/", "-")
        if raw:
            day, month, year = raw.replace("מרץ", "03").replace("מאי", "05").split("-")
            result[row["Tag"]].add(date(int(year), int(month), int(day)).isoformat())
    return result


def read_marks(dialogue, retag, first=False):
    dates = date_index(read_rows(retag, RETAG_HASH))
    recordings = defaultdict(list)
    counts = Counter()
    for line, row in enumerate(read_rows(dialogue, DIALOGUE_HASH), 2):
        rec = row["REC"]
        tag = rec[:6]
        if len(dates[tag]) != 1:
            raise ValueError(f"Unresolved date for {tag}")
        day, = dates[tag]
        start = Decimal(row["TsTo"])
        if not start.is_finite():
            raise ValueError(f"Invalid onset at line {line}")
        try:
            click_count = int(row["nClicks"])
            role = int(row["Whale"])
            if role < 1 or not 3 <= click_count <= 29:
                raise ValueError
            gaps = [Decimal(row[f"ICI{click}"]) for click in range(1, click_count)]
            if any(not gap.is_finite() or gap <= 0 for gap in gaps):
                raise ValueError
            width = sum(gaps, Decimal(0))
        except (ValueError, InvalidOperation):
            role, width = 0, Decimal(0)
        recordings[day, rec].append(Mark(line, start, width, role))
        counts[day, tag] += 1
    tag_by_day = {}
    for day in sorted({key[0] for key in counts}):
        tags = [tag for d, tag in counts if d == day]
        tag_by_day[day] = min(tags, key=lambda tag: (0 if first else -counts[day, tag], tag))
    return {k: v for k, v in recordings.items() if k[1][:6] == tag_by_day[k[0]]}


def segments(rows, counts):
    prefix = []
    for _, group in groupby(sorted(rows, key=lambda row: row.start), key=lambda row: row.start):
        same_time = list(group)
        mark = same_time[0]
        if len(same_time) > 1 or not mark.role:
            counts["tied" if len(same_time) > 1 else "invalid"] += len(same_time)
            if prefix:
                yield prefix
                prefix = []
            continue
        if prefix and mark.start - prefix[-1].start > 8:
            counts["gap breaks"] += 1
            yield prefix
            prefix = []
        prefix.append(mark)
    if prefix:
        yield prefix


def profile(lag):
    if lag < 2:
        return -1
    return int(lag < 4)


def candidate_rows(segment, counts):
    roles = Counter()
    latest_end = Decimal("-Infinity")
    previous = None
    for mark in segment:
        if previous is None or len(roles) != 2 or min(roles.values()) < 2:
            counts["insufficient prefix"] += 1
        elif latest_end >= mark.start:
            counts["overlap or touch"] += 1
            category = ("repeat" if mark.role == previous.role else
                        "return" if mark.role in roles else "new")
            counts[f"excluded {category}"] += 1
        else:
            counts["eligible"] += 1
            on = profile(mark.start - previous.start)
            end = profile(mark.start - previous.end)
            yield mark, on, end
        roles[mark.role] += 1
        latest_end = max(latest_end, mark.end)
        previous = mark


def census(records):
    daily = defaultdict(Counter)
    for (day, _), rows in sorted(records.items()):
        counts = daily[day]
        counts["selected marks"] += len(rows)
        for segment in segments(rows, counts):
            for _, on, end in candidate_rows(segment, counts):
                counts["clock disagreements"] += on != end
    return daily


def features(prefix, t):
    last = prefix[-1]
    onset, end = t - last.start, t - last.end
    pooled = [onset, end, last.width, last.start - prefix[-2].start,
              sum(mark.start >= t - 8 for mark in prefix)]
    recent = [mark for mark in prefix if mark.role == last.role]
    other = [mark for mark in prefix if mark.role != last.role]
    personal = []
    for history in (recent, other):
        age = t - history[-1].end
        starts = [mark.start for mark in history[-4:]]
        pace = median(b - a for a, b in zip(starts, starts[1:]))
        personal.extend([age, pace, age / pace, sum(mark.start >= t - 8 for mark in history)])
    run = next((i for i, mark in enumerate(reversed(prefix)) if mark.role != last.role), len(prefix))
    personal.append(run)
    shared = [1.0] + [log1p(value) for value in pooled]
    own = shared + [log1p(value) for value in personal] + [float(run == 1)]
    return shared, own, profile(onset), profile(end), last.role, other[-1].role


def prepared(records):
    return [(day, segment) for (day, _), rows in sorted(records.items())
            for segment in segments(rows, Counter())]


def design(groups, mutations=False):
    dates = defaultdict(list)
    checks = 0
    for day, segment in groups:
        lookup = {mark.line: index for index, mark in enumerate(segment)}
        for mark, expected_on, expected_end in candidate_rows(segment, Counter()):
            index = lookup[mark.line]
            shared, own, on, end, last, other = features(segment[:index], mark.start)
            if (on, end) != (expected_on, expected_end):
                raise AssertionError("Clock calculations disagree")
            if mutations:
                altered = segment[:index] + [replace(x, width=Decimal(999), role=999) for x in segment[index:]]
                assert (shared, own, on, end, last, other) == features(altered[:index], altered[index].start)
                checks += 1
            target = 0 if mark.role == last else 1 if mark.role == other else 2
            dates[day].append((shared, own, on, end, target, mark.line, last, other))
    if mutations:
        print(f"Future-annotation mutations: {checks} prefix feature vectors unchanged")
    output = {}
    for day, rows in sorted(dates.items()):
        shared, own, on, end, target, lines, last, other = map(np.asarray, zip(*rows, strict=True))
        output[day] = ([shared, own, np.column_stack((own, on)), np.column_stack((own, end))],
                       target, lines, last, other)
    return output


def sigmoid(value):
    return np.exp(-np.logaddexp(0, -value))


def logistic(matrix, target):
    coef = np.zeros(matrix.shape[1])
    penalty = np.full(matrix.shape[1], .01)
    penalty[0] = 0
    size = len(target)

    def objective(value):
        logits = matrix @ value
        return np.mean(np.logaddexp(0, logits) - target * logits) + np.dot(value * penalty, value) / 2

    for _ in range(100):
        fitted = sigmoid(matrix @ coef)
        gradient = matrix.T @ (fitted - target) / size + penalty * coef
        if np.max(abs(gradient)) < 1e-9:
            return coef
        curvature = fitted * (1 - fitted)
        hessian = matrix.T @ (matrix * curvature[:, None]) / size + np.diag(penalty)
        move = np.linalg.solve(hessian, gradient)
        initial = objective(coef)
        fraction = 1.0
        while objective(coef - fraction * move) > initial:
            fraction /= 2
            if fraction < 1e-12:
                return coef
        coef -= fraction * move
    raise RuntimeError("Ridge optimizer did not converge")


def fit(dates):
    fits = {}
    for held in dates:
        training = [row for day, row in dates.items() if day != held]
        target = np.concatenate([row[1] for row in training])
        known = target < 2
        fitted = []
        for index in range(4):
            matrix = np.concatenate([row[0][index] for row in training])
            estimate = logistic(matrix[known], target[known])
            if index >= 2 and estimate[-1] < 0:
                estimate = np.r_[fitted[1], 0.0]
            fitted.append(estimate)
        fits[held] = fitted
    return fits


def evaluate(dates, fits, misses=None):
    results = {}
    for day, (matrices, target, lines, last, other) in dates.items():
        if day not in fits:
            continue
        forecasts = np.column_stack([sigmoid(matrix @ coef)
                                     for matrix, coef in zip(matrices, fits[day], strict=True)])
        for model in (2, 3):
            if fits[day][model][-1] == 0:
                forecasts[:, model] = forecasts[:, 1]
        probabilities = np.where(target[:, None] == 1, forecasts, 1 - forecasts) * .95
        probabilities[target == 2] = .05
        losses = -np.log(probabilities)
        gate = (forecasts[:, 1] <= .45) & (matrices[2][:, -1] != matrices[3][:, -1])
        selected = losses[gate]
        counts = np.bincount(target[gate], minlength=3)
        results[day] = (len(target), losses.mean(axis=0), counts,
                        selected.mean(axis=0) if len(selected) else None)
        if misses:
            for i in np.flatnonzero(gate):
                predictions = (forecasts[i] > .5) | ((forecasts[i] == .5) & (str(other[i]) < str(last[i])))
                if np.any(predictions != target[i]):
                    misses.writerow([day, lines[i], target[i], *predictions.astype(int)])
    return results


def summary(results):
    eligible = {}
    print("date eligible repeat return new pooled personal onset end")
    for day, (size, _, counts, loss) in results.items():
        print(day, size, *counts, *(["–"] * 4 if loss is None else [f"{x:.6f}" for x in loss]))
        if loss is not None:
            eligible[day] = loss
    all_row = np.mean([value[1] for value in results.values()], axis=0)
    print("All-row equal-date losses:", *[f"{x:.6f}" for x in all_row])
    support = sum(sum(value[2]) >= 10 and min(value[2][:2]) > 0 for value in results.values())
    print(f"Primary supported dates: {support}/5 required")
    if not eligible:
        return eligible, support, float("nan"), False
    values = np.array(list(eligible.values()))
    loss = np.mean(values, axis=0)
    gains = values[:, :3] - values[:, 3, None]
    rng = np.random.default_rng(1288)
    draws = rng.integers(len(values), size=(9999, len(values)))
    intervals = np.percentile(gains[draws].mean(axis=1), (2.5, 97.5), axis=0)
    print("Primary repeat, return, new:", *sum((value[2] for value in results.values()), np.zeros(3, dtype=int)))
    print("Primary equal-date losses:", *[f"{x:.6f}" for x in loss])
    print("End gains over pooled/personal/onset:", *[f"{x:.6f}" for x in gains.mean(axis=0)])
    print("Date-bootstrap lower/upper bounds:", intervals)
    omission = np.min((gains.sum(axis=0) - gains) / (len(values) - 1), axis=1) if len(values) > 1 else np.array([np.nan])
    print("Worst comparator gain after one-date omissions:", np.min(omission), np.max(omission))
    if "2015-03-02" in eligible:
        print("Worst comparator gain without March 2:", omission[list(eligible).index("2015-03-02")])
    return eligible, support, float(np.min(gains.mean(axis=0))), np.min(intervals) > 0 and np.min(omission) > 0




def permute_runs(segment, rng):
    runs = [list(run) for _, run in groupby(segment, key=lambda mark: mark.role)]
    lengths = [len(run) for run in runs]
    by_role = defaultdict(list)
    for index in range(1, len(runs) - 1):
        by_role[runs[index][0].role].append(index)
    for slots in by_role.values():
        for slot, length in zip(slots, rng.permutation([lengths[i] for i in slots]), strict=True):
            lengths[slot] = int(length)
    roles = [run[0].role for run, length in zip(runs, lengths, strict=True) for _ in range(length)]
    return [replace(mark, role=role) for mark, role in zip(segment, roles, strict=True)]


def rotate_gaps(segment, rng):
    by_role = defaultdict(list)
    for mark in segment:
        by_role[mark.role].append(mark)
    shuffled = []
    for track in by_role.values():
        starts = [mark.start for mark in track]
        gaps = [right - left for left, right in zip(starts, starts[1:])]
        if gaps:
            offset = int(rng.integers(len(gaps)))
            order = gaps[offset:] + gaps[:offset]
            starts = accumulate(order, initial=starts[0])
        shuffled.extend(replace(mark, start=start) for mark, start in zip(track, starts, strict=True))
    return shuffled


def controls(groups, fits, eligible, observed, transform):
    rng = np.random.default_rng(1288)
    null = []
    for _ in range(199):
        transformed = [(day, part) for day, segment in groups if day in eligible
                       for part in segments(transform(segment, rng), Counter())]
        report = evaluate(design(transformed), fits)
        if all(day in report and report[day][3] is not None for day in eligible):
            loss = np.mean([report[day][3] for day in eligible], axis=0)
            null.append(float(min(loss[:3]) - loss[3]))
    tail = (1 + sum(gain >= observed for gain in null)) / (1 + len(null))
    print(f"{transform.__name__}: {len(null)}/199 usable, upper tail {tail:.6f}")
    return len(null) >= 180 and tail <= .05


def injection(fits):
    steps = list(map(Decimal, ("1.3", "1.6", "2.3", "2.6", "3.2", "4.2")))
    passed = []
    for strength in (0, 1):
        rng = np.random.default_rng(1288)
        world = []
        for day in sorted(fits)[:8]:
            segment = []
            start = Decimal(0)
            for index in range(400):
                if index < 4:
                    role = 1 + index % 2
                else:
                    _, own, _, end, last, other = features(segment, start)
                    logit = np.dot(own, fits[day][1]) + strength * end
                    role = other if rng.random() < sigmoid(logit) else last
                segment.append(Mark(index, start, Decimal(".8"), role))
                start += steps[index % len(steps)]
            world.append((day, segment))
        values = design(world)
        simulated = evaluate(values, fit(values))
        loss = np.mean([item[1] for item in simulated.values()], axis=0)
        gain = min(loss[1:3]) - loss[3]
        print(f"Synthetic increment {strength}, gain over both comparators {gain:.6f}")
        passed.append(gain > .01 if strength else gain <= .01)
    return all(passed)


def analyse(args):
    for first in (False, True):
        records = read_marks(args.dialogues, args.retag, first)
        groups = prepared(records)
        if sum(count["clock disagreements"] >= 10 for count in census(records).values()) < 5:
            continue
        design_rows = design(groups, mutations=not first)
        fits = fit(design_rows)
        print("Sensitivity conditional scores" if first else "Primary conditional scores")
        if args.misses and not first:
            with args.misses.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.writer(stream, lineterminator="\n")
                writer.writerow(["date", "source line", "actual", "pooled", "personal", "onset", "end"])
                results = evaluate(design_rows, fits, writer)
        else:
            results = evaluate(design_rows, fits)
        eligible, support, gain, robustness = summary(results)
        if first:
            continue
        powered = injection(fits)
        nulls = [controls(groups, fits, eligible, gain, method)
                 for method in (permute_runs, rotate_gaps)] if eligible else []
        if support < 5 or not powered or len(nulls) != 2:
            print("INCONCLUSIVE: support or synthetic discrimination gate failed")
        elif gain < .01 or not robustness or not all(nulls):
            print("UNSUPPORTED: end-relative gain missed the prespecified comparisons")
        else:
            print("SUPPORTED: exploratory gain for annotation labels")



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", type=Path, required=True)
    parser.add_argument("--retag", type=Path, required=True)
    parser.add_argument('--census-only', action='store_true')
    parser.add_argument('--misses', type=Path)
    args = parser.parse_args()
    fields = ["selected marks", "invalid", "tied", "gap breaks", "insufficient prefix",
              "overlap or touch", "eligible", "clock disagreements"]
    for first in (False, True):
        records = read_marks(args.dialogues, args.retag, first)
        counts = census(records)
        print("First tag" if first else "Most rows per date")
        print("date | " + " | ".join(fields))
        for day, row in sorted(counts.items()):
            print(day, *[row[field] for field in fields], sep=" | ")
        total = sum(counts.values(), Counter())
        print("total", *[total[field] for field in fields], sep=" | ")
        print("Excluded overlaps/touches by repeat/return/new:",
              *(total[f"excluded {category}"] for category in ("repeat", "return", "new")))
        supported = sum(row["clock disagreements"] >= 10 for row in counts.values())
        print(f"Dates with at least 10 clock disagreements: {supported}/5 required")
        if not first and supported < 5:
            print("INCONCLUSIVE BEFORE FITTING. The primary support floor is unreachable.")


    if not args.census_only:
        analyse(args)


if __name__ == "__main__":
    main()
