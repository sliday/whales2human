"""Compare date-balanced and clip-balanced cross-date verification."""
from collections import Counter
import csv
from contextlib import redirect_stdout
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np


here = Path(__file__).resolve().parent
verifier = here / "id_verifier.py"
assert sha256(verifier.read_bytes()).hexdigest() == (
    "a021b6990da0841a23bf7d816a0a99763d2c95fda47bf0b2db42ed551073049d")
v = runpy.run_path(str(verifier))
parent = here / "id_unknown.py"
assert sha256(parent.read_bytes()).hexdigest() == (
    "115013dee296b314b8eedde949dc33a1e3a045ec074d0a4ad2da214b4a2f69f1")
sys.argv = [str(parent), sys.argv[1], str(here/"id_waveform.py"), str(here/"id_pulse.py")]
with redirect_stdout(sys.stderr):
    u = runpy.run_path(str(parent))

day, y, keep = u["days"], u["y"], u["keep"]
x = v["features"](u["p"])
assert x.shape == (231, 40)
names = sorted(set(y[keep]))
assert names == ["5560", "5561", "5703", "5727"]
dates = sorted(set(day[keep]))


def balanced(z, labels, days):
    i, j = np.triu_indices(len(z), 1)
    cross = days[i] != days[j]
    i, j = i[cross], j[cross]
    same = labels[i] == labels[j]
    ids = [tuple(sorted(k)) for k in zip(labels[i], labels[j])]
    cells = [(k, tuple(sorted(t))) for k, t in zip(ids, zip(days[i], days[j]))]
    size = Counter(cells)
    n_dates = Counter(k for k, _ in size)
    n_ids = Counter(a == b for a, b in n_dates)
    w = np.array([len(z)/(2*n_ids[s]*n_dates[k]*size[c])
                  for s, k, c in zip(same, ids, cells)])
    assert np.isclose(w[same].sum(), len(z)/2)
    assert np.isclose(w[~same].sum(), len(z)/2)
    counts = Counter(ids)
    ratio = max(counts[k]/(n_dates[k]*size[c]) for c in size for k in [c[0]])
    delta = abs(z[i] - z[j])
    mu = np.average(delta, axis=0, weights=w)
    sd = np.sqrt(np.average((delta-mu)**2, axis=0, weights=w))
    sd[np.ptp(delta, axis=0) == 0] = 1
    model = v["LogisticRegression"](solver="lbfgs", C=1, max_iter=2000, tol=1e-9)
    model.fit((delta-mu)/sd, same, sample_weight=w)
    assert model.n_iter_.max() < 2000
    return model, mu, sd, ratio


def predict(fit, train, test):
    z, labels, days = x[train], y[train], day[train]
    model, mu, sd, meta = fit(z, labels, days)
    delta = abs(x[test, None, :]-z).reshape(-1, x.shape[1])
    prob = model.predict_proba((delta-mu)/sd)[:, 1].reshape(test.sum(), len(z))
    pool, scores = sorted(set(labels)), []
    for a in pool:
        scores.append(np.mean([prob[:, (labels==a) & (days==d)].mean(axis=1)
                               for d in sorted(set(days[labels==a]))], axis=0))
    return [(pool[r.argmax()], r.max()) if sum(r == r.max()) == 1 else ("", -1)
            for r in np.array(scores).T], meta


def quota(rows):
    n = sum(r[6] >= .80 for r in rows)
    candidates = sorted((r[8] for r in rows if r[8] >= 0), reverse=True)
    assert len(candidates) >= n
    if n == 0:
        return [0]*len(rows)
    cutoff = candidates[n-1]
    mass = (n-sum(s > cutoff for s in candidates))/candidates.count(cutoff)
    return [mass if r[8] == cutoff else int(r[8] > cutoff) for r in rows]


def counts(rows, method):
    out = np.zeros(5)
    for task, d, hidden, clip, a, old, s, new, t, matched in rows:
        pred, issue = [(old, int(s >= .80)), (new, int(t >= .80)), (new, matched)][method]
        if a in hidden.split("+"):
            out[:2] += [1, issue]
        else:
            out[2:] += [1, issue*(pred == a), issue*(pred != a)]
    return out


with (here/"id-datecells-decisions.csv").open("w") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow("task date hidden clip label old old_score balanced balanced_score quota".split())
    for task in ["single", "double"]:
        records, ratios = [], []
        for d in dates:
            test = (day == d) & keep
            rows = []
            for hidden in ([(a,) for a in sorted(set(y[test]))] if task=="single" else [names[:2]]):
                train = (day != d) & ~np.isin(y, hidden)
                old, _ = predict(v["pair_fit"], train, test)
                new, ratio = predict(balanced, train, test)
                ratios.append(ratio)
                for i, (a,s), (b,t) in zip(np.flatnonzero(test), old, new):
                    rows.append((task, d, "+".join(hidden), u["g"]["idx"][i], y[i], a,s,b,t))
            complete = [(*r,m) for r,m in zip(rows, quota(rows))]
            writer.writerows(complete)
            records.extend(complete)
        print(task, "maximum weight ratio across folds", min(ratios), max(ratios))
        expected = [190,20,393,143,2] if task=="single" else [111,43,79,67,0]
        assert list(counts(records, 0)) == expected
        print("sample original/balanced/quota [missing false known hit wrong]")
        for part in ["all", "only", "drop"]:
            for d in ([None] if part == "all" else dates):
                rows = [r for r in records if d is None or (r[1]==d)==(part=="only")]
                results = [counts(rows, m) for m in range(3)]
                assert np.isclose(results[0][[1,3,4]].sum(), results[2][[1,3,4]].sum())
                print(part, d, *(" ".join(f"{n:g}" for n in z) + " |" for z in results))
