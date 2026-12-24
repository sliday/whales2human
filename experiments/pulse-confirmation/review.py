"""Post hoc diagnostics for #1808. Run from the repository root."""

import runpy
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import xlrd
from scipy.special import expit, logit

replay = runpy.run_path(str(Path(__file__).with_name("run.py")))


def losses(x, y, u, v):
    """Newton fit, independent of the primary downstream optimizer."""
    mu, sd = x.mean(axis=0), np.maximum(x.std(axis=0), 1e-6)
    train, test = [
        np.column_stack((np.ones(len(z)), np.clip((z - mu) / sd, -10, 10)))
        for z in (x, u)
    ]
    b = np.zeros(train.shape[1])
    ridge = np.diag([0] + [10] * x.shape[1])
    for _ in range(50):
        p = expit(train @ b)
        g = train.T @ (p - y) + ridge @ b
        if abs(g).max() < 1e-8:
            return np.logaddexp(0, (1 - 2 * v) * (test @ b))
        h = (train.T * (p * (1 - p))) @ train + ridge
        b -= np.linalg.solve(h, g)
    raise ArithmeticError("no convergence")


def file_rows(rows, levels, score, tally):
    b = {int(100 * t) for r in rows if r.role for t in r.clicks}
    a = [(int(r.a * 100), int(r.clicks[1] * 100)) for r in rows if not r.role]
    ends = replay["confirmations"](levels)
    seen = set()
    donors = [int(100 * r.a) for r in rows if r.role]
    for t, base, raw, _, marked, _, y, _recent, _covered in replay["clocks"](
        rows, levels, score
    ):
        band = np.arange(t - 80, t - 20)
        ok = band[ends[band] <= t]
        conf = max(score[ok], default=0)
        pairs = [(j, k) for j, k in a if t - 80 <= j < t - 20]
        seen.update(pairs)
        arrived = [(j, k) for j, k in pairs if k < t]
        gap = any(6 <= k - j <= 45 for j, k in arrived)
        if tally is not None:
            for label, idx in (("raw", band), ("ready", ok)):
                candidates = [i for i in idx if score[i] >= 0.01]
                if not candidates:
                    continue
                if not marked:
                    tally[label, "no A"] += 1
                    tally[label, "all B"] += int(all(i in b for i in candidates))
                if label == "ready":
                    best = max(candidates, key=score.__getitem__)
                    tally["ready"] += 1
                    tally["B mark in confirming frame"] += int(ends[best] - 1 in b)
                elif y and t < min(ends[candidates]) < np.inf:
                    first = min(ends[candidates])
                    start = min(100 * r.a for r in rows if r.role and 100 * r.a >= t)
                    tally["late"] += 1
                    tally["late and listed lost"] += int(marked and not arrived)
                    tally["frame starts after B"] += int(first - 1 > start)
            if marked and not arrived:
                tally["lost listed", y] += 1
                if y:
                    start = min(100 * r.a for r in rows if r.role and 100 * r.a >= t)
                    tally["later boundary before B"] += int(
                        any(
                            k + 1 < start and k + 1 - 80 <= j < k + 1 - 20
                            for j, k in pairs
                        )
                    )
            tally["empty confirmation"] += int(not len(ok))
        yield [y, *base, raw, conf, marked, bool(arrived), gap]
    if tally is not None:
        tally["represented"] += len(seen)
        tally["eligible"] += sum(
            j + 45 < len(score)
            and 6 <= k - j <= 40
            and any(abs(k0 - j) >= 200 and k0 < len(score) for k0 in donors)
            for j, k in seen
        )


def summary(ids, gains):
    files, counts = np.unique(ids, return_counts=True)
    total = np.array([gains[ids == f].sum(0) for f in files])
    weights = np.random.default_rng(1808).multinomial(
        len(files), np.full(len(files), 1 / len(files)), size=50000
    )
    boot = (weights @ total) / (weights @ counts)[:, None]
    for label, values in zip(
        ("raw", "confirmed", "logit raw", "logit confirmed", "difference"),
        np.vstack(
            [gains.mean(0), boot.std(0), np.quantile(boot, [0.025, 0.975], axis=0)]
        ).T,
    ):
        print(label, "gain, bootstrap SD, 95% limits", values.round(5))


def audit(data, sheets, drop=False):
    for date in ("140", "143"):
        test = [f for f in data if f[2:5] == date]
        train = [f for f in data if f not in test]
        scores = replay["detector"](data, train, test)
        tally = Counter()
        groups = {
            f: list(file_rows(sheets[f], data[f][1], s, tally if f in test else None))
            for f, s in scores.items()
        }
        x, u = [np.vstack([groups[f] for f in names]) for names in (train, test)]
        compare(date, x, u, test, groups, tally, drop)


def compare(date, x, u, test, groups, tally, drop):
    y, v = x[:, 0], u[:, 0]
    base = losses(x[:, 1:-5], y, u[:, 1:-5], v)

    def gain(cue):
        return 1000 * (
            base
            - losses(
                np.column_stack([x[:, 1:-5], cue[: len(x)]]),
                y,
                np.column_stack([u[:, 1:-5], cue[len(x) :]]),
                v,
            )
        )

    raw, confirmed, listed, arrived, gap = np.vstack([x, u])[:, -5:].T
    print(
        date,
        "n, targets, probability gains",
        len(v),
        int(v.sum()),
        gain(raw).mean(),
        gain(confirmed).mean(),
    )
    if drop:
        return
    print(tally)
    print("listed, second, gap", *[gain(z).mean() for z in (listed, arrived, gap)])
    ids = np.repeat(test, [len(groups[f]) for f in test])
    for eps in (1e-12, 1e-9, 1e-6):
        r, c = (gain(logit(np.clip(z, eps, 1 - eps))) for z in (raw, confirmed))
        print("floor", eps, r.mean(), c.mean())
        if eps == 1e-12:
            summary(ids, np.column_stack([gain(raw), gain(confirmed), r, c, c - r]))


if __name__ == "__main__":
    root = Path(sys.argv[1]) / "S04"
    data, sheets = replay["inputs"](root)
    for tag in ("140a", "140b", "143a"):
        values = []
        for f in sheets:
            if f.startswith("sw" + tag):
                table = xlrd.open_workbook(str(root / (f + ".xls"))).sheet_by_index(0)
                values.extend(
                    table.cell_value(i, 3)
                    for i in range(1, table.nrows)
                    if table.cell_value(i, 1) == 1
                )
        print(tag, "B IPI", len(values), min(values), max(values))
    audit(data, sheets)
    print("refit without sw140b 25")
    audit({f: d for f, d in data.items() if f != "sw140b_Coda_25"}, sheets, True)
