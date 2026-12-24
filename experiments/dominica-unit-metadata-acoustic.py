"""Score frozen S01 metadata/acoustic centroid comparison by held-out date."""
import csv
import datetime as dt
import hashlib
import math
import random
import sys
import argparse
from collections import Counter, defaultdict


def read_rows(path, rank_scope="source"):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(1 << 20)
            if not block:
                break
            digest.update(block)
    rows = []
    date_row_counts = Counter()
    date_rank = Counter()
    excluded = Counter()
    with open(path, newline="", encoding="utf-8-sig") as f:
        for source_i, row in enumerate(csv.DictReader(f)):
            try:
                date = dt.datetime.strptime(row["Date"].strip(), "%d/%m/%Y").date()
            except ValueError:
                try:
                    date = dt.datetime.strptime(row["Date"].strip(), "%d-%m-%Y").date()
                except ValueError:
                    excluded["date"] += 1
                    continue
            raw_rank = date_rank[date]
            date_rank[date] += 1
            date_row_counts[date] += 1
            try:
                n = int(row["nClicks"])
            except (TypeError, ValueError):
                excluded["nClicks"] += 1
                continue
            unit = row.get("Unit", "").strip()
            if not unit:
                excluded["Unit"] += 1
                continue
            if not 5 <= n <= 10:
                excluded["click_count"] += 1
                continue
            if row.get("CodaType", "").strip().endswith("-NOISE"):
                excluded["noise"] += 1
                continue
            try:
                duration = float(row["Duration"])
                gaps = [float(row["ICI" + str(j)]) for j in range(1, n)]
                ident = float(row["codaNUM2018"])
                if not (math.isfinite(duration) and duration > 0 and all(math.isfinite(x) and x > 0 for x in gaps) and math.isfinite(ident)):
                    raise ValueError
            except (KeyError, TypeError, ValueError):
                excluded["timing_or_identifier"] += 1
                continue
            rows.append({"line": source_i, "raw_rank": raw_rank, "date": date, "unit": unit, "n": n, "duration": duration, "gaps": gaps, "ident": ident})
    by_date = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)
    for row in rows:
        denom = max(1, date_row_counts[row["date"]] - 1)
        row["meta"] = [float(row["date"].toordinal()), row["ident"], row["raw_rank"] / denom]
        acoustic = [float(row["n"]), math.log(row["duration"])]
        acoustic.extend(math.log(row["gaps"][j - 1]) if j < row["n"] else 0.0 for j in range(1, 10))
        acoustic.extend(1.0 if j < row["n"] else 0.0 for j in range(1, 10))
        row["acoustic"] = acoustic
    if rank_scope == "retained":
        eligible_counts = Counter()
        eligible_ranks = {}
        for row in rows:
            eligible_ranks[id(row)] = eligible_counts[row["date"]]
            eligible_counts[row["date"]] += 1
        for row in rows:
            row["meta"][2] = eligible_ranks[id(row)] / max(1, eligible_counts[row["date"]] - 1)
    return digest.hexdigest(), rows, excluded


def standardize(train, test, key):
    width = len(train[0][key])
    means = [sum(r[key][j] for r in train) / len(train) for j in range(width)]
    sds = []
    for j, mean in enumerate(means):
        var = sum((r[key][j] - mean) ** 2 for r in train) / len(train)
        sds.append(math.sqrt(var) if var > 0 else 1.0)
    return [[(r[key][j] - means[j]) / sds[j] for j in range(width)] for r in train], [[(r[key][j] - means[j]) / sds[j] for j in range(width)] for r in test]


def score_fold(train, test, key):
    tx, vx = standardize(train, test, key)
    labels = sorted({r["unit"] for r in train})
    centers = {}
    for label in labels:
        inds = [i for i, r in enumerate(train) if r["unit"] == label]
        centers[label] = [sum(tx[i][j] for i in inds) / len(inds) for j in range(len(tx[0]))]
    predictions = []
    for x in vx:
        predictions.append(min(labels, key=lambda label: (sum((x[j] - centers[label][j]) ** 2 for j in range(len(x))), label)))
    true = [r["unit"] for r in test]
    recalls = []
    for label in sorted(set(true)):
        idx = [i for i, y in enumerate(true) if y == label]
        recalls.append(sum(predictions[i] == label for i in idx) / len(idx))
    balanced = sum(recalls) / len(recalls)
    major = min(labels, key=lambda label: (-sum(r["unit"] == label for r in train), label))
    majority = sum(major == y for y in true) / len(true)
    majority_bal = sum(sum(major == y for y in true if y == label) / sum(y == label for y in true) for label in sorted(set(true))) / len(set(true))
    return balanced, majority_bal


def main(path, rank_scope="source"):
    digest, rows, excluded = read_rows(path, rank_scope)
    dates = sorted({r["date"] for r in rows})
    all_units = sorted({r["unit"] for r in rows})
    folds = []
    for date in dates:
        test = [r for r in rows if r["date"] == date]
        train = [r for r in rows if r["date"] != date]
        train_units = {r["unit"] for r in train}
        if not set(r["unit"] for r in test) <= train_units:
            continue
        for r in rows:
            r["both"] = r["meta"] + r["acoustic"]
        values = {name: score_fold(train, test, key) for name, key in (("M", "meta"), ("A", "acoustic"), ("MA", "both"))}
        folds.append((date, values))
    if len(folds) < 10 or len(all_units) < 2:
        raise SystemExit("INCONCLUSIVE: frozen minimum support not met")
    means = {name: sum(v[name][0] for _, v in folds) / len(folds) for name in ("M", "A", "MA")}
    majority = sum(v["M"][1] for _, v in folds) / len(folds)
    deltas = [v["A"][0] - v["M"][0] for _, v in folds]
    rng = random.Random(3601)
    boots = []
    for _ in range(10000):
        boots.append(sum(deltas[rng.randrange(len(deltas))] for _ in deltas) / len(deltas))
    boots.sort()
    lo, hi = boots[int(.025 * len(boots))], boots[min(len(boots) - 1, int(.975 * len(boots)))]
    def linear_quantile(q):
        pos = q * (len(boots) - 1)
        left = int(pos)
        right = min(len(boots) - 1, left + 1)
        return boots[left] + (boots[right] - boots[left]) * (pos - left)
    print("input_sha256=" + digest)
    print("rank_scope=" + rank_scope)
    print("eligible_rows=" + str(len(rows)) + " normalized_dates=" + str(len(dates)) + " units=" + str(len(all_units)))
    print("exclusions=" + ",".join(k + ":" + str(excluded[k]) for k in sorted(excluded)))
    print("scoreable_dates=" + str(len(folds)))
    print("balanced_accuracy_M={:.12f} A={:.12f} MA={:.12f} majority={:.12f}".format(means["M"], means["A"], means["MA"], majority))
    print("A_minus_M={:.12f} percentile95=[{:.12f},{:.12f}]".format(means["A"] - means["M"], lo, hi))
    print("percentile95_linear=[{:.12f},{:.12f}]".format(linear_quantile(.025), linear_quantile(.975)))
    for date, values in folds:
        print("date={} M={:.12f} A={:.12f} MA={:.12f}".format(date.isoformat(), values["M"][0], values["A"][0], values["MA"][0]))
    if means["A"] - means["M"] <= .05:
        print("VERDICT=METADATA_RIVAL_SUPPORTED_IN_THIS_CATALOGUE")
    elif lo > .05:
        print("VERDICT=METADATA_RIVAL_WEAKENED_IN_THIS_CATALOGUE")
    else:
        print("VERDICT=INCONCLUSIVE")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--rank-scope", choices=("source", "retained"), default="source")
    args = parser.parse_args()
    main(args.input, args.rank_scope)
