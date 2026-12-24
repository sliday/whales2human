"""Cross-check audit.py --detail from CSV with #737's second reader and SciPy."""

import csv
import importlib.util
import itertools
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

path = Path(__file__).resolve().parents[1] / "wearer_join_check.py"
spec = importlib.util.spec_from_file_location("reader", path)
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)
S = reader.SEC


def reconstruct(root):
    reader.D = root
    reader.check_hashes()
    rows, dates = reader.load()
    reader.set_flags(rows, dates)
    clusters = reader.clusters(rows)
    cases, exclusions, reasons = reader.build_cases(rows, dates, clusters)
    print(exclusions, reasons)
    with (root / reader.S19A).open(encoding="utf-8-sig", newline="") as f:
        label = {i: r["Whale"].strip() for i, r in enumerate(csv.DictReader(f), 2)}

    records, risk, actual, counts, multiple = [], [], [], [], []
    seen, doubles, survivors, proxy, separate = set(), [], [], [], []
    days = []
    for tag, (ordered, _) in clusters.items():
        local = [c for c in cases if c["tag"] == tag]
        own = [a for a in ordered if a.role == "W"]
        other = [a for a in ordered if a.role == "O"]
        clicks = sorted(x for b in own for x in b.clicks)
        due = {}
        for a, b in itertools.pairwise(own):
            p = b.start - a.start
            if a.cl == b.cl and 1.5 <= p / S <= 8:
                due[b.line] = (b.start + p) / S
        by_role = defaultdict(list)
        for a in other:
            by_role[label[a.line]].append(a.start)
        beats = []
        for times in by_role.values():
            for a, b in itertools.pairwise(times):
                if 3 * S <= 2 * (b - a) <= 16 * S:
                    beats.extend(b + d for d in (b - a, 2 * (b - a)) if d <= 12 * S)
        for c in local:
            if not c["event"]:
                continue
            days.append(c["date"])
            risk.append(len(records))
            multiple.append(False)
            for m in local:
                if m["fu"] + S // 10**9 < c["fu"]:
                    continue
                t = m["E"] + c["fu"]
                recent = [r for r in other if 0 < t - r.start <= S]
                n = len(recent)
                assert n <= 2
                if n == 2:
                    a, b = recent
                    assert label[a.line] != label[b.line]
                    seen.add((a.line, b.line))
                    multiple[-1] = True
                if c is m:
                    actual.append(len(records))
                    counts.append(n)
                    if n == 2:
                        target = rows[c["target"] - 2]
                        doubles.append(target.line)
                        if (
                            min(abs(x - y) for x in a.clicks for y in b.clicks) > reader.MS
                            and min(abs(x - y) for x in a.clicks + b.clicks for y in clicks)
                            > reader.MS
                            and (
                                a.n != b.n
                                or any(abs(x - y) * 1000 > 2 for x, y in zip(a.icis, b.icis))
                            )
                        ):
                            survivors.append(target.line)
                            if (
                                a.complete
                                and b.complete
                                and a.end > b.start
                                and a.ipi
                                and b.ipi
                                and abs(a.ipi - b.ipi) * 10 > 1
                            ):
                                proxy.append(target.line)
                                if (
                                    target.ipi
                                    and min(abs(target.ipi - z.ipi) for z in recent) * 10 > 1
                                ):
                                    separate.append(target.line)
                q = due.get(m["line"])
                records.append(
                    [
                        q is not None and abs(t / S - q) <= 0.5,
                        q is None,
                        np.log1p(sum(0 < t - r.start <= 60 * S for r in own)),
                        np.log1p(sum(S < t - r.start <= 60 * S for r in other)),
                        any(2 * abs(t - r) <= S for r in beats),
                        np.log(1 + min(n, 1)),
                        np.log(1 + n),
                    ]
                )
    print("pairs, events, clean, proxy, apart", len(seen), doubles, survivors, proxy, separate)
    assert (len(seen), len(doubles), len(survivors), len(proxy), len(separate)) == (43, 10, 5, 4, 1)
    return (
        np.array(records),
        np.array(risk),
        np.array(actual),
        np.array(days),
        [c["target"] for c in cases if c["event"]],
        counts,
        multiple,
    )


def check(root, report):
    X, start, event, days, targets, n, many = reconstruct(root)
    lines = [r.split() for r in report.read_text().splitlines() if r.startswith("score ")]
    assert [int(r[1]) for r in lines] == targets
    assert [int(r[2]) for r in lines] == n and [int(r[3]) for r in lines] == many
    expected = np.array([[float(r[j]) for j in (4, 5, 6, -1)] for r in lines])
    scores = np.empty_like(expected)
    lengths = np.diff(np.r_[start, len(X)])
    for d in sorted(set(days)):
        train = days != d
        for k, cols in enumerate(([0, 1, 2, 3, 4], [0, 1, 2, 3, 4, 5], [0, 1, 2, 3, 4, 6])):
            matrix = X[:, cols]

            def objective(beta, matrix=matrix, train=train):
                eta = matrix @ beta
                weights = np.exp(eta)
                mass = np.add.reduceat(weights, start)
                loss = np.sum((np.log(mass) - eta[event])[train]) + beta @ beta / 2
                grad = (
                    matrix.T @ (weights * np.repeat(train / mass, lengths))
                    - matrix[event[train]].sum(0)
                    + beta
                )
                return loss, grad

            fit = minimize(objective, np.zeros(len(cols)), jac=True, method="BFGS", tol=1e-8)
            for out in [k, 3] if k == 2 else [k]:
                eta = (X[:, :6] if out == 3 else matrix) @ fit.x
                scores[~train, out] = (eta[event] - np.log(np.add.reduceat(np.exp(eta), start)))[
                    ~train
                ]
    print(
        "events, risk members, max difference", len(event), len(X), np.abs(expected - scores).max()
    )
    np.testing.assert_allclose(scores, expected, rtol=0, atol=1e-6)


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]))
