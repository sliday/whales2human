"""Rejoin from the donor grid and enumerate every circular cut of each common run."""

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
import runpy

import numpy as np

# Share source decoding with the forecast. Use #1295's reverse join and
# prefix likelihoods with a separate fit instead of the sequential scorer.
audit = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-agreement/check.py"))
model = audit["model"]
shifts = (-15, 0, 15)


def refit(train, test, n, target):
    """Same penalty, direct sums for the gradient and Hessian (no matmul)."""
    counts = Counter(k[:2] for k in train)
    w = np.array([1 / counts[k[:2]] for k in train])
    x = np.array([r[0][:n] for r in train.values()])
    y = np.array([r[target] for r in train.values()])
    new = np.array([r[0][:n] for r in test.values()])
    mean = (w[:, None] * x).sum(axis=0) / w.sum()
    sd = np.sqrt((w[:, None] * (x - mean)**2).sum(axis=0) / w.sum())
    sd[sd < 1e-10] = 1
    design = np.column_stack([np.ones(len(w)), (x - mean) / sd])
    beta = np.zeros(n + 1)
    penalty = np.r_[0, np.ones(n) * 10]
    for _ in range(50):
        p = 1 / (1 + np.exp(-(design * beta).sum(axis=1)))
        g = (design * (w * (p - y))[:, None]).sum(axis=0) + penalty * beta
        h = np.einsum("ij,ik,i->jk", design, design, w * p * (1 - p)) + np.diag(penalty)
        step = np.linalg.solve(h, g)
        beta -= step
        if np.max(np.abs(step)) < 1e-10:
            return beta[0] + (((new - mean) / sd) * beta[1:]).sum(axis=1)
    raise ArithmeticError("Fit did not converge")


def split(run):
    """Return totals for R, L, D. Row zero is the original timing."""
    x, y, p, q = np.asarray(run).T
    flag = np.stack([np.roll(x, i) for i in range(len(x))])
    change = (flag - q) * np.log(1.5)
    gain = y * change - np.log1p(p * np.expm1(change))
    raises = (gain * flag).sum(axis=1)
    cuts = (gain * (1 - flag)).sum(axis=1)
    by_cut = np.column_stack([raises, cuts, raises - cuts])
    return np.r_[by_cut[0], by_cut.mean(axis=0)]


def recount(tags, train, names):
    views = {s: audit["rejoin"](train, tags, names, s) for s in shifts}
    keys = set.intersection(*(set(v) for v in views.values()))
    times = {(b, r): t for b in names for r, t in zip(tags[b].row, tags[b].t)}
    ordered = sorted(keys, key=lambda k: (k[0], times[k[:2]]))
    scores = {}
    for s, view in views.items():
        runs, previous = [], None
        for key in ordered:
            b, row, a = key
            t = times[b, row]  # tenths of a second
            if previous != (b, t - 600):
                runs.append([])
            previous = b, t
            ar, x, y, p, q, _, _ = view[key]
            lag = t - times[a, ar] - 600 - 10 * (s if a == names[1] else -s)
            assert 300 <= lag < 900 and y == views[0][key][2]
            runs[-1].append((x, y, p, q))
        n = len(keys)
        marked = sum(view[k][1] for k in keys)
        assert n >= 100 and min(marked, n - marked) >= 20, "Inconclusive coverage"
        scores[s] = sum(map(split, runs)) / n
        print(*names, s, n, marked, len(runs), scores[s])
    return n, sum(views[0][k][2] for k in keys), scores


def main(folder):
    model["fit"] = refit  # only the private module loaded above by runpy
    tags = model["source"]["read"](folder, False)
    train = {k: v for names in model["EARLY"].values()
             for k, v in audit["old"]["join"](tags, names)[0].items()}
    np.set_printoptions(precision=10, linewidth=140)
    print("tags shift n marked runs [R L D rotated_R rotated_L rotated_D]")
    groups = {g: recount(tags, train, names) for g, names in model["LATE"].items()}
    counts = tuple(map(sum, zip(*(v[:2] for v in groups.values()))))
    assert counts == (2871, 1172), counts
    print("targets / B starts", *counts)
    for omit in (None, *groups):
        keep = [v[2] for g, v in groups.items() if g != omit]
        grid = np.mean(list(product(*(v.values() for v in keep))), axis=1)
        if omit is None:
            total = grid[:, 0] + grid[:, 1]
            assert np.allclose([total.min(), total.max()], [.000165, .001901], atol=5e-7, rtol=0)
        actual = grid[:, [0, 2]]
        margins = np.column_stack([actual, actual - grid[:, [3, 5]]])
        print("omit", omit, "nominal", np.mean([v[0] for v in keep], axis=0))
        print("min R, D and excesses", margins.min(axis=0),
              "pass", np.all(margins > 0, axis=1).sum(), "of", len(grid))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    main(parser.parse_args().folder)
