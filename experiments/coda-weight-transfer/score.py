"""Score the frozen five-click weight transfer comparison."""
import argparse
import csv
import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path

DIGESTS = {
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}
WEIGHTS = tuple(i / 8 for i in range(9))
CONFIGS = ("local", "import", "fixed")


@dataclass(frozen=True)
class Coda:
    number: int
    date: str
    label: str
    gaps: tuple
    features: tuple

    @property
    def fold(self):
        return int(hashlib.sha256(self.date.encode("ascii")).hexdigest(), 16) % 5


def recorded_date(row, source):
    if source == "S01":
        match = re.fullmatch(r"([0-9]{1,2})([/\-])([0-9]{1,2})\2([0-9]{4})", row["Date"])
        if not match:
            raise ValueError
        day, _, month, year = match.groups()
        return date(int(year), int(month), int(day))
    text = row["date"]
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        raise ValueError
    parsed = date.fromisoformat(text)
    if parsed.year != int(row["year"]):
        raise ValueError
    return parsed


def load(path, source):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGESTS[source]:
        raise ValueError(f"{source} SHA-256 does not match the plan")
    counts = Counter()
    codas = []
    count_key, type_key = ("nClicks", "CodaType") if source == "S01" else ("nclicks", "coda_type")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), 2):
            counts["input"] += 1
            try:
                if int(row[count_key]) != 5:
                    raise ValueError
            except ValueError:
                counts["other_count"] += 1
                continue
            try:
                day = recorded_date(row, source).isoformat()
            except ValueError:
                counts["uncertain_date"] += 1
                continue
            label = row[type_key].strip()
            if label.upper() in {"", "NA", "N/A", "#N/A"} or "NOISE" in label.upper():
                counts["unclassified"] += 1
                continue
            try:
                gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, 5))
                if not all(gap.is_finite() and gap >= Decimal("0.015") for gap in gaps):
                    raise InvalidOperation
            except InvalidOperation:
                counts["bad_gaps"] += 1
                continue
            logs = tuple(math.log(gap) for gap in gaps)
            tempo = math.fsum(logs) / 4
            codas.append(Coda(number, day, label, gaps, (tempo, *(gap - tempo for gap in logs))))
    return codas, dict(counts)


def screen(codas):
    by_date = defaultdict(list)
    for coda in codas:
        by_date[coda.date].append(coda)
    retained = []
    conflicts = 0
    radius = Decimal("0.002")
    for rows in by_date.values():
        order = sorted(rows, key=lambda row: row.gaps[0])
        leaders = {row.number: row.number for row in rows}

        def root(number):
            while leaders[number] != number:
                leaders[number] = leaders[leaders[number]]
                number = leaders[number]
            return number

        for index, row in enumerate(order):
            for nearby in order[index + 1:]:
                if nearby.gaps[0] - row.gaps[0] > radius:
                    break
                if all(abs(x - y) <= radius for x, y in zip(row.gaps[1:], nearby.gaps[1:])):
                    leaders[root(nearby.number)] = root(row.number)
        clusters = defaultdict(list)
        for row in rows:
            clusters[root(row.number)].append(row)
        for group in clusters.values():
            retained.append(min(group, key=lambda row: row.number))
            conflicts += len({row.label for row in group}) > 1
    return sorted(retained, key=lambda row: row.number), conflicts


def make_library(folds, omitted):
    grouped = defaultdict(list)
    for fold, rows in enumerate(folds):
        if fold not in omitted:
            for row in rows:
                grouped[row.label].append(row)
    eligible = {
        label: rows for label, rows in sorted(grouped.items())
        if len(rows) >= 20 and len({row.date for row in rows}) >= 3
    }
    if len(eligible) < 2:
        raise ValueError(f"unsupported fit excluding folds {sorted(omitted)}: only {len(eligible)} labels")
    templates = {
        label: tuple(math.fsum(col) / len(rows) for col in zip(*(row.features for row in rows)))
        for label, rows in eligible.items()
    }
    size = sum(map(len, eligible.values()))
    scales = [
        max(0.01, math.sqrt(math.fsum(
            (row.features[i] - templates[label][i]) ** 2
            for label, rows in eligible.items() for row in rows
        ) / size))
        for i in range(5)
    ]
    return templates, scales


def predict(rows, templates, scales):
    for row in rows:
        distances = []
        for label, template in templates.items():
            squares = [((x - y) / s) ** 2 for x, y, s in zip(row.features, template, scales)]
            distances.append((squares[0], math.fsum(squares[1:]) / 4, label))
        predictions = tuple(
            min((weight * tempo + (1 - weight) * rhythm, label) for tempo, rhythm, label in distances)[1]
            for weight in WEIGHTS
        )
        yield row, predictions, row.label not in templates


def best_weight(predictions):
    by_date = defaultdict(lambda: [0] * 10)
    for row, labels, _ in predictions:
        counts = by_date[row.date]
        counts[0] += 1
        for i, label in enumerate(labels, 1):
            counts[i] += row.label == label
    return min(
        range(9),
        key=lambda i: (-sum(Fraction(n[i + 1], n[0]) for n in by_date.values()), abs(i - 4), i),
    )


def calibrate(codas):
    folds = [[] for _ in range(5)]
    if len({row.date for row in codas}) < 20:
        raise ValueError("unsupported catalogue: fewer than 20 scoring dates")
    for row in codas:
        folds[row.fold].append(row)
    if any(not rows for rows in folds):
        raise ValueError("unsupported catalogue: an outer fold is empty")
    outer = []
    local = []
    for fold, rows in enumerate(folds):
        outer.extend(predict(rows, *make_library(folds, {fold})))
        validation = (
            prediction for inner, queries in enumerate(folds) if inner != fold
            for prediction in predict(queries, *make_library(folds, {fold, inner}))
        )
        local.append(best_weight(validation))
    return outer, local, best_weight(outer)


def tally(outer, local, imported, miss_writer, group):
    dates = defaultdict(Counter)
    digest = hashlib.sha256()
    for row, grid, absent in sorted(outer, key=lambda item: item[0].number):
        names = (grid[local[row.fold]], grid[imported], grid[4])
        counts = dates[row.date]
        counts.update(n=1, absent=int(absent), varying=int(len(set(grid)) > 1))
        for key, name in zip(CONFIGS, names):
            counts[key] += int(name == row.label)
        digest.update(json.dumps([row.number, *names], ensure_ascii=True, separators=(",", ":")).encode("ascii") + b"\n")
        if miss_writer is not None and any(name != row.label for name in names):
            miss_writer.writerow((group, row.number, row.date, row.fold, row.label, int(absent), *names))
    return dict(sorted(dates.items())), digest.hexdigest()


def totals(days):
    result = Counter()
    for counts in days:
        result.update(counts)
    return dict(result)


def rates(days, represented=False):
    denominator = lambda day: day["n"] - day["absent"] if represented else day["n"]
    day_list = [day for day in days if denominator(day)]
    return {
        key: math.fsum(day[key] / denominator(day) for day in day_list) / len(day_list)
        for key in CONFIGS
    }


def percentile(sorted_values, q):
    position = q * (len(sorted_values) - 1)
    index = int(position)
    remainder = position - index
    return (1 - remainder) * sorted_values[index] + remainder * sorted_values[index + 1]


def interval(days, seed):
    penalties = [(day["local"] - day["import"]) / day["n"] for day in days]
    generator = random.Random(seed)
    means = sorted(
        math.fsum(generator.choices(penalties, k=len(penalties))) / len(penalties) for _ in range(19_999)
    )
    return [percentile(means, q) for q in (0.0125, 0.9875)]


def summarize(dates, seed, local, imported, exported, digest):
    largest = min(dates, key=lambda day: (-dates[day]["n"], day))
    days = list(dates.values())
    accuracy = rates(days)
    omission = rates(day for day_name, day in dates.items() if day_name != largest)
    return {
        "dates": len(dates),
        "total": totals(days),
        "folds": [totals(
            day for day_name, day in dates.items()
            if int(hashlib.sha256(day_name.encode("ascii")).hexdigest(), 16) % 5 == i
        ) for i in range(5)],
        "accuracy": accuracy,
        "represented_accuracy": rates(days, represented=True),
        "gains_vs_fixed": {key: accuracy[key] - accuracy["fixed"] for key in ("local", "import")},
        "penalty": accuracy["local"] - accuracy["import"],
        "interval": interval(days, seed),
        "largest_date": largest,
        "omission": omission,
        "omission_penalty": omission["local"] - omission["import"],
        "local_weights": [WEIGHTS[i] for i in local],
        "imported_weight": WEIGHTS[imported],
        "export_weight": WEIGHTS[exported],
        "predictions_sha256": digest,
    }


def evaluate(corpora, miss_writer=None):
    fitted = {source: calibrate(rows) for source, rows in corpora.items()}
    result = {}
    all_dates = {}
    for source, partner, seed in (("S01", "S02", 2601), ("S02", "S01", 2602)):
        outer, local, exported = fitted[source]
        imported = fitted[partner][2]
        days, digest = tally(outer, local, imported, miss_writer, source)
        all_dates[source] = days
        result[source] = summarize(days, seed, local, imported, exported, digest)
    return result, all_dates


def verdict(report):
    directions = report.values()
    if any(item["interval"][0] > 0.02 and item["omission_penalty"] > 0.02 for item in directions):
        return "bilateral portability falsified"
    if all(item["interval"][1] <= 0.02 and item["omission_penalty"] <= 0.02 for item in directions):
        useful = any(
            item["total"]["varying"] and all(
                group[key] - group["fixed"] >= 0.01
                for group in (item["accuracy"], item["omission"]) for key in ("local", "import")
            )
            for item in directions
        )
        return "useful portable tuning" if useful else "non-inferior, no demonstrated tuning benefit"
    return "inconclusive"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dominica", type=Path)
    parser.add_argument("pacific", type=Path)
    parser.add_argument("--misses", type=Path, help="optional private output containing row locators")
    parser.add_argument("--date-counts", type=Path, help="optional output giving per-date counts")
    args = parser.parse_args()
    raw = {}
    screened = {}
    audit = {}
    for source, path in (("S01", args.dominica), ("S02", args.pacific)):
        rows, counts = load(path, source)
        selected, conflicts = screen(rows)
        raw[source] = rows
        screened[source] = selected
        audit[source] = dict(counts, duplicate_exclusions=len(rows) - len(selected), conflicting_clusters=conflicts)
    if args.misses:
        with args.misses.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("source", "csv_record", "date", "fold", "label", "absent", *CONFIGS))
            primary, date_counts = evaluate(screened, writer)
    else:
        primary, date_counts = evaluate(screened)
    raw_result, _ = evaluate(raw)
    if args.date_counts:
        args.date_counts.write_bytes((json.dumps(date_counts, indent=2) + "\n").encode("utf-8"))
    print(json.dumps({
        "verdict": verdict(primary),
        "eligibility": audit,
        "screened": primary,
        "duplicates_retained": raw_result,
    }, indent=2))


if __name__ == "__main__":
    main()
