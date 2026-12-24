"""Score the frozen S23 previous-dive forecast in the repository plan."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
from math import fsum, isfinite, sqrt
from pathlib import Path
import random
from statistics import mean

HASH = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
GROUP = {
    "sw05_196a": "2005-196",
    "sw05_199a": "2005-199",
    "sw05_199b": "2005-199",
    "sw05_199c": "2005-199",
    "sw08_152a": "2008-152",
    "sw09_141a": "2009-141",
    "sw09_142a": "2009-142",
    "sw09_153a": "2009-153",
    "sw09_160a": "2009-160",
    "sw10_147a": "2010-147",
    "sw10_149a": "2010-149/150",
    "sw10_150a": "2010-149/150",
}


@dataclass(frozen=True)
class Minute:
    clock: float
    baseline: bool
    depth: float
    odba: float
    buzz: float


@dataclass(frozen=True)
class Event:
    tag: str
    index: int
    predictors: tuple
    target: int


def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return float("nan")


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("S23 SHA-256 mismatch")
    rows = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            tag = row["tagid"]
            timestamp = number(row["sfromtot"])
            if tag not in GROUP or not isfinite(timestamp):
                raise ValueError("Unknown tag or invalid elapsed clock")
            rows[tag].append(Minute(timestamp, row["experiment"] == "Baseline",
                                    number(row["depth"]), number(row["ODBA"]),
                                    number(row["buzz"])))
    for tag, minutes in rows.items():
        minutes.sort(key=lambda row: row.clock)
        if len(set(row.clock for row in minutes)) != len(minutes):
            raise ValueError(f"Duplicate timestamp for {tag}")
    return rows


def step(a, b):
    return abs(b.clock - a.clock - 60) <= 0.05


def covered(minutes):
    return (all(row.baseline for row in minutes)
            and all(step(a, b) for a, b in zip(minutes, minutes[1:])))


def deep(row):
    return isfinite(row.depth) and row.depth >= 100


def shallow(row):
    return isfinite(row.depth) and row.depth < 100


def history(minutes):
    return all(isfinite(row.odba) and row.buzz in (0, 1) for row in minutes)


def screen(tag, minutes):
    previous = None
    start = None
    for i, row in enumerate(minutes):
        if not deep(row):
            if start is not None:
                previous = start, i - 1
                start = None
            continue
        if start is not None and step(minutes[i - 1], row):
            continue
        if start is not None:
            previous = start, i - 1
        start = i
        if (i == 0 or not row.baseline or not shallow(minutes[i - 1])
                or not step(minutes[i - 1], row)):
            continue

        if previous is None:
            yield i, "prior_geometry", None
            continue
        p, q = previous
        if (p < 1 or q - p + 1 < 10 or not shallow(minutes[p - 1])
                or not 3 <= i - q <= 90 or i - 4 < p - 1
                or not all(shallow(old) for old in minutes[q + 1:i])
                or not covered(minutes[p - 1:i + 1])):
            yield i, "prior_geometry", None
            continue
        old = minutes[p:q + 1]
        recent = minutes[i - 4:i + 1]
        if not history(old) or not history(recent):
            yield i, "covariates", None
            continue
        outcome = minutes[i + 1:i + 11]
        if (len(outcome) != 10 or not covered(minutes[i:i + 11])
                or not all(future.buzz in (0, 1) for future in outcome)):
            yield i, "outcome_coverage", None
            continue
        features = (
            row.depth, row.depth - minutes[i - 2].depth,
            mean(m.odba for m in recent), sum(m.buzz for m in recent),
            len(old), max(m.depth for m in old), mean(m.odba for m in old),
            i - q - 1, mean(m.buzz for m in old),
        )
        yield i, "scored", Event(tag, i, features, int(sum(m.buzz for m in outcome)))


def solve(matrix, rhs):
    """Solve the positive definite ridge system by Cholesky factorization."""
    n = len(rhs)
    factor = [[0.0] * n for _ in rhs]
    for i in range(n):
        for j in range(i + 1):
            residual = matrix[i][j] - fsum(factor[i][k] * factor[j][k] for k in range(j))
            factor[i][j] = sqrt(residual) if i == j else residual / factor[j][j]
    middle = [0.0] * n
    for i in range(n):
        middle[i] = (rhs[i] - fsum(factor[i][j] * middle[j] for j in range(i))) / factor[i][i]
    answer = [0.0] * n
    for i in reversed(range(n)):
        answer[i] = (middle[i] - fsum(factor[j][i] * answer[j]
                                     for j in range(i + 1, n))) / factor[i][i]
    return answer


def forecast(train, test, count):
    pairs = [(event, 1 / len(group)) for group in train for event in group]
    total = len(train)
    targets = [(event.target, weight) for event, weight in pairs]
    intercept = fsum(value * weight for value, weight in targets) / total
    centers = [fsum(e.predictors[j] * w for e, w in pairs) / total for j in range(count)]
    spreads = [
        sqrt(fsum((e.predictors[j] - center) ** 2 * w for e, w in pairs) / total)
        if len({e.predictors[j] for e, _ in pairs}) > 1 else 0
        for j, center in enumerate(centers)
    ]

    def standardize(event):
        return [(value - center) / spread if spread else 0
                for value, center, spread in zip(event.predictors, centers, spreads)]

    design = [(standardize(event), event.target - intercept, weight) for event, weight in pairs]
    gram = [[fsum(x[i] * x[j] * w for x, _, w in design) + int(i == j)
             for j in range(count)] for i in range(count)]
    rhs = [fsum(x[j] * y * w for x, y, w in design) for j in range(count)]
    slopes = solve(gram, rhs)
    estimates = [min(10, max(0, intercept + fsum(a * b for a, b in zip(slopes, standardize(e)))))
                 for e in test]
    return estimates, slopes[-1], intercept


def evaluate(events, grouping):
    groups = defaultdict(list)
    for event in events:
        groups[grouping(event.tag)].append(event)
    summary = {}
    predictions = {}
    for name, test in sorted(groups.items()):
        train = [other for key, other in sorted(groups.items()) if key != name]
        baseline, _, intercept = forecast(train, test, 8)
        augmented, slope, _ = forecast(train, test, 9)
        errors_baseline = []
        errors_augmented = []
        for e, a, b in zip(test, baseline, augmented):
            err_a, err_b = abs(e.target - a), abs(e.target - b)
            errors_baseline.append(err_a)
            errors_augmented.append(err_b)
            predictions[e.tag, e.index] = (e.target, a, b, err_a, err_b)
        summary[name] = {
            "n": len(test), "rival": mean(errors_baseline), "augmented": mean(errors_augmented),
            "mean_only": mean(abs(e.target - intercept) for e in test), "slope": slope,
        }
        summary[name]["gain"] = summary[name]["rival"] - summary[name]["augmented"]
    return summary, predictions


def bootstrap(differences):
    rng = random.Random(20261223)
    n = len(differences)
    draws = sorted(mean(differences[rng.randrange(n)] for _ in range(n)) for _ in range(10000))
    return [draws[249], draws[9749]]


def run(path):
    minutes = load(path)
    events = []
    coverage = {}
    replay = {}
    for tag, rows in sorted(minutes.items()):
        counts = Counter()
        for index, reason, event in screen(tag, rows):
            counts[reason] += 1
            replay[tag, index] = [tag, GROUP[tag], index, reason]
            if event is not None:
                events.append(event)
        coverage[tag] = {
            "rows": len(rows), "entries": sum(counts.values()),
            **{reason: counts[reason] for reason in
               ("prior_geometry", "covariates", "outcome_coverage", "scored")},
        }
    grouped_coverage = defaultdict(Counter)
    for tag, counts in coverage.items():
        grouped_coverage[GROUP[tag]].update(counts)
    gap = [[tag, i, a.clock, b.clock] for tag, rows in sorted(minutes.items())
           for i, (a, b) in enumerate(zip(rows, rows[1:]), start=1) if not step(a, b)]

    summary = {"coverage": coverage, "grouped_coverage": dict(grouped_coverage), "steps": gap,
               "n": len(events), "targets": dict(sorted(Counter(e.target for e in events).items()))}
    names = sorted({GROUP[e.tag] for e in events})
    summary["groups"] = len(names)
    if len(names) >= 3:
        groups, scored = evaluate(events, GROUP.__getitem__)
        omissions = {
            name: mean(row["gain"] for row in evaluate(
                [e for e in events if GROUP[e.tag] != name], GROUP.__getitem__)[0].values())
            for name in names
        }
        by_year, _ = evaluate(events, lambda tag: GROUP[tag][:4])
        rival = mean(row["rival"] for row in groups.values())
        augmented = mean(row["augmented"] for row in groups.values())
        gain = rival - augmented
        percent = 100 * gain / rival if rival else None
        low, high = bootstrap([groups[name]["gain"] for name in names])
        year_gain = mean(row["gain"] for row in by_year.values())
        positive = sum(row["slope"] > 0 for row in groups.values())
        changes = [a - b for _, _, _, a, b in scored.values()]
        bigger = sum(change < -1e-9 for change in changes)
        smaller = sum(change > 1e-9 for change in changes)
        enough = len(events) >= 50 and len(names) >= 5 and len(summary["targets"]) >= 2
        passed = (enough and percent is not None and percent >= 5 and low > 0
                  and min(omissions.values()) > 0 and year_gain > 0 and 2 * positive > len(names))
        verdict = ("inconclusive" if not enough else "candidate" if passed
                   else "failed" if gain <= 0 else "insufficient_gain")
        summary.update(
            by_group=groups, omitted=omissions, by_year=by_year, year_gain=year_gain,
            rival=rival, augmented=augmented, gain=gain, percent=percent, interval=(low, high),
            mean_only=mean(row["mean_only"] for row in groups.values()),
            positive_slopes=positive, worse=bigger, better=smaller, ties=len(changes) - bigger - smaller,
            verdict=verdict,
        )
        for key, result in scored.items():
            replay[key].extend(result)
    else:
        summary["verdict"] = "inconclusive"
    return summary, list(replay.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", type=Path, help="Write private replay table to this path")
    parser.add_argument("--machine", action="store_true", help="Print summary and replay as JSON")
    args = parser.parse_args()
    summary, rows = run(args.csv)
    if args.details:
        with args.details.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(("tag", "group", "row", "decision", "target", "rival",
                             "augmented", "rival_abs_error", "augmented_abs_error"))
            writer.writerows(row + [""] * (9 - len(row)) for row in rows)
    print(json.dumps({"summary": summary, "rows": rows} if args.machine else summary,
                     indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
