"""One paired rectangle per legal joint substitution. Train on negatives alone."""

from collections import Counter
from fractions import Fraction as F
from itertools import groupby

import numpy as np


def weighted(data):
    n = Counter(g for (_, g), boxes in data.items() if boxes)
    for (_, g), boxes in data.items():
        for box in boxes:
            yield box, F(1, len(n) * n[g] * len(boxes))


def signed(data):
    a, b, c, d = sum(float(p) * box.mean(axis=0) for box, p in weighted(data))
    return np.array([a, (b + c) / 2, d])


def edge_for(train, mode, check):
    if mode not in ("single", "double"):
        raise ValueError("mode")
    seq = []
    for box, p in weighted(train):
        vals = abs(box[:, 1:3]).ravel() if mode == "single" else abs(box[:, 3])
        w = p / len(vals)
        seq.extend((x, w) for x in vals)
    if not seq:
        raise ValueError("no calibration")
    if check:
        # Dual order statistic: from the bottom, first score carrying >=90%.
        mass = F(0)
        for score, weight in sorted(seq):
            mass += weight
            if mass >= F(9, 10):
                return score
    else:
        mass = F(0)
        for score, block in groupby(sorted(seq, reverse=True), key=lambda x: x[0]):
            mass += sum(w for _, w in block)
            if mass > F(1, 10):
                return score
    raise ArithmeticError("unreachable cap")


def fold(data, held, mode, check):
    train = {k: v for k, v in data.items() if k[1] != held}
    test = {k: v for k, v in data.items() if k[1] == held}
    edge = edge_for(train, mode, check)
    rates = np.zeros(4)
    mass = F(0)
    for box, p in weighted(test):
        keep = abs(box) > edge
        hit = np.where(abs(box[:, 0]) <= 1e-9, 0.5, box[:, 0] > 0)
        rates += float(p) * np.array(
            [
                (keep[:, 0] * hit).mean(),
                (keep[:, 0] * (1 - hit)).mean(),
                keep[:, 1:3].mean(),
                keep[:, 3].mean(),
            ]
        )
        mass += p
    if mass != 1:
        raise ValueError("no test data")
    return edge, rates
