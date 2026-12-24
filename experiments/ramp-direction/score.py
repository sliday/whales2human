"""Frozen within-release buzz ramp comparison. Requires NumPy."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

DSWP = "dswp/buzz_events.csv"
CETI = "ceti2024/buzz_features.csv"
CLICKS = "dswp/buzz_clicks.csv"
DIGESTS = {
    DSWP: "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a",
    CLICKS: "1b5244e499b29724b8c09d80d9061bd679816ea4fe9249227715401bb5c26b75",
    CETI: "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27",
}


def load(path):
    with path.open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def number(row, column):
    try:
        return float(row[column])
    except ValueError:
        return math.nan


def measurements(row, speed):
    duration, count, median, peak = [
        number(row, column) for column in (
            "buzz_duration_s", "n_clicks", "median_click_rate_hz", "max_click_rate_hz",
        )
    ]
    ramp = number(row, "ramp_up_duration_s")
    direction = number(row, "vertical_direction_before")
    velocity = number(row, speed)
    acoustics = (duration, count, median, peak)
    if not (all(math.isfinite(x) and x > 0 for x in acoustics)
            and 0 <= ramp <= duration and abs(direction) == 1
            and math.isfinite(velocity)):
        return None
    return ramp / duration, (direction, velocity, abs(velocity), *map(math.log, acoustics))


@dataclass(frozen=True)
class Case:
    row: int
    group: str
    dive: tuple
    order: int
    baseline: tuple
    ramp: float
    during: float
    outcome: int


def collect(rows, is_dswp):
    deployment = "deployment_id" if is_dswp else "unit_id"
    group_col = "individual_id" if is_dswp else deployment
    pre = "pre_buzz_vertical_velocity_m_s" if is_dswp else "pre_buzz_vertical_speed_mps"
    during = "avg_vertical_speed_m_s" if is_dswp else "vertical_speed_mps"
    exclusions = Counter()
    keys = defaultdict(list)
    for row_id, row in enumerate(rows, 1):
        order = number(row, "buzz_order_in_dive")
        dive = row[deployment], row["dive_id"]
        if not (all(x.strip() for x in dive) and row[group_col].strip()
                and order.is_integer() and order > 0):
            exclusions["invalid key"] += 1
            continue
        keys[(*dive, int(order))].append((row_id, row))
    cases = []
    for key, entries in keys.items():
        if len(entries) != 1:
            exclusions["duplicate key"] += len(entries)
            continue
        row_id, current = entries[0]
        order = key[-1]
        previous = keys.get((*key[:2], order - 1), ())
        if len(previous) != 1 or previous[0][1][group_col] != current[group_col]:
            exclusions["no unique compatible predecessor"] += 1
            continue
        a, b = measurements(previous[0][1], pre), measurements(current, pre)
        if a is None or b is None:
            exclusions["incomplete predictor"] += 1
            continue
        after = number(current, "vertical_direction_after")
        if abs(after) != 1:
            exclusions["unavailable after direction"] += 1
            continue
        cases.append(Case(row_id, current[group_col], key[:2], order,
                          (math.log1p(order), a[0], *a[1], *b[1]), b[0],
                          number(current, during), int(b[1][0] != after)))
    return sorted(cases, key=lambda case: case.row), exclusions


def ridge(x, y, weights):
    center = weights @ x
    scale = np.sqrt(weights @ (x - center)**2)
    scale[scale == 0] = 1
    z = (x - center) / scale
    penalty = 0.01 * np.eye(z.shape[1])
    slope = np.linalg.solve(z.T @ (weights[:, None] * z) + penalty, z.T @ (weights * y))
    return weights @ y, center, scale, slope


def predict(model, values):
    intercept, center, scale, slope = model
    return intercept + ((values - center) / scale) @ slope


def grouped_fit(cases, stronger=False):
    groups = np.array([case.group for case in cases])
    y = np.array([case.outcome for case in cases], dtype=float)
    level, counts = np.unique(groups, return_counts=True)
    x = np.array([case.baseline for case in cases])
    if stronger:
        x = np.column_stack((x, [case.during for case in cases]))
    ramp = np.array([case.ramp for case in cases])
    full = np.column_stack((x, ramp))
    group_sizes = dict(zip(level, counts))
    weights = np.array([1 / group_sizes[group] for group in groups])
    predictions = np.zeros((len(cases), 3))
    unbounded = np.zeros(len(cases))
    ramp_weight = np.zeros(len(cases))
    slopes = []
    for group in level:
        test = groups == group
        train = ~test
        w = weights[train] / (len(level) - 1)
        base_model = ridge(x[train], y[train], w)
        full_model = ridge(full[train], y[train], w)
        unbounded[test] = predict(full_model, full[test])
        ramp_weight[test] = full_model[3][-1] / full_model[2][-1]
        slopes.append((group, float(full_model[3][-1])))
        predictions[test, 0] = base_model[0]
        predictions[test, 1] = predict(base_model, x[test])
        predictions[test, 2] = unbounded[test]
    predictions = np.clip(predictions, 0, 1)
    loss = (predictions - y[:, None])**2
    group_loss = {str(group): loss[groups == group].mean(axis=0) for group in level}
    gain = loss[:, 1] - loss[:, 2]
    equal = np.mean(list(group_loss.values()), axis=0)
    return {
        "groups": level, "sample_groups": groups, "y": y, "weights": weights,
        "predictions": predictions, "slopes": slopes, "equal": equal, "loss": loss,
        "gain": gain, "group_loss": group_loss, "unbounded": unbounded,
        "ramp_weight": ramp_weight, "ramp": ramp,
    }


def rotation(cases, fit):
    by_dive = defaultdict(list)
    for i, case in enumerate(cases):
        by_dive[case.dive].append(i)
    rng = np.random.Generator(np.random.PCG64(5327))
    rotated = np.zeros(1999)
    movable = 0
    for _, indices in sorted(by_dive.items()):
        ix = np.array(sorted(indices, key=lambda i: cases[i].order))
        size = len(ix)
        offsets = rng.integers(0, size, size=len(rotated))
        shifted = fit["ramp"][ix][(np.arange(size) - offsets[:, None]) % size]
        prediction = fit["unbounded"][ix] + fit["ramp_weight"][ix] * (shifted - fit["ramp"][ix])
        loss = (np.clip(prediction, 0, 1) - fit["y"][ix])**2
        rotated += loss @ fit["weights"][ix] / len(fit["groups"])
        movable += size if size > 1 else 0
    ties_or_better = int(np.count_nonzero(fit["equal"][1] - rotated >=
                                         (fit["equal"][1] - fit["equal"][2]) - 1e-12))
    return movable, ties_or_better


def audit(rows, clicks_path):
    by_event = defaultdict(list)
    with clicks_path.open(newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            by_event[row["event_id"]].append((int(row["click_index"]),
                                               float(row["click_time_from_buzz_start_s"])))
    result = Counter()
    result["extra click event keys"] = len(by_event.keys() - {r["event_id"] for r in rows})
    for row in rows:
        marks = by_event[row["event_id"]]
        result["missing or count mismatch"] += not marks or len(marks) != number(row, "n_clicks")
        result["nonconsecutive indices"] += any(index != j for j, (index, _) in enumerate(marks, 1))
        result["nonincreasing times"] += any(not left[1] < right[1] for left, right in zip(marks, marks[1:]))
        boundary = number(row, "plateau_start_s") - number(row, "buzz_start_s")
        result["ramp boundary mismatch"] += not abs(boundary - number(row, "ramp_up_duration_s")) <= 1e-6
    result["click_rows"] = sum(map(len, by_event.values()))
    return dict(result)


def summarize(cases, fit, stronger):
    gains = np.array([values[1] - values[2] for values in fit["group_loss"].values()])
    count = len(gains)
    rng = np.random.Generator(np.random.PCG64(5326))
    bootstrap = gains[rng.integers(0, count, size=(10000, count))].mean(axis=1)
    interval = np.quantile(bootstrap, (0.025, 0.975), method="linear")
    omissions = (gains.sum() - gains) / (count - 1)
    movable, sham_count = rotation(cases, fit)
    gain = float(gains.mean())
    weighted = fit["gain"] * fit["weights"] / count
    help_index, harm_index = np.argmax(weighted), np.argmin(weighted)
    sign_count = sum(coefficient > 0 for _, coefficient in fit["slopes"])
    base, full = fit["equal"][1:]
    movement_gain = float(stronger["equal"][1] - stronger["equal"][2])
    y = fit["y"]
    persistence = float(fit["weights"] @ y / count)
    supported = len(cases) >= 150 and count >= 8 and len(set(y)) == 2
    passes = (gain >= 0.01 * base and interval[0] > 0 and min(omissions) > 0
              and full < min(fit["equal"][0], persistence) and movement_gain > 0
              and sign_count > count / 2 and sham_count + 1 <= 100)
    verdict = ("promising" if passes else "failed" if gain <= 0 or sign_count <= count / 2
               else "inconclusive") if supported else "inconclusive"
    return {
        "cases": len(cases), "dives": len({case.dive for case in cases}), "reversals": int(y.sum()),
        "equal": fit["equal"].tolist(), "pooled": fit["loss"].mean(axis=0).tolist(),
        "persistence": persistence, "verdict": verdict, "gain": gain,
        "gain_interval": interval.tolist(), "positive_slopes": sign_count,
        "helped": int(np.count_nonzero(fit["gain"] > 0)),
        "harmed": int(np.count_nonzero(fit["gain"] < 0)),
        "movable_cases": movable, "rotation_exceedances": sham_count, "rotation_p": (sham_count + 1)/2000,
        "stronger_cases": len(stronger["y"]), "stronger_equal": stronger["equal"].tolist(),
        "extremes": [
            {"row": cases[i].row, "outcome": cases[i].outcome, "weighted_gain": float(weighted[i]),
             "predictions": fit["predictions"][i].tolist()}
            for i in (help_index, harm_index)
        ],
        "groups": [
            {"id": group, "cases": int(np.count_nonzero(fit["sample_groups"] == group)),
             "equal": fit["group_loss"][group].tolist(), "omission": float(omission), "slope": slope}
            for (group, slope), omission in zip(fit["slopes"], omissions)
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--cases", type=Path, help="optional private row-level comparison CSV")
    args = parser.parse_args()
    for csv_file, expected in DIGESTS.items():
        if hashlib.sha256((args.data / csv_file).read_bytes()).hexdigest() != expected:
            parser.error(f"input digest differs: {csv_file}")
    outputs = {}
    case_rows = []
    for path in (DSWP, CETI):
        rows = load(args.data / path)
        cases, exclusions = collect(rows, path == DSWP)
        fit = grouped_fit(cases)
        movement_cases = [case for case in cases if math.isfinite(case.during)]
        stronger = grouped_fit(movement_cases, stronger=True)
        report = summarize(cases, fit, stronger)
        report["excluded"] = dict(exclusions)
        if path == DSWP:
            report["click_audit"] = audit(rows, args.data / CLICKS)
        outputs[path] = report
        case_rows.extend((path, case.row, case.outcome, *pred, *loss) for case, pred, loss
                         in zip(cases, fit["predictions"], fit["loss"]))
    if args.cases:
        with args.cases.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(("release", "data_row", "change", "prevalence", "baseline",
                             "added", "prevalence_error", "baseline_error", "added_error"))
            writer.writerows(case_rows)
    print(json.dumps(outputs, indent=2))


if __name__ == "__main__":
    main()
