"""Independent direct recount of date-held-out unit label predictions."""
import csv
import datetime
import hashlib
import math
import random
import sys
import argparse
from collections import defaultdict, Counter


def parse_date(value):
    for pattern in ("%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.datetime.strptime(value.strip(), pattern).date()
        except ValueError:
            pass
    return None


def read_data(filename, rank_scope="source"):
    h = hashlib.sha256()
    with open(filename, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    with open(filename, newline="", encoding="utf-8-sig") as f:
        records = list(csv.DictReader(f))
    total_by_date = Counter()
    for r in records:
        d = parse_date(r.get("Date", ""))
        if d:
            total_by_date[d] += 1
    kept, counts, excluded = [], Counter(), Counter()
    for pos, r in enumerate(records):
        d = parse_date(r.get("Date", ""))
        if d is None:
            excluded["date"] += 1
            continue
        rank = counts[d]
        counts[d] += 1
        try:
            n = int(r["nClicks"])
        except (ValueError, TypeError):
            excluded["nClicks"] += 1
            continue
        if not r.get("Unit", "").strip():
            excluded["Unit"] += 1
            continue
        if n not in range(5, 11):
            excluded["click_count"] += 1
            continue
        if r.get("CodaType", "").strip().endswith("-NOISE"):
            excluded["noise"] += 1
            continue
        try:
            dur = float(r["Duration"])
            gap = [float(r["ICI%d" % i]) for i in range(1, n)]
            ident = float(r["codaNUM2018"])
            assert dur > 0 and math.isfinite(dur) and math.isfinite(ident)
            assert all(x > 0 and math.isfinite(x) for x in gap)
        except (KeyError, ValueError, AssertionError):
            excluded["timing_or_identifier"] += 1
            continue
        meta = (float(d.toordinal()), ident, rank / max(total_by_date[d] - 1, 1))
        sound = [float(n), math.log(dur)]
        sound += [math.log(gap[j - 1]) if j < n else 0.0 for j in range(1, 10)]
        sound += [float(j < n) for j in range(1, 10)]
        kept.append((d, r["Unit"].strip(), meta, sound))
    if rank_scope == "retained":
        by_date = defaultdict(list)
        for index, row in enumerate(kept):
            by_date[row[0]].append(index)
        for indices in by_date.values():
            denominator = max(1, len(indices) - 1)
            for rank, index in enumerate(indices):
                row = list(kept[index])
                meta = list(row[2])
                meta[2] = rank / denominator
                row[2] = tuple(meta)
                kept[index] = tuple(row)
    return h.hexdigest(), kept, excluded


def transformed(training, testing, which):
    def vec(row):
        if which == "meta":
            return row[2]
        if which == "sound":
            return row[3]
        return list(row[2]) + list(row[3])
    raw_train, raw_test = [vec(r) for r in training], [vec(r) for r in testing]
    dims = len(raw_train[0])
    mu = [sum(v[j] for v in raw_train) / len(raw_train) for j in range(dims)]
    scale = []
    for j in range(dims):
        q = sum((v[j] - mu[j]) ** 2 for v in raw_train) / len(raw_train)
        scale.append(math.sqrt(q) if q else 1.0)
    convert = lambda v: [(v[j] - mu[j]) / scale[j] for j in range(dims)]
    return list(map(convert, raw_train)), list(map(convert, raw_test))


def model(train, test, which):
    x, z = transformed(train, test, which)
    classes = sorted(set(r[1] for r in train))
    means = {}
    for c in classes:
        ix = [i for i, r in enumerate(train) if r[1] == c]
        means[c] = tuple(sum(x[i][j] for i in ix) / len(ix) for j in range(len(x[0])))
    pred = []
    for v in z:
        dist = {c: sum((v[j] - means[c][j]) ** 2 for j in range(len(v))) for c in classes}
        pred.append(sorted(classes, key=lambda c: (dist[c], c))[0])
    actual = [r[1] for r in test]
    recall = []
    for c in sorted(set(actual)):
        ix = [i for i, y in enumerate(actual) if y == c]
        recall.append(sum(pred[i] == c for i in ix) / len(ix))
    return sum(recall) / len(recall)


def main(filename, rank_scope="source"):
    digest, rows, excluded = read_data(filename, rank_scope)
    dates = sorted(set(r[0] for r in rows))
    folds = []
    for d in dates:
        test = [r for r in rows if r[0] == d]
        train = [r for r in rows if r[0] != d]
        if not {r[1] for r in test}.issubset({r[1] for r in train}):
            continue
        folds.append((d, {key: model(train, test, key) for key in ("meta", "sound", "both")}))
    diffs = [v["sound"] - v["meta"] for _, v in folds]
    rng = random.Random(3601)
    sims = sorted(sum(diffs[rng.randrange(len(diffs))] for _ in diffs) / len(diffs) for _ in range(10000))
    point = sum(diffs) / len(diffs)
    def linear_quantile(q):
        pos = q * (len(sims) - 1)
        left = int(pos)
        right = min(len(sims) - 1, left + 1)
        return sims[left] + (sims[right] - sims[left]) * (pos - left)
    print("input_sha256=" + digest)
    print("rank_scope=" + rank_scope)
    print("eligible_rows=%d normalized_dates=%d units=%d" % (len(rows), len(dates), len(set(r[1] for r in rows))))
    print("exclusions=" + ",".join(k + ":" + str(excluded[k]) for k in sorted(excluded)))
    print("scoreable_dates=" + str(len(folds)))
    print("balanced_accuracy_M=%.12f A=%.12f MA=%.12f" % tuple(sum(v[k] for _, v in folds) / len(folds) for k in ("meta", "sound", "both")))
    print("A_minus_M=%.12f percentile95=[%.12f,%.12f]" % (point, sims[int(.025 * len(sims))], sims[min(len(sims) - 1, int(.975 * len(sims)))]))
    print("percentile95_linear=[%.12f,%.12f]" % (linear_quantile(.025), linear_quantile(.975)))
    for d, v in folds:
        print("date=%s M=%.12f A=%.12f MA=%.12f" % (d.isoformat(), v["meta"], v["sound"], v["both"]))
    print("INDEPENDENT CHECK OK: %d fold scores recomputed" % len(folds))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--rank-scope", choices=("source", "retained"), default="source")
    args = parser.parse_args()
    main(args.input, args.rank_scope)
