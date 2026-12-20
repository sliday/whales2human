"""Bound linear corrections to a 20-second forecast at the recipient's current speed."""
import argparse
from pathlib import Path
from runpy import run_path

import numpy as np

paired = run_path(str(Path(__file__).with_name("paired_motion.py")))


def recipient_call(c, calls):
    a, b = (calls[row] for row in c.rows[:2])
    recipient = b if a.tag == c.caller else a
    if recipient.role != "N":
        raise ValueError(f"Check recipient at {c.rows}")
    return recipient


def compare(name, cases, calls, motion=None):
    day, counts = np.unique([c.date for c in cases], return_counts=True)
    if len(day) < 2:
        raise ValueError("Need at least two dates")
    masks = np.array([[c.date == d for c in cases] for d in day])
    weights = np.sqrt((1. / counts) @ masks)
    error = np.array([c.change - c.speed for c in cases])
    recipients = [recipient_call(c, calls) for c in cases]
    gaps = np.array([b.gaps[:3] for b in recipients]) / np.array(
        [b.fifth - b.start for b in recipients])[:, None]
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
    corrections = [np.zeros_like(error)]
    for x in (bias, np.column_stack((bias, h)), np.column_stack((bias, gaps))):
        best.append(losses(x @ fit(x, np.ones(len(error), bool))))
        forecast = np.empty_like(error)
        for test in masks:
            forecast[test] = x[test] @ fit(x, ~test)
        corrections.append(forecast)
    held = [losses(f) for f in corrections]
    for mode, scores in (("bound", best), ("held", held)):
        values = np.array(scores).mean(axis=1)
        print(mode, name, len(cases), *values, "savings vs bias", *(1-values[2:]/values[1]))
    if name == "primary":
        for date, n, scores in zip(day, counts, np.transpose(held)):
            print("held date", date, n, *scores)
    if motion is not None:
        depth = np.array([motion[b.tag][0][(b.fifth-1)//paired["STEP"]] for b in recipients])
        projected = depth + np.array([c.speed for c in cases])
        endpoint = projected + np.array(corrections)
        bounded = np.maximum(0, endpoint) - projected
        print("negative", name, *(endpoint < 0).sum(axis=1))
        print("bounded", name, *(losses(f).mean() for f in bounded))
        for i, c in enumerate(cases):
            if not c.full:
                clicks = [len(calls[r].gaps)+1 for r in c.rows[:2]]
                weight = 1/(len(day) * counts[masks[:, i]].item())
                gain = (error[i]-corrections[1][i])**2 - (error[i]-corrections[3][i])**2
                print("partial", *c.rows[:2], *clicks, "depth", depth[i], "endpoints", *endpoint[:, i],
                      "observed", depth[i]+c.change, "contribution", weight*gain)


def main(root):
    primary, second, motion = paired["inputs"](root)
    cases = paired["select"](primary, second, motion)
    calls = {c.row: c for group in primary.values() for c in group}
    compare("primary", cases, calls, motion)
    compare("full", [c for c in cases if c.full], calls, motion)
    first = [c for i, c in enumerate(cases) if not i or c.date != cases[i-1].date
             or c.start - cases[i-1].start > 60*paired["NS"]]
    compare("first", first, calls)
    for date, *_ in paired["PAIRS"]:
        compare("omit-"+date, [c for c in cases if c.date != date], calls)
    for c in cases:
        if not c.full:
            compare(f"omit-row-{c.rows[0]}", [d for d in cases if d != c], calls)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    main(parser.parse_args().root)
