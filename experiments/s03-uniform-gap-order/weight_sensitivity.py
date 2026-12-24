"""Post hoc sensitivity to the scale of training weights and the ridge penalty."""
import argparse
from collections import Counter, defaultdict
from itertools import groupby
from math import fsum, sqrt
from pathlib import Path
from random import Random
from runpy import run_path

# The existing independent reader sets BLAS threads before importing NumPy.
CHECK = run_path(str(Path(__file__).with_name("check.py")))
import numpy as np


def prediction(train, labels, counts, test, penalty, weight_sum):
    weights = 1 / counts
    weights *= weight_sum / weights.sum()
    average = np.average(train, weights=weights, axis=0)
    scale = np.sqrt(np.average((train-average)**2, weights=weights, axis=0))
    scale[scale < 1e-12] = 1
    design = np.column_stack((np.ones(len(train)), (train-average) / scale))
    root = np.sqrt(weights)
    ridge = np.column_stack((np.zeros(train.shape[1]), np.eye(train.shape[1]))) * sqrt(penalty)
    coefficients, *_ = np.linalg.lstsq(
        np.vstack((design * root[:, None], ridge)),
        np.r_[labels * root, np.zeros(train.shape[1])], rcond=None,
    )
    return coefficients[0] + (test-average) / scale @ coefficients[1:]


def folds(rows):
    key = lambda row: len(row[2])
    for _, group in groupby(sorted(rows, key=key), key=key):
        block = list(group)
        dates = np.array([date for date, _, _ in block])
        labels = np.array([label for _, label, _ in block])
        base, ordered, _ = map(np.asarray, zip(*(CHECK["describe"](gaps, False) for _, _, gaps in block)))
        for date in sorted(set(dates)):
            test = dates == date
            train = ~test
            train_dates = Counter(dates[train])
            if (len(set(labels[test])) < 2 or train.sum() < 20 or len(train_dates) < 3
                    or np.bincount(labels[train], minlength=2).min() < 5):
                continue
            counts = np.array([train_dates[d] for d in dates[train]], dtype=float)
            yield date, train, test, labels, counts, len(train_dates), (base, ordered)


def panel(cases, penalty, normalize):
    total = defaultdict(lambda: np.zeros(3))
    for date, train, test, labels, counts, dates, designs in cases:
        a = np.flatnonzero(labels[test])
        i = np.flatnonzero(labels[test] == 0)
        day = total[date]
        day[2] += len(a)*len(i)
        for j, design in enumerate(designs):
            if normalize:
                predicted = prediction(design[train], labels[train], counts, design[test], penalty, 1)
            else:
                predicted = prediction(design[train], labels[train], counts, design[test], penalty, dates)
                equivalent = prediction(design[train], labels[train], counts, design[test], penalty/dates, 1)
                assert np.allclose(predicted, equivalent, atol=1e-9, rtol=0)
            wins, ties = CHECK["count_win"](predicted, a, i)
            day[j] += wins + ties / 2
    days = [total[date] for date in sorted(total)]
    gains = [(o-b)/pairs for b, o, pairs in days]
    rng = Random(229)
    bootstrap = sorted(fsum(rng.choices(gains, k=len(gains)))/len(gains) for _ in range(10_000))
    return (len(days), int(sum(day[2] for day in days)),
            fsum(b/n for b, _, n in days)/len(days), fsum(o/n for _, o, n in days)/len(days),
            fsum(gains)/len(gains), bootstrap[249], bootstrap[9749])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    args = parser.parse_args()
    _, rows, _ = CHECK["load"](args.input)
    cases = list(folds(rows))
    print("weight_sum penalty dates pairs sorted ordered gain lower upper")
    for name, penalty, normalize in (
        ("one", .05, True), ("training_dates", .05, False), ("one", .5, True),
        ("one", .005, True), ("one", .0005, True), ("one", .00005, True),
    ):
        dates, pairs, *out = panel(cases, penalty, normalize)
        assert (dates, pairs) == (19, 360)
        print(name, f"{penalty:g}", dates, pairs, *(f"{value:.6f}" for value in out))


if __name__ == "__main__":
    main()
