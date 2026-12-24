"""Replay the post hoc duplicate-credit and coefficient diagnostics for #2379."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from itertools import combinations
from pathlib import Path
import runpy


check = runpy.run_path(str(Path(__file__).with_name("check.py")))
np, expit, minimize = (check[name] for name in ("np", "expit", "minimize"))


def role_pairs(dialogues, retag):
    s01 = check["read"](dialogues, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    s19a = check["read"](retag, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    dates = defaultdict(set)
    for row in s19a:
        raw = row["Date"].strip().replace("/", "-").replace("מרץ", "03").replace("מאי", "05")
        if raw:
            dates[row["Tag"]].add(datetime.strptime(raw, "%d-%m-%Y").date().isoformat())
    groups = defaultdict(list)
    for row in s01:
        count = int(row["nClicks"])
        if row["Whale"] != "1" or not 3 <= count <= 29:
            continue
        try:
            gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, count))
        except InvalidOperation:
            continue
        if not all(gap.is_finite() and gap > 0 for gap in gaps):
            continue
        rec = row["REC"]
        day, = dates[rec[:6]]
        groups[day, count].append((rec, Decimal(row["TsTo"]), gaps))
    pairs = defaultdict(list)
    for (day, _), rows in sorted(groups.items()):
        for a, b in combinations(sorted(rows), 2):
            if a[0][:6] != b[0][:6] and max(abs(x - y) for x, y in zip(a[2], b[2], strict=True)) <= Decimal(".002"):
                pairs[day, a[0][:6], b[0][:6]].append((a[:2], b[:2]))
    return pairs


def flagged_marks(pairs):
    return {mark for links in pairs.values() for pair in links for mark in pair}


def screened_records(records, flagged):
    return {
        (day, rec): [(t, None, None) if (rec, t) in flagged else (t, width, role)
                     for t, width, role in marks]
        for (day, rec), marks in records.items()
    }


def signed_end(train):
    x = np.array([vectors[3] for vectors, outcome in train if outcome < 2])
    y = np.array([outcome for _, outcome in train if outcome < 2])
    penalty = np.r_[0, np.full(x.shape[1] - 1, .01)]

    def objective(w):
        a = x @ w
        loss = np.mean(np.logaddexp(0, a) - a * y) + np.dot(penalty * w, w) / 2
        gradient = x.T @ (expit(a) - y) / len(y) + penalty * w
        return loss, gradient

    fit = minimize(objective, np.zeros(x.shape[1]), method="L-BFGS-B", jac=True,
                   options={"gtol": 1e-9, "ftol": 1e-15, "maxiter": 2000})
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit.x[-1]


def folded_results(data, diagnose_sign=False):
    primary = Counter()
    losses = []
    bounds = []
    supported = 0
    for day, examples in sorted(data.items()):
        train = [row for d, other in sorted(data.items()) if d != day for row in other]
        personal = check["trained"](train, 1)
        end = check["trained"](train, 3)
        if diagnose_sign:
            signed = signed_end(train)
            bounds.append((end[-1], signed))
            print(f"end coefficient {day}: constrained {end[-1]:+.6f}, unconstrained {signed:+.6f}")
        daily = []
        counts = Counter()
        for vectors, outcome in examples:
            p = expit(np.dot(vectors[1], personal))
            if p > .45 or vectors[2][-1] == vectors[3][-1]:
                continue
            e = expit(np.dot(vectors[3], end))
            probabilities = np.array([p, e])
            chosen = .95 * (probabilities if outcome == 1 else 1 - probabilities)
            daily.append(-np.log(chosen if outcome < 2 else [.05, .05]))
            counts[outcome] += 1
        primary.update(counts)
        supported += counts.total() >= 10 and counts[0] > 0 and counts[1] > 0
        if daily:
            losses.append(np.mean(daily, axis=0))
    return tuple(primary[i] for i in range(3)), supported, np.mean(losses, axis=0), bounds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogues", type=Path, required=True)
    parser.add_argument("--retag", type=Path, required=True)
    paths = parser.parse_args()
    pairs = role_pairs(paths.dialogues, paths.retag)
    anchors = {("sw119a", "sw119b"): Decimal("1870.161"),
               ("sw090a", "sw090b"): Decimal("1449.715")}
    for (day, tag_a, tag_b), links in sorted(pairs.items()):
        distinct = {mark for link in links for mark in link}
        offsets = [a[1] - b[1] for a, b in links]
        print(f"{day} {tag_a}/{tag_b}: {len(links)} pairs, {len(distinct)} marked views, "
              f"offset range {min(offsets):.6f} to {max(offsets):.6f} s")
        if (anchor := anchors.get((tag_a, tag_b))) is not None:
            aligned = sum(abs(offset - anchor) <= Decimal(".5") for offset in offsets)
            print(f"  {aligned} pairs within 0.5 s of published A-minus-B offset {anchor} s")
    records = check["input_data"](paths.dialogues, paths.retag)
    raw = check["backwards"](records)
    flagged = flagged_marks(pairs)
    selected_flags = sum((rec, t) in flagged for (_, rec), marks in records.items() for t, _, _ in marks)
    print(f"Disputed views: {len(flagged)} across all tags, {selected_flags} on selected tags")
    screened = check["backwards"](screened_records(records, flagged))
    _, _, _, coefficients = folded_results(raw, diagnose_sign=True)
    primary, supported, losses, _ = folded_results(screened)
    n = sum(map(len, screened.values()))
    print(f"Screened eligible={n}, repeat/return/new={primary}, supported dates={supported}, "
          f"personal/end loss={losses[0]:.6f}/{losses[1]:.6f}")
    assert len(coefficients) == 13 and all(bound == 0 and signed < 0 for bound, signed in coefficients)
    assert len(flagged) == 109 and selected_flags == 56
    assert n == 837 and primary == (68, 13, 2) and supported == 2
    np.testing.assert_allclose(losses, [.566385, .566385], atol=1e-6, rtol=0)


if __name__ == "__main__":
    main()
