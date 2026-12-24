#!/usr/bin/env python3
"""Frozen date-held vs unit-held coda type timing comparison (S01)."""
import argparse
import csv
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

SHA256 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
BOOTSTRAPS = 10_000
SEED = 16


def load(path):
    blob = Path(path).read_bytes()
    digest = hashlib.sha256(blob).hexdigest()
    if digest != SHA256:
        raise ValueError(f"S01 digest mismatch: {digest}")
    rows = []
    seen = set()
    counts = Counter(raw=0)
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            counts["raw"] += 1
            ident = r.get("codaNUM2018", "")
            if not ident or ident in seen:
                raise ValueError(f"missing or duplicate codaNUM2018 at source line {line}")
            seen.add(ident)
            try:
                day = datetime.strptime(r["Date"].replace("/", "-"), "%d-%m-%Y").date()
            except (KeyError, ValueError, AttributeError) as e:
                raise ValueError(f"invalid day-first Date at source line {line}") from e
            if not 2005 <= day.year <= 2012:
                counts["other_year"] += 1
                continue
            unit = r.get("Unit", "")
            if not unit or unit == "ZZZ":
                counts["unknown_unit"] += 1
                continue
            try:
                if int(r.get("nClicks", "")) != 5:
                    counts["not_five_clicks"] += 1
                    continue
            except (TypeError, ValueError):
                counts["not_five_clicks"] += 1
                continue
            label = r.get("CodaType", "")
            if not label or "NOISE" in label.upper():
                counts["invalid_type"] += 1
                continue
            try:
                gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, 5))
            except (KeyError, TypeError, ValueError):
                counts["invalid_gaps"] += 1
                continue
            if any(not math.isfinite(x) or x <= 0 for x in gaps):
                counts["invalid_gaps"] += 1
                continue
            # T-1663 treats F and U as one social unit; retain only their shared fold.
            social_unit = "F+U" if unit in ("F", "U") else unit
            feature = tuple(math.log(x * 1000.0) for x in gaps)
            rows.append({"id": ident, "day": day, "unit": social_unit,
                         "label": label, "x": feature})
            counts["eligible"] += 1
    return rows, counts, digest


def train_sample(items, k):
    return sorted(items, key=lambda x: (
        hashlib.sha256(("w2h-dominica-unit-date-v1|" + x["id"]).encode("utf-8")).hexdigest(),
        x["id"]))[:k]


def centroid(sample):
    return tuple(sum(row["x"][j] for row in sample) / len(sample) for j in range(4))


def predict(x, centers):
    return min(centers, key=lambda label: (
        sum((x[j] - centers[label][j]) ** 2 for j in range(4)), label))


def preflight(rows):
    """Check the frozen support floors without making a prediction."""
    cells = defaultdict(list)
    for row in rows:
        cells[(row["unit"], row["day"])].append(row)
    supported_units, supported_days, supported_types = set(), set(), set()
    supported_rows = excluded_rows = 0
    for (unit, day), test in cells.items():
        date_pool = Counter(r["label"] for r in rows if r["day"] != day)
        unit_pool = Counter(r["label"] for r in rows if r["day"] != day and r["unit"] != unit)
        classes = {t for t in date_pool.keys() & unit_pool.keys()
                   if date_pool[t] >= 5 and unit_pool[t] >= 5}
        selected = [r for r in test if r["label"] in classes]
        if selected:
            supported_units.add(unit)
            supported_days.add(day)
            supported_types.update(r["label"] for r in selected)
            supported_rows += len(selected)
        excluded_rows += len(test) - len(selected)
    report = {"cells": len(cells), "dates": len(supported_days),
              "units": len(supported_units), "types": len(supported_types),
              "supported_test_codas": supported_rows,
              "unsupported_test_codas": excluded_rows}
    if report["dates"] < 30 or report["units"] < 5 or report["types"] < 3:
        raise ValueError(f"frozen support floor failed before scoring: {report}")
    return report


def run(rows):
    cells = defaultdict(list)
    for row in rows:
        cells[(row["unit"], row["day"])].append(row)
    cell_results = []
    exclusion = Counter()
    candidate_hist = Counter()
    for (unit, day), test in sorted(cells.items(), key=lambda z: (z[0][1], z[0][0])):
        date_pool = [r for r in rows if r["day"] != day]
        unit_pool = [r for r in rows if r["day"] != day and r["unit"] != unit]
        date_by_type = defaultdict(list)
        unit_by_type = defaultdict(list)
        for r in date_pool:
            date_by_type[r["label"]].append(r)
        for r in unit_pool:
            unit_by_type[r["label"]].append(r)
        candidate = sorted(t for t in set(date_by_type) & set(unit_by_type)
                           if len(date_by_type[t]) >= 5 and len(unit_by_type[t]) >= 5)
        candidate_hist[len(candidate)] += 1
        if not candidate:
            for r in test:
                exclusion[r["label"]] += 1
            continue
        date_centers, unit_centers = {}, {}
        for label in candidate:
            k = min(20, len(date_by_type[label]), len(unit_by_type[label]))
            assert k >= 5
            date_centers[label] = centroid(train_sample(date_by_type[label], k))
            unit_centers[label] = centroid(train_sample(unit_by_type[label], k))
        supported = defaultdict(list)
        for r in test:
            if r["label"] in date_centers:
                supported[r["label"]].append(r)
            else:
                exclusion[r["label"]] += 1
        if not supported:
            continue
        type_scores = []
        for label, examples in sorted(supported.items()):
            a = sum(predict(r["x"], date_centers) == label for r in examples) / len(examples)
            b = sum(predict(r["x"], unit_centers) == label for r in examples) / len(examples)
            type_scores.append((label, len(examples), a, b))
        cell_results.append({"unit": unit, "day": day, "n": sum(x[1] for x in type_scores),
                             "excluded": len(test) - sum(x[1] for x in type_scores),
                             "types": len(type_scores),
                             "date_acc": sum(x[2] for x in type_scores) / len(type_scores),
                             "unit_acc": sum(x[3] for x in type_scores) / len(type_scores),
                             "candidate": len(candidate)})
    if not cell_results:
        raise ValueError("no supported test cells")
    by_day = defaultdict(list)
    by_unit = defaultdict(list)
    for c in cell_results:
        by_day[c["day"]].append(c)
        by_unit[c["unit"]].append(c)
    day_results = []
    for day in sorted(by_day):
        cs = by_day[day]
        da = sum(c["date_acc"] for c in cs) / len(cs)
        ua = sum(c["unit_acc"] for c in cs) / len(cs)
        day_results.append({"date": day.isoformat(), "cells": len(cs),
                            "n_scored": sum(c["n"] for c in cs),
                            "n_excluded": sum(c["excluded"] for c in cs),
                            "types_mean": sum(c["types"] for c in cs) / len(cs),
                            "date_held": da, "unit_held": ua, "difference": da - ua})
    effect = sum(d["difference"] for d in day_results) / len(day_results)
    rng = random.Random(SEED)
    diffs = [d["difference"] for d in day_results]
    boot = sorted(sum(diffs[rng.randrange(len(diffs))] for _ in diffs) / len(diffs)
                  for _ in range(BOOTSTRAPS))
    lo, hi = boot[int(0.025 * (BOOTSTRAPS - 1))], boot[int(0.975 * (BOOTSTRAPS - 1))]
    unit_results = []
    for unit in sorted(by_unit):
        cs = by_unit[unit]
        unit_results.append({"unit": unit, "cells": len(cs), "n_scored": sum(c["n"] for c in cs),
                             "date_held": sum(c["date_acc"] for c in cs) / len(cs),
                             "unit_held": sum(c["unit_acc"] for c in cs) / len(cs),
                             "difference": sum(c["date_acc"] - c["unit_acc"] for c in cs) / len(cs)})
    loo = []
    for unit in sorted(by_unit):
        remaining = [c for c in cell_results if c["unit"] != unit]
        rem_days = defaultdict(list)
        for c in remaining:
            rem_days[c["day"]].append(c["date_acc"] - c["unit_acc"])
        day_delta = [sum(v) / len(v) for v in rem_days.values()]
        loo.append({"unit_left_out": unit, "dates": len(day_delta),
                    "difference": sum(day_delta) / len(day_delta)})
    return {"cell_results": cell_results, "date_results": day_results,
            "unit_results": unit_results, "effect": effect, "ci95": [lo, hi],
            "loo": loo, "candidate_count_histogram": dict(sorted(candidate_hist.items())),
            "excluded_by_type": dict(sorted(exclusion.items()))}


def write_outputs(result, counts, digest, support, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    with (outdir / "date_scores.csv").open("w", encoding="utf-8", newline="") as f:
        fields = ("date", "cells", "n_scored", "n_excluded", "types_mean",
                  "date_held", "unit_held", "difference")
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for row in result["date_results"]:
            w.writerow({k: (f"{row[k]:.12g}" if isinstance(row[k], float) else row[k]) for k in fields})
    with (outdir / "unit_scores.csv").open("w", encoding="utf-8", newline="") as f:
        fields = ("unit", "cells", "n_scored", "date_held", "unit_held", "difference")
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for row in result["unit_results"]:
            w.writerow({k: (f"{row[k]:.12g}" if isinstance(row[k], float) else row[k]) for k in fields})
    summary = {"input_sha256": digest, "metric": "date-balanced macro accuracy: type macro within cell, cells equally within date, dates equally overall", "eligibility": dict(counts), "preflight_support": support,
               "cells": len(result["cell_results"]), "dates": len(result["date_results"]),
               "units": len(result["unit_results"]), "scored_codas": sum(x["n"] for x in result["cell_results"]),
               "excluded_codas": sum(x["excluded"] for x in result["cell_results"]),
               "date_held": sum(x["date_held"] for x in result["date_results"]) / len(result["date_results"]),
               "unit_held": sum(x["unit_held"] for x in result["date_results"]) / len(result["date_results"]),
               "difference": result["effect"], "bootstrap_95": result["ci95"],
               "bootstrap_replicates": BOOTSTRAPS, "bootstrap_seed": SEED,
               "candidate_count_histogram": result["candidate_count_histogram"],
               "unsupported_test_labels_by_type": result["excluded_by_type"],
               "leave_one_unit_out": result["loo"]}
    (outdir / "summary.json").write_bytes((json.dumps(summary, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", type=Path)
    ap.add_argument("--out", type=Path, default=Path("experiments/dominica-unit-date-transfer"))
    args = ap.parse_args()
    rows, counts, digest = load(args.input)
    support = preflight(rows)
    result = run(rows)
    summary = write_outputs(result, counts, digest, support, args.out)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
