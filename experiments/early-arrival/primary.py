"""Replay the label-only 200 ms comparison directly from the two CSVs and May sheets."""

import argparse
import json
import math
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock import CONDITIONS, contrasts, fit, groups, predict, table

MAY_DATES = ("2018-05-20", "2018-05-23")


def scores(root, forward=False):
    old, may = [
        table(root, k, labels_only=True, forward=forward) for k in ("s19", "may")
    ]
    folds = groups(old["day"])
    y = old["y"]
    result = {}
    for name in ("20", "shift"):
        i = CONDITIONS.index(name)
        a, b = old["c"][:, i, :], may["c"][:, i, :]
        x, z = np.c_[old["h"], a], np.c_[may["h"], b]
        # H, H+G and H+G+E. For each column fit on the older records only.
        cv, transfer = [], []
        for stop in (-2, -1, None):
            train = x[:, :stop]
            cv.append(predict(train, y, folds))
            transfer.append(z[:, :stop] @ fit(train, y))
        result[name] = dict(
            common=contrasts(y, old["day"], cv, a),
            may=contrasts(may["y"], may["day"], transfer, b),
        )
    return result


def score_rows(data):
    """Both forecast steps on the eight rows printed by the short replay."""
    for cue in ("20", "shift"):
        for panel in ("common", "may"):
            second = data[cue][panel]
            first = second["ready_vs_history"]
            yield cue, panel, None, first, second
            if panel == "may":
                for step in (first, second):
                    if tuple(sorted(step["by_date"])) != MAY_DATES:
                        raise ValueError(f"Unexpected May dates for {cue}")
                for day in MAY_DATES:
                    yield cue, panel, day, first["by_date"][day], second["by_date"][day]


def check_scores(data, expected, forward=False):
    root = "forward-clock" if forward else "clock"
    for cue, panel, day, first, second in score_rows(data):
        base = f"{root}/{cue}/{panel}"
        suffix = f"/by_date/{day}" if day else ""
        left = base + "/ready_vs_history" + suffix
        right = base + suffix
        if forward and cue == "20" and day:
            # Keep the original selectors for the two published sensitivity rows.
            right = f"forward-only/{day}"
        for key in ("n", "events"):
            field = f"{right}/{key}"
            if first[key] != second[key] or second[key] != expected[field]:
                raise ValueError((field, first[key], second[key], expected[field]))
        for row, prefix in ((first, left), (second, right)):
            for key in ("brier", "nats"):
                field = f"{prefix}/{key}"
                if not math.isclose(row[key], expected[field], abs_tol=1e-7, rel_tol=0):
                    raise ValueError((field, row[key], expected[field]))


def show(data):
    print("cue panel ticks starts    H->H+G (Brier log)    H+G->H+G+E (Brier log)")
    for cue, panel, day, first, second in score_rows(data):
        print(
            cue,
            day or ("May" if panel == "may" else "older"),
            second["n"],
            second["events"],
            *(f"{z[k]:+.9f}" for z in (first, second) for k in ("brier", "nats")),
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument(
        "--forward-only",
        action="store_true",
        help="Post-review alternative for the due flag",
    )
    opt = cli.parse_args()
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = scores(opt.data.resolve(), opt.forward_only)
    assert (result["20"]["common"]["n"], result["20"]["may"]["n"]) == (26211, 4756)
    # Only read the regression values after all estimates are computed.
    expected = json.loads(Path(__file__).with_name("expected.json").read_text())
    check_scores(result, expected, opt.forward_only)
    show(result)
    print(
        "PASS — 30,967 ticks.",
        "Forward-only sensitivity." if opt.forward_only else "Original symmetric rule.",
    )
