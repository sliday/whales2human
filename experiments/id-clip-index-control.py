"""Score the predeclared clip-index-only negative control for T-1754."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
from sklearn.linear_model import LogisticRegression

EXPECTED = "3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8"
path = sys.argv[1]
raw = open(path, "rb").read()
digest = hashlib.sha256(raw).hexdigest()
assert digest == EXPECTED, (digest, EXPECTED)
rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
assert len(rows) == 231
clip = np.array([int(r["clip"]) for r in rows])
day = np.array([r["day"] for r in rows])
label = np.array([r["label"] for r in rows])

def fit(selected):
    i, j = np.triu_indices(len(label), 1)
    keep = selected[i] & selected[j] & (day[i] != day[j])
    i, j = i[keep], j[keep]
    same = label[i] == label[j]
    if not same.any() or same.all():
        return None
    cells = [tuple(sorted(x)) for x in zip(label[i], label[j])]
    sizes = Counter(cells)
    groups = Counter(v[0] == v[1] for v in sizes)
    weights = np.array([selected.sum() / (2 * groups[s] * sizes[g])
                        for s, g in zip(same, cells)])
    x = np.abs(clip[i] - clip[j]).reshape(-1, 1).astype(float)
    mu = np.average(x, axis=0, weights=weights)
    sd = np.sqrt(np.average((x - mu) ** 2, axis=0, weights=weights))
    constant = np.ptp(x, axis=0) == 0
    sd[constant] = 1
    z = (x - mu) / sd
    z[:, constant] = 0
    model = LogisticRegression(solver="lbfgs", max_iter=2000, C=1, tol=1e-9)
    model.fit(z, same, sample_weight=weights)
    return lambda values: model.predict_proba(((values.reshape(-1, 1) - mu) / sd))[:, 1]

stats = defaultdict(list)
folds = []
unsupported = 0
unsupported_rows = []
for a, b in combinations(sorted(set(label)), 2):
    ids = np.isin(label, [a, b])
    dates = sorted(set(day[label == a]) & set(day[label == b]))
    for enroll, test in combinations(dates, 2):
        selected = ~ids & (day != enroll) & (day != test) & (day < test)
        predict = fit(selected)
        if predict is None:
            unsupported += 1
            unsupported_rows.append((a, b, enroll, test))
            continue
        gallery = np.flatnonzero(ids & (day == enroll))
        queries = np.flatnonzero(ids & (day == test))
        rows_metrics = []
        for own, rival in ((a, b), (b, a)):
            q = queries[label[queries] == own]
            own_gallery = gallery[label[gallery] == own]
            rival_gallery = gallery[label[gallery] == rival]
            own_score = np.array([predict(np.abs(clip[g] - clip[q])) for q in q for g in own_gallery]).reshape(len(q), -1).mean(1)
            rival_score = np.array([predict(np.abs(clip[g] - clip[q])) for q in q for g in rival_gallery]).reshape(len(q), -1).mean(1)
            y1, y0 = own_score >= .80, rival_score >= .80
            metrics = np.array([y1.mean(), y0.mean(), (y1 & y0).mean(), (~y1 & ~y0).mean(), (y1 & ~y0).mean(), (~y1 & y0).mean(), ((own_score > rival_score) + .5 * (own_score == rival_score)).mean()])
            rows_metrics.append(metrics)
        summary = np.mean(rows_metrics, axis=0)
        stats[a, b].append(summary)
        folds.append((a, b, enroll, test, int(selected.sum()), len(gallery), len(queries), *summary))

names = ["true", "false", "both", "neither", "only_true", "only_wrong", "forced"]
print("sha256", digest, "rows", len(rows), "dates", len(set(day)), "labels", len(set(label)))
print("unsupported_folds", unsupported, "scored_folds", len(folds))
for item in unsupported_rows:
    print("unsupported", *item)
print("ids,enroll,test,training_clips,gallery_clips,query_clips," + ",".join(names))
for f in folds:
    print(",".join(map(str, f)))
pair_means = [np.mean(v, axis=0) for v in stats.values()]
result = np.mean(pair_means, axis=0)
print("summary_past_all", ",".join(f"{x:.9f}" for x in result))
print("t1754_delta_pp_forced_false_trueonly", ",".join(f"{100*(result[i]-target):.6f}" for i, target in ((6,.9224),(1,.1481),(4,.1949))))
