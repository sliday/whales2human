"""Bound linear corrections to a 20-second forecast at the recipient's current speed."""
import argparse
from pathlib import Path
from runpy import run_path

import numpy as np

paired = run_path(str(Path(__file__).with_name("paired_motion.py")))


def fractions(c, calls):
    a, b = (calls[row] for row in c.rows[:2])
    recipient = b if a.tag == c.caller else a
    if recipient.role != "N":
        raise ValueError(f"Check recipient at {c.rows}")
    return np.array(recipient.gaps[:3]) / (recipient.fifth - recipient.start)


def compare(name, cases, calls):
    day, counts = np.unique([c.date for c in cases], return_counts=True)
    if len(day) < 2:
        raise ValueError("Need at least two dates")
    masks = np.array([[c.date == d for c in cases] for d in day])
    weights = np.sqrt((1. / counts) @ masks)
    error = np.array([c.change - c.speed for c in cases])
    gaps = np.stack([fractions(c, calls) for c in cases])
    h = np.array([c.h for c in cases])
    np.testing.assert_allclose(gaps[:, :2].sum(axis=1), h, atol=1e-14, rtol=0)
    bias = np.ones((len(cases), 1))

    def losses(pred):
        return (masks @ ((error - pred)**2)) / counts

    def fit(x, train):
        design = x[train] * weights[train, None]
        target = error[train] * weights[train]
        return np.linalg.lstsq(design, target, rcond=None)[0]

    best = [losses(0)]
    held = [losses(0)]
    for x in (bias, np.column_stack((bias, h)), np.column_stack((bias, gaps))):
        best.append(losses(x @ fit(x, np.ones(len(error), bool))))
        forecast = np.empty_like(error)
        for test in masks:
            forecast[test] = x[test] @ fit(x, ~test)
        held.append(losses(forecast))
    for mode, scores in (("bound", best), ("held", held)):
        values = np.array(scores).mean(axis=1)
        print(mode, name, len(cases), *values, "savings vs bias", *(1-values[2:]/values[1]))
    if name == "primary":
        for date, n, scores in zip(day, counts, np.transpose(held)):
            print("held date", date, n, *scores)


def main(root):
    primary, second, motion = paired["inputs"](root)
    cases = paired["select"](primary, second, motion)
    calls = {c.row: c for group in primary.values() for c in group}
    compare("primary", cases, calls)
    compare("full", [c for c in cases if c.full], calls)
    first = [c for i, c in enumerate(cases) if not i or c.date != cases[i-1].date
             or c.start - cases[i-1].start > 60*paired["NS"]]
    compare("first", first, calls)
    for date, *_ in paired["PAIRS"]:
        compare("omit-"+date, [c for c in cases if c.date != date], calls)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
