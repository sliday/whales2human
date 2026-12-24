"""Separate check of the weights, including the effect of training on sparse dates."""

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import sweep
from windows import MAIN, panel, read


def fit(rows, test, target, field):
    # Equal training date mass, normalised to the number of training windows.
    x = np.array([r[field] for r in rows])
    y = np.array([r[target] for r in rows])
    z = np.array([r[field] for r in test])
    _, group, counts = np.unique(
        [r["day"] for r in rows], return_counts=True, return_inverse=True
    )
    w = len(rows) / (len(counts) * counts[group])
    mean = np.average(x, weights=w, axis=0)
    sd = np.sqrt(np.average((x - mean) ** 2, weights=w, axis=0))
    sd[sd < 1e-8] = 1
    train = np.column_stack(((x - mean) / sd, np.ones(len(x))))
    hold = np.column_stack(((z - mean) / sd, np.ones(len(z))))

    def objective(b):
        h = train @ b
        error = np.logaddexp(0, h) - y * h
        return w @ error + 2.5 * (b[:-1] @ b[:-1]), train.T @ (w * (expit(h) - y)) + 5 * np.r_[
            b[:-1], 0
        ]

    result = minimize(
        objective, np.zeros(train.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-9}
    )
    assert max(abs(result.jac)) < 1e-5
    held = hold @ result.x
    if target == "any":
        base = logit((w @ y + 0.5) / (len(rows) + 1))
        return np.full(len(test), base), held
    q = np.array([r["q"] for r in rows])
    m = np.average(q, weights=w)
    h = train @ result.x

    def derivative(b):
        return (w * (expit(h + (q - m) * b) - y)) @ (q - m) + 5 * b

    beta = brentq(derivative, -len(rows), len(rows))
    return held, held + beta * (np.array([r["q"] for r in test]) - m)


def refit(groups):
    losses = []
    for day, test in sorted(groups.items()):
        who = test[0]["wearer"]
        train = [
            r
            for d, v in groups.items()
            if abs((day - d).days) > 1
            for r in v
            if who == "9999" or r["wearer"] != who
        ]
        loss = []
        for target, field in [("any", "M"), ("both", "H")]:
            y = np.array([r[target] for r in test])
            for score in fit(train, test, target, field):
                loss.append(-np.log(np.where(y, expit(score), expit(-score))))
        losses.append(np.column_stack(loss))
    return losses


def show(label, losses):
    for unit, v in [
        ("day", np.mean([x.mean(0) for x in losses], 0)),
        ("window", np.vstack(losses).mean(0)),
    ]:
        print(label, unit, "K M H J", v.round(8), "K-M, H-J", (v[::2] - v[1::2]).round(8))


if __name__ == "__main__":
    streams, bad = read(*map(Path, sys.argv[1:]))
    sample = panel(streams, bad, MAIN)
    groups = {}
    # Independent selection and outcomes. The history columns are shared with run.py.
    for tag in sorted(MAIN):
        day = streams[tag].day
        rows = [r for r in sample if r["tag"] == tag]
        rebuilt = list(sweep(streams[tag], bad))
        for r, (x, y, b, q) in zip(rows, rebuilt, strict=True):
            assert np.allclose(r["M"], x, rtol=0, atol=1e-9)
            assert (r["any"], r["both"], r["q"]) == (y, b, q)
        assert day not in groups
        groups[day] = rows
        print(day, len(rebuilt))
    full = refit(groups)
    show("all", full)
    largest = max(groups, key=lambda d: len(groups[d]))
    show("drop largest", refit({d: v for d, v in groups.items() if d != largest}))
    big = {d: v for d, v in groups.items() if len(v) > 3}
    show("drop small test only", [z for z in full if len(z) > 3])
    show("drop small refit", refit(big))
