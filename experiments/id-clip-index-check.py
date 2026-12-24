"""Independent Newton recount of the T-1754 clip-index-only control."""
import csv
import hashlib
import sys
from collections import defaultdict
from itertools import combinations

import numpy as np
from scipy.special import expit

EXPECTED = "3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8"
with open(sys.argv[1], "rb") as handle:
    raw = handle.read()
assert hashlib.sha256(raw).hexdigest() == EXPECTED
data = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
clips = [int(row["clip"]) for row in data]
dates = [row["day"] for row in data]
labels = [row["label"] for row in data]

def fit(train):
    pairs = [(i, j) for i in range(len(data)) for j in range(i + 1, len(data))
             if train[i] and train[j] and dates[i] != dates[j]]
    truth = np.array([labels[i] == labels[j] for i, j in pairs], dtype=bool)
    if truth.all() or not truth.any():
        return None
    key_counts = defaultdict(int)
    for i, j in pairs:
        key_counts[tuple(sorted((labels[i], labels[j])))] += 1
    class_groups = {v: sum((a == b) == v for a, b in key_counts) for v in (False, True)}
    weight = np.array([sum(train) / (2 * class_groups[labels[i] == labels[j]] * key_counts[tuple(sorted((labels[i], labels[j])))]) for i, j in pairs])
    x = np.array([abs(clips[i] - clips[j]) for i, j in pairs], dtype=float)
    mean = np.dot(weight, x) / weight.sum()
    variance = np.dot(weight, (x - mean) ** 2) / weight.sum()
    scale = 1 / np.sqrt(variance) if variance > 0 else 0.0
    design = np.column_stack((np.ones(len(x)), (x - mean) * scale))
    beta = np.zeros(2)
    penalty = np.diag([0.0, 1.0])
    def loss(b):
        signed = np.where(truth, -1.0, 1.0)
        return weight @ np.logaddexp(0.0, signed * (design @ b)) + 0.5 * b @ penalty @ b
    for _ in range(80):
        probability = expit(design @ beta)
        gradient = design.T @ (weight * (probability - truth)) + penalty @ beta
        if np.max(np.abs(gradient)) < 1e-9:
            break
        hessian = design.T @ ((weight * probability * (1 - probability))[:, None] * design) + penalty
        step = np.linalg.solve(hessian, gradient)
        factor = 1.0
        while loss(beta - factor * step) > loss(beta) + 1e-11:
            factor *= 0.5
            assert factor > 1e-9
        beta -= factor * step
    else:
        raise ArithmeticError("Newton fit failed to converge")
    def predict(values):
        return expit(beta[0] + (np.asarray(values) - mean) * scale * beta[1])
    return predict

pair_folds = defaultdict(list)
fold_rows = []
unscored = 0
for first, second in combinations(sorted(set(labels)), 2):
    common_dates = sorted(set(d for d, y in zip(dates, labels) if y == first) &
                          set(d for d, y in zip(dates, labels) if y == second))
    for enroll, test in combinations(common_dates, 2):
        train = [(y not in (first, second) and d not in (enroll, test) and d < test)
                 for d, y in zip(dates, labels)]
        prediction = fit(train)
        if prediction is None:
            unscored += 1
            continue
        gallery = [i for i, (d, y) in enumerate(zip(dates, labels)) if d == enroll and y in (first, second)]
        query = [i for i, (d, y) in enumerate(zip(dates, labels)) if d == test and y in (first, second)]
        label_metrics = []
        for own, rival in ((first, second), (second, first)):
            own_rows = [i for i in query if labels[i] == own]
            own_gallery = [i for i in gallery if labels[i] == own]
            rival_gallery = [i for i in gallery if labels[i] == rival]
            own_probability = np.array([np.mean(prediction([abs(clips[q] - clips[g]) for g in own_gallery])) for q in own_rows])
            rival_probability = np.array([np.mean(prediction([abs(clips[q] - clips[g]) for g in rival_gallery])) for q in own_rows])
            yes, no = own_probability >= .80, rival_probability >= .80
            label_metrics.append(np.array([yes.mean(), no.mean(), (yes & no).mean(), (~yes & ~no).mean(), (yes & ~no).mean(), (~yes & no).mean(), ((own_probability > rival_probability) + .5 * (own_probability == rival_probability)).mean()]))
        # A mean of 0.5 could also arise from ties. Report both label scores.
        print("forced_by_label", first, second, enroll, test, *(v[-1] for v in label_metrics))
        pair_folds[first, second].append(np.mean(label_metrics, axis=0))
        fold_rows.append((first, second, enroll, test, sum(train), len(gallery), len(query), *np.mean(label_metrics, axis=0)))

pair_average = [np.mean(values, axis=0) for values in pair_folds.values()]
summary = np.mean(pair_average, axis=0)
print("sha256", EXPECTED, "rows", len(data), "dates", len(set(dates)), "labels", len(set(labels)))
print("unsupported_folds", unscored, "scored_folds", sum(map(len, pair_folds.values())))
print("ids,enroll,test,training_clips,gallery_clips,query_clips,true,false,both,neither,only_true,only_wrong,forced")
for row in fold_rows:
    print(",".join(map(str, row)))
print("summary_past_all", ",".join(f"{v:.9f}" for v in summary))
print("t1754_delta_pp_forced_false_trueonly", ",".join(f"{100*(summary[i]-base):.6f}" for i, base in ((6,.9224),(1,.1481),(4,.1949))))
