"""Independent backward replay of T-1288 primary support and losses."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from math import log1p
import os
from pathlib import Path
from statistics import median

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def read(path, expected):
    with path.open("rb") as file:
        assert sha256(file.read()).hexdigest() == expected
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def input_data(dialogues, retag):
    data = read(dialogues, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    metadata = read(retag, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    key = defaultdict(set)
    for row in metadata:
        raw = row["Date"].strip()
        if raw:
            english = raw.replace("מרץ", "03").replace("מאי", "05").replace("/", "-")
            key[row["Tag"]].add(datetime.strptime(english, "%d-%m-%Y").date().isoformat())
    totals = defaultdict(Counter)
    for row in data:
        tag = row["REC"][:6]
        day, = key[tag]
        totals[day][tag] += 1
    most = {day: min(tags, key=lambda tag: (-tags[tag], tag)) for day, tags in totals.items()}
    records = defaultdict(list)
    for row in data:
        rec = row["REC"]
        tag = rec[:6]
        day, = key[tag]
        if most[day] != tag:
            continue
        start = Decimal(row["TsTo"])
        assert start.is_finite()
        width, role = None, None
        try:
            labels = int(row["Whale"])
            n = int(row["nClicks"])
            if labels > 0 and 3 <= n <= 29:
                all_gaps = [Decimal(row["ICI" + str(i)]) for i in range(1, n)]
                if all(x.is_finite() and x > 0 for x in all_gaps):
                    width, role = sum(all_gaps), labels
        except (ValueError, InvalidOperation):
            pass
        records[day, rec].append((start, width, role))
    return records


def band(delta):
    return -1 + int(delta >= 2) * 2 - int(delta >= 4)


def backwards(records):
    result = defaultdict(list)
    for (day, _), raw in sorted(records.items()):
        sequence = sorted(raw, key=lambda mark: mark[0])
        multiplicity = Counter(t for t, _, _ in sequence)
        for i, (start, width, role) in enumerate(sequence):
            if width is None or multiplicity[start] != 1:
                continue
            back = []
            boundary = start
            for j in range(i - 1, -1, -1):
                mark = sequence[j]
                if mark[1] is None or multiplicity[mark[0]] != 1 or boundary - mark[0] > 8:
                    break
                back.append(mark)
                boundary = mark[0]
            counts = Counter(mark[2] for mark in back)
            if len(counts) != 2 or min(counts.values()) < 2:
                continue
            if any(t + duration >= start for t, duration, _ in back):
                continue
            last_start, last_width, last_role = back[0]
            phone = start - last_start
            pause = phone - last_width
            pool = [phone, pause, last_width, last_start - back[1][0],
                    sum(start - t <= 8 for t, _, _ in back)]
            labels = [last_role, next(iter(counts.keys() - {last_role}))]
            own = []
            for label in labels:
                track = [(t, w) for t, w, who in back if who == label]
                dt = start - sum(track[0])
                period = median(track[k][0] - track[k + 1][0] for k in range(min(len(track) - 1, 3)))
                own.extend([dt, period, dt / period, sum(start - t <= 8 for t, _ in track)])
            own.append(next(i for i, mark in enumerate(back) if mark[2] != last_role))
            shared = [1] + [log1p(x) for x in pool]
            history = shared + [log1p(x) for x in own] + [int(back[1][2] != last_role)]
            arrays = (shared, history, history + [band(phone)], history + [band(pause)])
            result[day].append((arrays, labels.index(role) if role in labels else 2))
    return result


def trained(rows, model):
    x = np.array([features[model] for features, y in rows if y != 2])
    y = np.array([y for _, y in rows if y != 2])
    ridge = np.r_[0, np.full(x.shape[1] - 1, .01)]

    def objective(weights):
        margin = x @ weights
        loss = np.mean(np.logaddexp(0, margin) - margin * y) + (ridge * weights) @ weights / 2
        slope = x.T @ (expit(margin) - y) / len(y) + ridge * weights
        return loss, slope

    bounds = [(None, None)] * x.shape[1]
    if model >= 2:
        bounds[-1] = (0, None)
    fitted = minimize(objective, np.zeros(x.shape[1]), method="L-BFGS-B", jac=True,
                      bounds=bounds, options={"ftol": 1e-15, "gtol": 1e-9, "maxiter": 2000})
    if not fitted.success:
        raise RuntimeError(fitted.message)
    return fitted.x


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", type=Path, required=True)
    parser.add_argument("--retag", type=Path, required=True)
    args = parser.parse_args()
    results = backwards(input_data(args.dialogues, args.retag))
    disagreements = sum(row[0][2][-1] != row[0][3][-1] for rows in results.values() for row in rows)
    print("Backward counts:", sum(map(len, results.values())), "eligible,", disagreements, "clock disagreements")
    daily = []
    total = np.zeros(3, dtype=int)
    support = 0
    for day, rows in sorted(results.items()):
        train = [row for d, part in sorted(results.items()) if d != day for row in part]
        weights = [trained(train, model) for model in range(4)]
        predictions = np.array([[expit(np.dot(vector, coef)) for vector, coef in zip(vectors, weights, strict=True)]
                                for vectors, _ in rows])
        counts = np.zeros(3, dtype=int)
        losses = []
        for (vectors, target), probability in zip(rows, predictions, strict=True):
            if vectors[2][-1] == vectors[3][-1] or probability[1] > .45:
                continue
            counts[target] += 1
            p = .95 * (probability if target == 1 else 1 - probability) if target != 2 else np.full(4, .05)
            losses.append(-np.log(p))
        print(day, *counts)
        total += counts
        support += sum(counts) >= 10 and min(counts[:2]) > 0
        if losses:
            daily.append(np.mean(losses, axis=0))
    print("Primary repeat, return, new:", *total)
    print("Dates supporting primary:", support)
    loss = np.mean(daily, axis=0)
    print("Primary equal-date losses:", *[f"{x:.6f}" for x in loss])
    assert sum(map(len, results.values())) == 851 and disagreements == 315
    assert total.tolist() == [68, 13, 2] and support == 2
    np.testing.assert_allclose(loss, [0.634128, 0.565693, 0.565613, 0.565693], rtol=0, atol=1e-6)


if __name__ == "__main__":
    main()
