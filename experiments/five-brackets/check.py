"""Recount from the issued P/A lines, independently of audit.py."""

import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

here = Path(__file__).resolve().parent
file = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
table = Path(sys.argv[1]) / file
assert (
    hashlib.sha256(table.read_bytes()).hexdigest() + "  " + file
    in (here.parent / "inputs.sha256").read_text()
)
rows = dict(enumerate(csv.DictReader(table.open()), 2))
output = [line.split() for line in Path(sys.argv[2]).read_text().splitlines()]
fold = {}
siblings = {}
for line in (here / "plan.md").read_text().splitlines():
    if line.startswith("| 20"):
        _, tag, other, _, f = map(str.strip, line.strip("|").split("|"))
        fold["sw" + tag] = f
        siblings["sw" + tag] = {"sw" + o for o in other.split(",")}


def us(value):
    return round(Decimal(value) * 1000000)


def gaps(row):
    return [us(row[f"ICI{k}"]) for k in range(1, min(41, int(row["nClicks"])))]


def copy(x, y):
    return (
        x["nClicks"] == y["nClicks"] and max(abs(a - b) for a, b in zip(gaps(x), gaps(y))) <= 2000
    )


groups = defaultdict(list)
result, prediction = {}, {}
for fields in output:
    if fields[0] != "case":
        continue
    _, p, a, x, outcome, prob, _ = fields
    p, a = int(p), int(a)
    cue = rows[a]
    tag = cue["Tag"]
    key = tag, cue["REC"], cue["Whale"]
    d = us(cue["Duration"])
    g = gaps(cue)
    ratio = sum(g[:2]) / sum(g[2:])
    groups[key + (ratio >= 1.5,)].append((d, a, ratio, p))
    t = us(cue["TsTo"]) + d + 250000
    future = sorted(
        (us(r["TsTo"]), j)
        for j, r in rows.items()
        if (r["Tag"], r["REC"]) == key[:2]
        and r["Focal"] == "1.0"
        and t < us(r["TsTo"]) <= t + 10000000
    )
    if not future:
        assert x == "missing"
        continue
    j = future[0][1]
    if any(
        copy(r, rows[p]) or copy(r, rows[j])
        for r in rows.values()
        if r["Tag"] in siblings[tag] and r["Focal"] != "0.0"
    ):
        assert x == "disputed"
        continue
    assert j == int(x) and not copy(cue, rows[p])
    result[p] = int(rows[j]["nClicks"] != "5")
    assert result[p] == int(outcome)
    prediction[p] = float(prob)

# Interpolate with a fitted straight line through the two outer durations.
by_fold = defaultdict(list)
planned = set()
for key, group in groups.items():
    ordered = sorted(group)
    for i in range(1, len(group) - 1):
        segment = ordered[i - 1 : i + 2]
        d, _, r, ids = zip(*segment)
        if len(set(d)) < 3 or min(r[0], r[2]) <= r[1] <= max(r[0], r[2]):
            continue
        planned.add(ids)
        if set(ids) <= result.keys():
            w = np.linalg.solve([[1, 1], [d[0], d[2]]], [1, d[1]])
            by_fold[fold[key[0]]].append((ids, np.sign(r[1] - r[0]) * np.array([w[0], -1, w[1]])))

assert planned == {tuple(map(int, f[1:4])) for f in output if f[0] == "bracket"}
coeff = defaultdict(float)
for items in by_fold.values():
    for ids, w in items:
        for i, v in zip(ids, w):
            coeff[i] += v / len(items) / len(by_fold)
raw = sum(v * result[i] for i, v in coeff.items())
adjusted = raw - sum(v * prediction[i] for i, v in coeff.items())
print(
    "planned complete distinct changes",
    len(planned),
    sum(map(len, by_fold.values())),
    len(coeff),
    sum(result[i] for i in coeff),
)
print("raw and using reported probabilities", raw, adjusted)

# Optimize one probability per duration under order inequalities.
limits = np.zeros(2)
for group in groups.values():
    subset = [(d, p) for d, _, _, p in sorted(group) if p in coeff]
    if not subset:
        continue
    durations, ids = zip(*subset)
    n = len(ids)
    assert len(set(durations)) == n
    total = sum(result[i] for i in ids)
    objective = np.array([coeff[i] for i in ids])
    for k, sign in enumerate((1, -1)):
        solutions = []
        for order in (1, -1):
            fit = linprog(
                sign * objective,
                order * np.diff(np.eye(n), axis=0),
                np.zeros(n - 1),
                np.ones((1, n)),
                [total],
                bounds=(0, 1),
                options={
                    "dual_feasibility_tolerance": 1e-10,
                    "primal_feasibility_tolerance": 1e-10,
                },
            )
            assert fit.success
            solutions.append(fit.fun)
        limits[k] += sign * min(solutions)
print("calibrated LP", limits)
for label, counts, values in (
    ("all", [len(coeff), sum(result[i] for i in coeff)], [raw, adjusted]),
    ("calibrated", [], limits),
):
    (line,) = [f for f in output if f[0] == label]
    assert not counts or list(map(int, line[2:4])) == counts
    np.testing.assert_allclose(np.array(line[-2:], float), values, atol=1e-7, rtol=0)
