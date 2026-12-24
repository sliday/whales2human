"""Independently rebuild exact-order pairs and verify the frozen ridge comparison."""
import argparse
from collections import Counter
import csv
from hashlib import file_digest
from itertools import groupby
import json
from math import isfinite, log, log1p
import os
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

FILES = (
    ("dswp/buzz_events.csv", "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a"),
    ("ceti2024/buzz_features.csv", "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27"),
    ("dswp/buzz_clicks.csv", "1b5244e499b29724b8c09d80d9061bd679816ea4fe9249227715401bb5c26b75"),
)


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        yield from csv.DictReader(source)


def floats(row, fields):
    return tuple(float(row[name]) if row[name].strip() else float("nan") for name in fields)


def reconstruct(path, dswp):
    tag, subject, pre, in_buzz = (
        ("deployment_id", "individual_id", "pre_buzz_vertical_velocity_m_s", "avg_vertical_speed_m_s")
        if dswp else ("unit_id", "unit_id", "pre_buzz_vertical_speed_mps", "vertical_speed_mps")
    )
    records = []
    fields = ("buzz_duration_s", "n_clicks", "median_click_rate_hz", "max_click_rate_hz")
    for i, row in enumerate(read_rows(path), 1):
        key = row[tag], row["dive_id"]
        order, = floats(row, ("buzz_order_in_dive",))
        if all(value.strip() for value in (*key, row[subject])) and order.is_integer() and order > 0:
            records.append((key, int(order), i, row))

    def preparation(row):
        quantities = floats(row, fields)
        duration = quantities[0]
        ramp, direction, speed = floats(row, ("ramp_up_duration_s", "vertical_direction_before", pre))
        if (all(isfinite(value) and value > 0 for value in quantities)
                and 0 <= ramp <= duration and direction in (-1, 1) and isfinite(speed)):
            return [direction, speed, abs(speed), *[log(value) for value in quantities]], ramp / duration
        return None

    cases = []
    for dive, records_iter in groupby(sorted(records), key=lambda record: record[0]):
        run = list(records_iter)
        frequencies = Counter(number for _, number, _, _ in run)
        for (_, previous, _, earlier), (_, order, i, later) in zip(run, run[1:]):
            if (order - previous != 1 or frequencies[order] != 1 or frequencies[previous] != 1
                    or earlier[subject] != later[subject]):
                continue
            left, right = preparation(earlier), preparation(later)
            after, = floats(later, ("vertical_direction_after",))
            if not left or not right or after not in (-1, 1):
                continue
            motion, = floats(later, (in_buzz,))
            controls = [log1p(order), left[1], *left[0], *right[0]]
            cases.append((i, later[subject], dive, order, controls, right[1], motion, int(after != right[0][0])))
    return sorted(cases)


def solve_predictions(design, target, group):
    """Fit centered and standardized columns via augmented least squares."""
    n, p = design.shape
    group_sizes = Counter(group)
    result = np.empty(n)
    affine_ramp = np.empty(n)
    slopes = []
    for held in sorted(group_sizes):
        omit = group == held
        keep = ~omit
        weights = np.array([1 / ((len(group_sizes) - 1) * group_sizes[g]) for g in group[keep]])
        center = np.average(design[keep], axis=0, weights=weights)
        delta = design - center
        scale = np.sqrt(np.average(delta[keep]**2, axis=0, weights=weights))
        standard = delta / np.where(scale > 0, scale, 1)
        training = np.column_stack((np.ones(keep.sum()), standard[keep]))
        ridge = np.column_stack((np.zeros(p), 0.1 * np.eye(p)))
        lhs = np.vstack((weights[:, None]**0.5 * training, ridge))
        rhs = np.r_[weights**0.5 * target[keep], np.zeros(p)]
        coef = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
        result[omit] = coef[0] + standard[omit] @ coef[1:]
        affine_ramp[omit] = coef[-1] / (scale[-1] or 1)
        slopes.append(coef[-1])
    return result, affine_ramp, np.array(slopes)


def calculate(cases, motion=False):
    row, groups, keys, order, controls, ramp, speed, outcomes = zip(*cases)
    group, ramp, target = np.asarray(groups), np.asarray(ramp), np.asarray(outcomes)
    controls = np.column_stack((controls, speed)) if motion else np.array(controls)
    base, _, _ = solve_predictions(controls, target, group)
    augmented, ramp_slope, slopes = solve_predictions(np.column_stack((controls, ramp)), target, group)
    forecasts = np.clip(np.column_stack((base, augmented)), 0, 1)
    squared = (forecasts - target[:, None])**2
    levels = sorted(set(group))
    by_group = np.array([squared[group == level].mean(axis=0) for level in levels])
    gain = by_group[:, 0] - by_group[:, 1]
    result = {"cases": len(row), "reversals": int(target.sum()), "loss": by_group.mean(axis=0),
              "gain": float(gain.mean()), "positive_slopes": int(sum(slopes > 0))}
    if not motion:
        sizes = Counter(group)
        w = np.array([1 / (len(levels) * sizes[g]) for g in group])
        sampled = np.random.Generator(np.random.PCG64(5326)).integers(
            len(levels), size=(10000, len(levels)))
        result["interval"] = np.percentile(gain[sampled].mean(axis=1), [2.5, 97.5])
        result["omissions"] = (gain.sum() - gain) / (len(gain) - 1)
        weighted = w * (squared[:, 0] - squared[:, 1])
        result["extreme_rows"] = [row[np.argmax(weighted)], row[np.argmin(weighted)]]
        draws = np.random.Generator(np.random.PCG64(5327))
        total_error = np.zeros(1999)
        ordered = sorted(range(len(keys)), key=lambda i: (keys[i], order[i]))
        for _, indices in groupby(ordered, key=lambda i: keys[i]):
            pick = np.array(list(indices))
            offsets = draws.integers(len(pick), size=len(total_error))
            rotation_rows = (np.arange(len(pick)) - offsets[:, None]) % len(pick)
            under_rotation = (augmented[pick] - ramp_slope[pick] * ramp[pick]
                              + ramp_slope[pick] * ramp[pick][rotation_rows])
            total_error += np.sum(w[pick] * (np.clip(under_rotation, 0, 1) - target[pick])**2, axis=1)
        result["rotation_exceedances"] = int(sum(total_error <= result["loss"][1] + 1e-12))
    return result, forecasts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--primary", type=Path, help="optional scorer JSON to compare")
    parser.add_argument("--cases", type=Path, help="optional private scorer CSV to compare row by row")
    args = parser.parse_args()
    expected = json.loads(args.primary.read_text(encoding="utf-8-sig")) if args.primary else {}
    case_rows = {(row["release"], int(row["data_row"])): row for row in read_rows(args.cases)} if args.cases else {}
    for name, digest in FILES:
        with (args.data / name).open("rb") as source:
            if file_digest(source, "sha256").hexdigest() != digest:
                parser.error(f"input digest differs: {name}")
    for index, (name, _) in enumerate(FILES[:2]):
        cases = reconstruct(args.data / name, index == 0)
        main_result, forecasts = calculate(cases)
        stronger, _ = calculate([row for row in cases if isfinite(row[6])], motion=True)
        if expected:
            report = expected[name]
            for key in ("cases", "reversals", "positive_slopes", "rotation_exceedances"):
                assert main_result[key] == report[key], (name, key)
            assert stronger["cases"] == report["stronger_cases"]
            assert main_result["extreme_rows"] == [item["row"] for item in report["extremes"]]
            for a, b in ((main_result["loss"], report["equal"][1:]),
                         (main_result["interval"], report["gain_interval"]),
                         (main_result["omissions"], [group["omission"] for group in report["groups"]]),
                         (stronger["loss"], report["stronger_equal"][1:])):
                np.testing.assert_allclose(a, b, atol=1e-12, rtol=0)
        if args.cases:
            for case, prediction in zip(cases, forecasts):
                actual = case_rows.pop((name, case[0]))
                assert int(actual["change"]) == case[-1]
                np.testing.assert_allclose(prediction, floats(actual, ("baseline", "added")), atol=1e-12, rtol=0)
        result = {"primary": main_result, "motion": stronger}
        print(name, json.dumps(result, default=lambda value: value.tolist(), sort_keys=True))
    assert not case_rows


if __name__ == "__main__":
    main()
