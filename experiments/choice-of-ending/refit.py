"""Reinsert third-role barriers, then refit L on shifted as well as observed histories."""

from pathlib import Path
import sys
from collections import defaultdict
from runpy import run_path

import numpy as np
from scipy.special import log_softmax

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases
import history


def insert_breaks(data, repo, src, include_gaps=False):
    reader = run_path(str(repo / "experiments/half-second/sections.py"))
    meta = reader["rows"](
        data / "roles.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    )
    orig = reader["rows"](
        data / "dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    )
    parts = reader["crosswalk"](meta, orig)
    for key, rows in src[0]["S19A"].items():
        for i, r in meta.items():
            if int(r["Whale"]) > 2 and (r["Tag"], r["REC"], parts.get(i, "")) == key[1:]:
                # An empty gap list is a hard break in both readers.
                g = []
                if include_gaps and int(r["nClicks"]) <= 41:
                    g = [cases.D(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"]))]
                rows.append((cases.D(r["TsTo"]), i, g, int(r["Whale"]), ""))


def folds(rows):
    groups = defaultdict(list)
    for d in sorted({r.day for r in rows}):
        te = [i for i, r in enumerate(rows) if r.day == d]
        ids = {rows[i].idn for i in te} - {""}
        tr = tuple(
            i
            for i, r in enumerate(rows)
            if r.panel == "early" and abs((r.day - d).days) > 1 and r.idn not in ids
        )
        groups[tr].extend(te)
    return [
        (np.array(tr), np.array(te), cases.weights([rows[i] for i in tr]))
        for tr, te in groups.items()
    ]


def refit(X, y, groups, w):
    loss = np.empty(len(y))
    for tr, te, weights in groups:
        b, i = history.solve(X, y, tr, weights)
        loss[te] = -log_softmax(X[te] @ b + i, axis=1)[np.arange(len(te)), y[te]] / np.log(2)
    return w @ loss


def main(data, repo, draws):
    src, lag = cases.inputs(data, repo)
    insert_breaks(data, repo, src)
    rows, x, h, d, slots = history.collect(src, lag)
    y = np.array([r.y for r in rows])
    weights = np.zeros((3, len(rows)))
    for j, p in enumerate(cases.panels):
        take = np.array([r.panel == p for r in rows])
        print(p, take.sum(), flush=True)
        weights[j, take] = cases.weights([r for r in rows if r.panel == p]) / take.sum()
    groups = folds(rows)
    print("unique fits per scenario", len(groups))
    designs = [history.design(x, h, d, k) for k in range(3)]
    reference = np.array([refit(m[2], y, groups, weights) for m in designs])
    obs = reference - np.array([refit(m[4], y, groups, weights) for m in designs])
    print("H bits per call, then H minus L. Rows prefix 1,2,3. Columns early late May.")
    print(reference, obs, sep="\n", flush=True)
    if not draws:
        return
    rng = np.random.default_rng(2021)
    delta = np.empty((draws, 3, 3))
    # Reuse one shift for all references to the same call, across every fold.
    order = np.arange(len(d))
    for (_, own), ids in slots.items():
        if not own:
            assert np.all(np.diff(ids) > 0)
    for j in range(draws):
        for (_, own), ids in slots.items():
            if not own:
                order[ids] = np.roll(ids, -rng.integers(len(ids)))
        shifted = history.design(x, h, d[order], 0)[4][:, -12:]
        for k, m in enumerate(designs):
            X = np.column_stack([m[2], shifted])
            delta[j, k] = reference[k] - refit(X, y, groups, weights)
        if (j + 1) % 50 == 0:
            print("completed", j + 1, flush=True)
    print("strict wins", np.sum(obs > delta, axis=0))
    print("2.5,50,97.5 percentiles", np.quantile(delta, [0.025, 0.5, 0.975], axis=0))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), 0 if "--quick" in sys.argv else 999)
