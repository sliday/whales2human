#!/usr/bin/env python3
"""Independent recount of the paired S01 date/unit prediction summary."""
import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

EXPECTED = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def read_source(p):
    if hashlib.sha256(p.read_bytes()).hexdigest() != EXPECTED:
        raise SystemExit("source digest mismatch")
    accepted, exclusions, ids = [], Counter(), set()
    for row in csv.DictReader(p.open(encoding="utf-8-sig", newline="")):
        exclusions["raw"] += 1
        key = row["codaNUM2018"]
        if not key or key in ids:
            raise SystemExit("codaNUM2018 is not unique")
        ids.add(key)
        day = datetime.strptime(row["Date"].replace("/", "-"), "%d-%m-%Y").date()
        if not 2005 <= day.year <= 2012:
            exclusions["other_year"] += 1
            continue
        unit = row["Unit"]
        if unit in ("", "ZZZ"):
            exclusions["unknown_unit"] += 1
            continue
        try:
            is_five = int(row["nClicks"]) == 5
        except (TypeError, ValueError):
            is_five = False
        if not is_five:
            exclusions["not_five_clicks"] += 1
            continue
        label = row["CodaType"]
        if not label or "NOISE" in label.upper():
            exclusions["invalid_type"] += 1
            continue
        try:
            raw = tuple(float(row[f"ICI{i}"]) for i in range(1, 5))
        except (ValueError, KeyError):
            exclusions["invalid_gaps"] += 1
            continue
        if not all(math.isfinite(v) and v > 0 for v in raw):
            exclusions["invalid_gaps"] += 1
            continue
        accepted.append(("F+U" if unit in ("F", "U") else unit, day, label,
                         key, tuple(math.log(v * 1000) for v in raw)))
        exclusions["eligible"] += 1
    return accepted, exclusions


def hash_order(key):
    return hashlib.sha256(("w2h-dominica-unit-date-v1|" + key).encode()).hexdigest()


def centers(pool, type_counts):
    answer = {}
    for label in sorted(type_counts):
        n = type_counts[label]
        if n < 5:
            continue
        ordered = sorted(pool[label], key=lambda r: (hash_order(r[3]), r[3]))
        k = min(20, n)
        answer[label] = tuple(sum(row[4][j] for row in ordered[:k]) / k for j in range(4))
    return answer


def classify(x, model):
    best_label, best_distance = None, None
    for label in sorted(model):
        distance = sum((x[j] - model[label][j]) ** 2 for j in range(4))
        if best_distance is None or (distance, label) < (best_distance, best_label):
            best_label, best_distance = label, distance
    return best_label


def recount(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row[0], row[1])].append(row)
    scored = []
    excluded = Counter()
    candidate_hist = Counter()
    raw_errors = [0, 0]
    changed = 0
    by_date_raw = defaultdict(lambda: [0, 0, 0, 0])
    representation = []
    no_cap_cells = []
    no_cap_errors = [0, 0]
    for (unit, day), test in sorted(groups.items(), key=lambda z: (z[0][1], z[0][0])):
        pool_date = [r for r in rows if r[1] != day]
        pool_unit = [r for r in rows if r[1] != day and r[0] != unit]
        by_date, by_unit = defaultdict(list), defaultdict(list)
        for r in pool_date:
            by_date[r[2]].append(r)
        for r in pool_unit:
            by_unit[r[2]].append(r)
        common = sorted(t for t in by_date.keys() & by_unit.keys()
                        if len(by_date[t]) >= 5 and len(by_unit[t]) >= 5)
        candidate_hist[len(common)] += 1

        def center(items, k):
            chosen = sorted(items, key=lambda z: (hash_order(z[3]), z[3]))[:k]
            return tuple(sum(z[4][j] for z in chosen) / k for j in range(4))

        date_model, unit_model, date_no_cap, unit_no_cap = {}, {}, {}, {}
        for label in common:
            n_date, n_unit = len(by_date[label]), len(by_unit[label])
            k = min(20, n_date, n_unit)
            date_rows = sorted(by_date[label], key=lambda z: (hash_order(z[3]), z[3]))[:k]
            date_model[label] = center(date_rows, k)
            unit_model[label] = center(by_unit[label], k)
            represented = sum(z[0] == unit for z in date_rows)
            representation.append(represented / k)
            kn = min(n_date, n_unit)
            date_no_cap[label] = center(by_date[label], kn)
            unit_no_cap[label] = center(by_unit[label], kn)

        seen_test = defaultdict(list)
        for r in test:
            if r[2] in date_model:
                seen_test[r[2]].append(r)
            else:
                excluded[r[2]] += 1
        if not seen_test:
            continue
        per_type, no_cap_type = [], []
        for label in sorted(seen_test):
            calls = seen_test[label]
            date_hits = unit_hits = 0
            for r in calls:
                pd = classify(r[4], date_model)
                pu = classify(r[4], unit_model)
                raw_errors[0] += pd != label
                raw_errors[1] += pu != label
                changed += pd != pu
                by_date_raw[day][0] += 1
                by_date_raw[day][1] += pd == label
                by_date_raw[day][2] += pu == label
                by_date_raw[day][3] += pd != pu
                date_hits += pd == label
                unit_hits += pu == label
                no_cap_errors[0] += classify(r[4], date_no_cap) != label
                no_cap_errors[1] += classify(r[4], unit_no_cap) != label
            per_type.append((date_hits / len(calls), unit_hits / len(calls), len(calls)))
            no_cap_type.append((
                sum(classify(r[4], date_no_cap) == label for r in calls) / len(calls),
                sum(classify(r[4], unit_no_cap) == label for r in calls) / len(calls)))
        scored.append((unit, day, sum(x[0] for x in per_type) / len(per_type),
                       sum(x[1] for x in per_type) / len(per_type), sum(x[2] for x in per_type)))
        no_cap_cells.append((unit, day, sum(x[0] for x in no_cap_type) / len(no_cap_type),
                             sum(x[1] for x in no_cap_type) / len(no_cap_type)))
    daily_cells = defaultdict(list)
    no_cap_daily_cells = defaultdict(list)
    for row in scored:
        daily_cells[row[1]].append(row)
    for row in no_cap_cells:
        no_cap_daily_cells[row[1]].append(row)
    totals = {}
    no_cap_totals = {}
    for day, cells in daily_cells.items():
        totals[day.isoformat()] = (
            len(cells), sum(x[4] for x in cells),
            sum(x[2] for x in cells) / len(cells),
            sum(x[3] for x in cells) / len(cells),
            sum(x[2] - x[3] for x in cells) / len(cells))
    for day, cells in no_cap_daily_cells.items():
        no_cap_totals[day.isoformat()] = sum(x[2] - x[3] for x in cells) / len(cells)
    ordered = [totals[d][4] for d in sorted(totals)]
    no_cap_ordered = [no_cap_totals[d] for d in sorted(no_cap_totals)]

    def interval(values, use_choices=False):
        rng = random.Random(16)
        samples = []
        for _ in range(10_000):
            draw = rng.choices(values, k=len(values)) if use_choices else [values[rng.randrange(len(values))] for _ in values]
            samples.append(sum(draw) / len(draw))
        samples.sort()
        return samples[int(.025 * 9999)], samples[int(.975 * 9999)]

    primary_effect = sum(ordered) / len(ordered)
    no_cap_effect = sum(no_cap_ordered) / len(no_cap_ordered)
    repr_sorted = sorted(representation)
    mid = len(repr_sorted) // 2
    repr_median = (repr_sorted[mid - 1] + repr_sorted[mid]) / 2 if len(repr_sorted) % 2 == 0 else repr_sorted[mid]
    primary_zero = sum(value == 0 for value in ordered)
    no_cap_zero = sum(value == 0 for value in no_cap_ordered)
    day = "2008-05-05"
    may = by_date_raw[next(d for d in by_date_raw if d.isoformat() == day)]
    may_cells = [x for x in scored if x[1].isoformat() == day]
    posthoc = {
        "primary_raw_errors_date_held": raw_errors[0],
        "primary_raw_errors_unit_held": raw_errors[1],
        "primary_changed_predictions": changed,
        "primary_pooled_call_gain_pp": (raw_errors[1] - raw_errors[0]) / sum(v[1] for v in totals.values()) * 100,
        "primary_zero_difference_dates": primary_zero,
        "primary_dates": len(ordered),
        "same_unit_centroids": len(representation),
        "same_unit_centroids_with_zero": sum(value == 0 for value in representation),
        "same_unit_representation_median": repr_median,
        "same_unit_representation_mean": sum(representation) / len(representation),
        "no_cap_errors_date_held": no_cap_errors[0],
        "no_cap_errors_unit_held": no_cap_errors[1],
        "no_cap_difference": no_cap_effect,
        "no_cap_bootstrap_95": interval(no_cap_ordered),
        "no_cap_zero_difference_dates": no_cap_zero,
        "choices_bootstrap_95_primary": interval(ordered, use_choices=True),
        "may_2008_05_05": {"n": may[0], "date_held_correct": may[1], "unit_held_correct": may[2],
                            "macro_difference": next(v[4] for d, v in totals.items() if d == day),
                            "types": dict(Counter(r[2] for r in rows if r[1].isoformat() == day)),
                            "omit_date_effect": (primary_effect * len(ordered) - next(v[4] for d, v in totals.items() if d == day)) / (len(ordered) - 1)}
    }
    return scored, totals, candidate_hist, excluded, posthoc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", type=Path)
    ap.add_argument("--out", type=Path, default=Path("experiments/dominica-unit-date-transfer"))
    a = ap.parse_args()
    rows, counts = read_source(a.input)
    cell, daily, candidate_hist, excluded, posthoc = recount(rows)
    summary = json.loads((a.out / "summary.json").read_text(encoding="utf-8"))
    listed = {}
    with (a.out / "date_scores.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f): listed[r["date"]] = r
    if len(daily) != len(listed): raise SystemExit("date count differs")
    for day, expected in daily.items():
        got = listed.get(day)
        if got is None: raise SystemExit(f"missing date {day}")
        numerical = (int(got["cells"]), int(got["n_scored"]), float(got["date_held"]),
                     float(got["unit_held"]), float(got["difference"]))
        if numerical[:2] != expected[:2] or any(abs(x-y) > 2e-11 for x,y in zip(numerical[2:],expected[2:])):
            raise SystemExit(f"date mismatch {day}: {numerical} != {expected}")
    diff = [v[4] for v in daily.values()]
    observed = sum(diff) / len(diff)
    date_acc = sum(v[2] for v in daily.values()) / len(daily)
    unit_acc = sum(v[3] for v in daily.values()) / len(daily)
    if abs(observed - summary["difference"]) > 2e-11:
        raise SystemExit("overall paired difference differs")
    if abs(date_acc - summary["date_held"]) > 2e-11 or abs(unit_acc - summary["unit_held"]) > 2e-11:
        raise SystemExit("overall accuracies differ")
    rng = random.Random(16)
    differences = [v[4] for _, v in sorted(daily.items())]
    replicates = sorted(sum(differences[rng.randrange(len(differences))]
                            for _ in differences) / len(differences) for _ in range(10_000))
    interval = (replicates[int(0.025 * 9_999)], replicates[int(0.975 * 9_999)])
    if any(abs(x-y) > 2e-11 for x, y in zip(interval, summary["bootstrap_95"])):
        raise SystemExit("date bootstrap interval differs")
    by_unit = defaultdict(list)
    for unit, day, da, ua, n in cell:
        by_unit[unit].append((da, ua, n))
    unit_file = {}
    with (a.out / "unit_scores.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f): unit_file[r["unit"]] = r
    if set(unit_file) != set(by_unit): raise SystemExit("per-unit rows differ")
    for unit, cells in by_unit.items():
        got = unit_file[unit]
        means = (sum(z[0] for z in cells) / len(cells),
                 sum(z[1] for z in cells) / len(cells),
                 sum(z[0] - z[1] for z in cells) / len(cells))
        if int(got["cells"]) != len(cells) or int(got["n_scored"]) != sum(z[2] for z in cells):
            raise SystemExit(f"per-unit counts differ for {unit}")
        if any(abs(float(got[k]) - v) > 2e-11 for k, v in zip(("date_held", "unit_held", "difference"), means)):
            raise SystemExit(f"per-unit metrics differ for {unit}")
    if dict(sorted(candidate_hist.items())) != {int(k): v for k, v in summary["candidate_count_histogram"].items()}:
        raise SystemExit("training-defined class counts differ")
    if dict(sorted(excluded.items())) != summary["unsupported_test_labels_by_type"]:
        raise SystemExit("unsupported test label exclusions differ")
    if counts["eligible"] != 3197 or len(cell) != 82 or len(daily) != 78:
        raise SystemExit("eligibility or fold count differs from structural recount")
    support = summary["preflight_support"]
    if (support["dates"], support["units"], support["types"], support["supported_test_codas"]) != (78, 10, 5, 3197):
        raise SystemExit("frozen support gate differs from structural recount")
    if sorted({r[0] for r in rows}) != ["A", "D", "F+U", "J", "K", "N", "P", "R", "T", "V"]:
        raise SystemExit("social-unit grouping differs")
    print(f"independent check passed: {counts['eligible']} rows, {len(cell)} paired cells, {len(daily)} dates")
    print(f"date-held {sum(v[2] for v in daily.values())/len(daily):.12g}; unit-held {sum(v[3] for v in daily.values())/len(daily):.12g}; difference {observed:.12g}")
    print(f"training-defined candidate classes/cell: {dict(sorted(candidate_hist.items()))}; unsupported test labels: {dict(sorted(excluded.items()))}")
    print("post-score review sensitivities (not frozen primary): " + json.dumps(posthoc, ensure_ascii=False, sort_keys=True))

if __name__ == "__main__": main()
