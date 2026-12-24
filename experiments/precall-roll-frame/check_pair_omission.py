"""Post hoc refit omitting the 10 April 2015 pair, with nominal folds fixed."""

import argparse
from datetime import date
from pathlib import Path
from runpy import run_path

import numpy as np


def gains_for(checker, samples, folds):
    losses = np.stack([checker["losses"](samples, geometry, folds) for geometry in range(2)])
    return 1 - losses[:, 2] / losses[:, 1]


def rotation_audit(checker, samples, folds):
    observed = gains_for(checker, samples, folds)
    difference = observed[0] - observed[1]
    dates = np.array([sample[0] for sample in samples])
    cue = np.array([sample[3] for sample in samples], dtype=bool)
    date_rows = [np.flatnonzero(dates == day) for day in np.unique(dates)]
    rng = np.random.default_rng(536)
    euler_tail = difference_tail = 1
    for draw in range(1, 2501):
        rotated = cue.copy()
        for indices in date_rows:
            if len(indices) > 1:
                rotated[indices] = np.roll(cue[indices], rng.integers(1, len(indices)))
        reassigned = [(*row[:3], bool(flag), *row[4:])
                      for row, flag in zip(samples, rotated, strict=True)]
        null = gains_for(checker, reassigned, folds)
        euler_tail += null[0] >= observed[0]
        difference_tail += null[0] - null[1] >= difference
        if draw in (999, 2500):
            print(f"{draw} rotations: Euler {euler_tail}/{draw+1} ({euler_tail/(draw+1):.6f}), "
                  f"difference {difference_tail}/{draw+1} ({difference_tail/(draw+1):.6f})")
    differences = []
    for group in folds:
        keep = [row for row in samples if row[0] not in group]
        gain = gains_for(checker, keep, [fold for fold in folds if fold != group])
        differences.append(gain[0] - gain[1])
    print(f"additional single-fold omissions: min {min(differences):+.9f}, "
          f"max {max(differences):+.9f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sensors", required=True, type=Path)
    parser.add_argument("--retag", required=True, type=Path)
    parser.add_argument("--rotation-audit", action="store_true",
                        help="recheck the post hoc subset's rotation tails and fold omissions")
    args = parser.parse_args()
    checker = run_path(str(Path(__file__).with_name("check.py")))
    samples = checker["read_inputs"](args.sensors, args.retag)
    folds = checker["components"](samples)
    omitted = (date(2015, 4, 10), 2916, 2917)
    retained = [sample for sample in samples if sample[:3] != omitted]
    if len(samples) - len(retained) != 1:
        raise SystemExit("The pinned 10 April pair must occur exactly once")
    for label, panel in (("nominal", samples), ("post hoc omit one pair", retained)):
        gains = gains_for(checker, panel, folds)
        date_count = len({sample[0] for sample in panel})
        print(f"{label}: {len(panel)} pairs, {date_count} dates, {len(folds)} nominal folds")
        print(f"Euler {gains[0]:+.9f}; axial {gains[1]:+.9f}; difference {gains[0]-gains[1]:+.9f}")

    if args.rotation_audit:
        rotation_audit(checker, retained, folds)


if __name__ == "__main__":
    main()
