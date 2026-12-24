"""Independent rational-time and coordinate-descent check for W04 history."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from math import ceil, log, sqrt
from pathlib import Path
from random import Random
from statistics import mean


TAGS = ("sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090a")
DAYS = ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
        "2015-03-19", "2015-03-26", "2015-03-31")
DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def source_rows(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S01 digest mismatch")
    grouped = {}
    with path.open(newline="", encoding="utf-8") as src:
        reader = csv.reader(src)
        columns = {name: i for i, name in enumerate(next(reader))}
        for line, row in enumerate(reader, 2):
            rec = row[columns["REC"]]
            if rec[:6] not in TAGS:
                continue
            n = int(row[columns["nClicks"]])
            gaps = [Fraction(row[columns[f"ICI{i}"]]) for i in range(1, n)]
            if any(x <= 0 for x in gaps):
                raise ValueError(f"bad gap at {line}")
            onset = Fraction(row[columns["TsTo"]])
            marks = [onset]
            for gap in gaps:
                marks.append(marks[-1] + gap)
            grouped.setdefault(rec, []).append(
                (line, row[columns["Whale"]].strip(), gaps, marks, n))
    return grouped


def extract(grouped, wait=Fraction(1, 2)):
    cases = []
    flow = {day: {} for day in DAYS}
    for rec, rows in sorted(grouped.items()):
        day = DAYS[TAGS.index(rec[:6])]
        def bump(key):
            flow[day][key] = flow[day].get(key, 0) + 1
        clock = [(mark, line) for line, _, _, marks, _ in rows for mark in marks]
        for line, role, gaps, marks, n in rows:
            bump("input")
            if not role or len(marks) < 4:
                bump("incomplete_or_no_role")
                continue
            g1, g2, g3 = (1000 * x for x in gaps[:3])
            if min(g1, g2) < 220 or not 15 <= g3 < 160:
                bump("outside_W04_gate")
                continue
            four = marks[:4]
            conflict = any(
                other != line and abs(t - u) <= Fraction(1, 500)
                for t in four for u, other in clock if u <= four[-1])
            if conflict:
                bump("competing_mark")
                continue
            prior = []
            for old_line, old_role, _, old_marks, _ in rows:
                start = old_marks[0]
                if not marks[0] - 30 <= start < marks[0]:
                    continue
                visible = sum(mark < marks[0] for mark in old_marks)
                if visible and marks[0] - old_marks[visible - 1] >= wait:
                    prior.append((start, old_line, old_role, visible, old_marks))
            same = sorted((x for x in prior if x[2] == role), key=lambda x: x[0])
            if len(same) < 2:
                bump("fewer_than_two_same_role")
                continue
            left, right = same[-2:]
            if left[0] == right[0]:
                bump("tied_two_prior_starts")
                continue
            old_n, new_n = left[3], right[3]
            resumed = sum(count < len(oldmarks) for _, _, _, count, oldmarks in prior)
            bump("score")
            cases.append((day, rec, line, tuple(log(float(x)) for x in (g1, g2, g3)),
                          bool(6 * g3 < g1 + g2), float(new_n), float(old_n),
                          (old_n + new_n) / 2, abs(old_n - new_n), resumed, n >= 7))
    return cases, flow


def features(case, model, include_sharp):
    pace, sharp = case[3], case[4]
    if model in ("A0", "A"):
        row = pace
    elif model == "B":
        row = pace + (case[5],)
    elif model == "C":
        row = pace + (case[6], case[5])
    elif model == "D":
        row = pace + (case[7], case[8])
    else:
        raise ValueError(model)
    return row + (sharp,) if include_sharp and model != "A0" else row


def train(train_cases, model, *, include_sharp=True):
    x = [features(row, model, include_sharp) for row in train_cases]
    y = [float(row[-1]) for row in train_cases]
    centers = [mean(col) for col in zip(*x)]
    centered = [[value - center for value, center in zip(row, centers)] for row in x]
    variance = [mean(value * value for value in col) for col in zip(*centered)]
    scales = [sqrt(value) if value else 1. for value in variance]
    standardized = [[value / scale for value, scale in zip(row, scales)] for row in centered]
    coefs = [0.] * len(centers)
    intercept = mean(y)
    residuals = [target - intercept for target in y]
    for _ in range(10000):
        largest = 0.
        for j, col in enumerate(zip(*standardized)):
            if variance[j] == 0:
                continue
            change = (sum(a * b for a, b in zip(col, residuals)) - coefs[j])
            change /= sum(a * a for a in col) + 1
            coefs[j] += change
            residuals = [res - change * value for res, value in zip(residuals, col)]
            largest = max(largest, abs(change))
        if largest < 1e-13:
            break
    else:
        raise RuntimeError("independent coordinate descent did not converge")

    def predict(case):
        row = features(case, model, include_sharp)
        result = intercept + sum(coef * ((value - center) / scale)
                                 for coef, value, center, scale
                                 in zip(coefs, row, centers, scales))
        return min(1., max(0., result))
    return predict


def run(cases, verbose):
    by_day = {}
    for day in sorted({case[0] for case in cases}):
        train_rows = [case for case in cases if case[0] != day]
        test_rows = [case for case in cases if case[0] == day]
        if not train_rows:
            continue
        predictors = {model: train(train_rows, model)
                      for model in ("A0", "A", "B", "C", "D")}
        preds = {model: [predictors[model](case) for case in test_rows]
                 for model in predictors}
        scores = {model: mean((p - row[-1]) ** 2 for p, row in zip(preds[model], test_rows))
                  for model in preds}
        by_day[day] = (test_rows, preds, scores)
        print("date", day, f"n={len(test_rows)} sharp={sum(row[4] for row in test_rows)} "
              f"seven={sum(row[-1] for row in test_rows)}",
              *[f"{key}={value:.9f}" for key, value in scores.items()],
              f"B-C={scores['B']-scores['C']:+.9f}",
              f"D-C={scores['D']-scores['C']:+.9f}")
        if verbose:
            for index, row in enumerate(test_rows):
                print("case", day, row[1], row[2], int(row[4]), int(row[-1]),
                      *(f"{preds[m][index]:.9f}" for m in preds), row[9])
    equal = {m: mean(score[m] for _, _, score in by_day.values())
             for m in ("A0", "A", "B", "C", "D")}
    pooled_rows = [row for rows, _, _ in by_day.values() for row in rows]
    pooled_preds = {m: [p for _, ps, _ in by_day.values() for p in ps[m]]
                    for m in equal}
    pooled = {m: mean((p-row[-1])**2 for p, row in zip(pooled_preds[m], pooled_rows))
              for m in equal}
    print("equal_date", *[f"{m}={equal[m]:.9f}" for m in equal],
          f"B-C={equal['B']-equal['C']:+.9f}", f"D-C={equal['D']-equal['C']:+.9f}")
    print("pooled", *[f"{m}={pooled[m]:.9f}" for m in pooled],
          f"B-C={pooled['B']-pooled['C']:+.9f}", f"D-C={pooled['D']-pooled['C']:+.9f}")
    if len(by_day) >= 2:
        dominant = min(by_day, key=lambda day: (-len(by_day[day][0]), day))
        other = [case for case in cases if case[0] != dominant]
        reduced = {}
        for day in sorted({case[0] for case in other}):
            tr = [case for case in other if case[0] != day]
            te = [case for case in other if case[0] == day]
            if tr:
                p_b, p_c, p_d = (train(tr, m) for m in ("B", "C", "D"))
                reduced[day] = (mean((p_b(c)-c[-1])**2 for c in te) -
                                mean((p_c(c)-c[-1])**2 for c in te),
                                mean((p_d(c)-c[-1])**2 for c in te) -
                                mean((p_c(c)-c[-1])**2 for c in te))
        print("omit_refit", dominant,
              f"B-C={mean(x[0] for x in reduced.values()):+.9f}",
              f"D-C={mean(x[1] for x in reduced.values()):+.9f}")
    rng = Random(4031)
    for left in ("B", "D"):
        vals = [score[left] - score["C"] for _, _, score in by_day.values()]
        draws = sorted(mean(rng.choices(vals, k=len(vals))) for _ in range(10000))
        print("bootstrap", left + "-C", f"{draws[ceil(.025*len(draws))-1]:+.9f}",
              f"{draws[ceil(.975*len(draws))-1]:+.9f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    group = source_rows(args.source)
    for label, wait in (("primary", Fraction(1, 2)), ("timeout_1000ms", Fraction(1))):
        cases, flow = extract(group, wait)
        print("\n", label)
        for day, values in flow.items():
            print("flow", day, *[f"{key}={value}" for key, value in sorted(values.items())])
        run(cases, args.cases)


if __name__ == "__main__":
    main()
