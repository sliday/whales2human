"""Recompute post hoc date-omission and sharp-flag ablations for PR #1966."""

import argparse
from math import isclose
from pathlib import Path
from runpy import run_path
from statistics import mean


MODELS = ("A", "B", "C", "D")


def score(cases, day, outcome, predict, models, include_sharp=True):
    rows = []
    for held in sorted({day(case) for case in cases}):
        training = [case for case in cases if day(case) != held]
        testing = [case for case in cases if day(case) == held]
        losses = {}
        for model in models:
            predictions = predict(training, testing, model, include_sharp=include_sharp)
            losses[model] = [(forecast - outcome(case)) ** 2 for forecast, case in zip(predictions, testing)]
        rows.append(losses)
    equal = {model: mean(mean(fold[model]) for fold in rows) for model in models}
    pooled = {model: mean(loss for fold in rows for loss in fold[model]) for model in models}
    return equal, pooled


def summarize(cases, day, outcome, predict):
    results = {}
    for omitted in sorted({day(case) for case in cases}):
        reduced = [case for case in cases if day(case) != omitted]
        equal, _ = score(reduced, day, outcome, predict, ("B", "C", "D"))
        results["omit_refit", omitted] = (equal["B"] - equal["C"], equal["D"] - equal["C"])
    with_flag = score(cases, day, outcome, predict, MODELS)
    without_flag = score(cases, day, outcome, predict, MODELS, include_sharp=False)
    for model in MODELS:
        results["sharp_ablation", model] = tuple(
            value for plus, minus in zip(with_flag, without_flag)
            for value in (minus[model], plus[model], minus[model] - plus[model])
        )
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    primary = run_path(str(root / "w04_two_prior_sequence.py"))
    checker = run_path(str(root / "w04_two_prior_sequence_check.py"))
    cases, _ = primary["cohort"](primary["load"](args.source))
    check_cases, _ = checker["extract"](checker["source_rows"](args.source))
    if [(c.day, c.rec, c.line, c.sharp, c.seven) for c in cases] != [
            (c[0], c[1], c[2], c[4], c[-1]) for c in check_cases]:
        raise ValueError("Independent case reconstruction differs")

    def check_predict(training, testing, model, *, include_sharp):
        predict = checker["train"](training, model, include_sharp=include_sharp)
        return [predict(case) for case in testing]

    results = summarize(cases, lambda case: case.day, lambda case: case.seven, primary["prediction"])
    check = summarize(check_cases, lambda case: case[0], lambda case: case[-1], check_predict)
    if results.keys() != check.keys():
        raise ValueError("Sensitivity result keys differ")
    print("omit_refit: omitted date, B-C, D-C (equal-date Brier differences)")
    print("sharp_ablation: model, equal-date no-flag/flag/gain, pooled no-flag/flag/gain")
    for (comparison, unit), values in results.items():
        if any(not isclose(a, b, rel_tol=0, abs_tol=1e-9) for a, b in zip(values, check[comparison, unit])):
            raise ValueError(f"Independent sensitivity mismatch at {comparison} {unit}")
        print(comparison, unit, *(f"{value:+.9f}" for value in values))
    print(f"Independent normal-equation and coordinate-descent checks agree on {len(results)} sensitivity rows.")


if __name__ == "__main__":
    main()
