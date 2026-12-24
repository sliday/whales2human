"""A prefix-by-context decomposition of conditional log score."""

from pathlib import Path
from runpy import run_path
import numpy as np
import sys
from math import log
from collections import defaultdict
from scipy.special import log_softmax
from scipy.optimize import minimize
from datetime import date

base = run_path(str(Path(__file__).with_name("cases.py")))
D = base["D"]
labels = ["G", "P", "H", "A", "L", "I", "PA"]


def collect(src, lag, mode="main", target=1, drop=None):
    rows, _ = base["make"](src, lag, mode, target)
    rows = [r for r in rows if r.day != drop]
    mapping = {}
    symbol = lambda g: lag["core"]["symbol"](g, "main")
    desc = [[0] * 6]
    slots = defaultdict(list)
    for panel, k, block, omit in lag["blocks"](src, mode):
        if panel not in base["panels"]:
            continue
        past = []
        for pos, r in enumerate(block):
            t, i, g, role, _ = r
            s = symbol(g)
            if i in omit or s is None:
                past = []
                continue
            if past and not 0 < t - past[-1][0][0] <= 10:
                past = []
            if not past:
                key = (panel, k, pos)
            past = [p for p in past if t - p[0][0] <= 30]
            if role == target:
                a = []
                for side in [target, 3 - target]:
                    used = []
                    for h, j in reversed(past):
                        if h[3] != side:
                            continue
                        if h[0] + sum(h[2]) > t - D(".1"):
                            break
                        used.append(j)
                        if len(used) >= 3:
                            break
                    a.append(used + [0] * (3 - len(used)))
                mapping[key, pos] = a
            j = len(desc)
            desc.append([log(g[0]), log(g[1]), base["ratio"](g), s == 0, s == 2, len(g) == 2])
            slots[key, role == target].append(j)
            past.append((r, j))
    h = np.array([mapping[r.key, r.pos] for r in rows])
    x = np.array([r.x for r in rows])
    assert np.all(h[:, 0, 0] > 0) and np.array_equal(h[:, 1, 0] > 0, x[:, 19])
    desc = np.array(desc)
    assert np.allclose(desc[h[:, 0, 0], 2], x[:, 9])
    return rows, x, h, desc, slots


def design(x, h, d, clock):
    present = h > 0
    counts = present.sum(2)
    a = d[h]
    latest = a[:, :, 0]
    older = a[:, :, 1:].sum(2) / np.maximum(1, counts[:, :, None] - 1)
    code = a[:, :, :, 4] - a[:, :, :, 3]
    shares = ((code == code[:, 0, 0, None, None]) & present).sum(2) / np.maximum(1, counts)
    own, other = shares.T
    features = [
        np.c_[x[:, 15:22], counts, x[:, [[], [0, 4], [0, 4, 1, 5, 6, 2, 3]][clock]]],
        latest[:, 0],
        older[:, 0],
        latest[:, 1],
        older[:, 1],
    ]
    inter = np.c_[other, other * own]
    if clock:
        inter = np.c_[inter, other * abs(x[:, 0] - latest[:, 0, 0])]
    return [np.column_stack(features[:i]) for i in range(1, 6)] + [
        np.column_stack(features + [inter]),
        np.column_stack([features[i] for i in [0, 1, 3]]),
    ]


def solve(X, y, tr, w):
    mu = np.average(X[tr], axis=0, weights=w)
    sd = np.sqrt(np.average((X[tr] - mu) ** 2, axis=0, weights=w))
    sd[sd < 1e-8] = 1
    a = np.c_[np.ones(len(tr)), (X[tr] - mu) / sd]
    truth = np.eye(4)[y[tr]]

    def fun(b):
        lp = log_softmax(a @ b.reshape(-1, 4), axis=1)
        return -w @ (lp * truth).sum(1) + 2 * b @ b, (
            a.T @ (w[:, None] * (np.exp(lp) - truth))
        ).ravel() + 4 * b

    fit = minimize(
        fun,
        np.zeros(4 * a.shape[1]),
        jac=True,
        method="L-BFGS-B",
        options={"ftol": 1e-13, "gtol": 1e-8, "maxiter": 2000},
    )
    assert fit.success and max(abs(fit.jac)) < 0.001
    coef = fit.x.reshape(-1, 4)
    b = coef[1:] / sd[:, None]
    return b, coef[0] - mu @ b


def rotated(h, slots, own):
    rng = np.random.default_rng(1853)
    change = np.tile(np.arange(1 + max(max(s) for s in slots.values()), dtype=np.int32), (999, 1))
    for (key, is_own), ids in slots.items():
        if is_own == own:
            n = len(ids)
            change[:, ids] = np.array(ids)[(np.arange(n) + rng.integers(n, size=(999, 1))) % n]
    return change[:, h[:, int(not own)]]


def apply(rows, x, h, d, slots, clock, full):
    mats = design(x, h, d, clock)
    y = np.array([r.y for r in rows])
    lp = np.zeros((len(rows), len(mats), 4))
    shuffled = {}
    if full:
        for own in (False, True):
            shuffled[own] = rotated(h, slots, own), np.zeros((999, len(rows)))
    for day in sorted(set(r.day for r in rows)):
        te = np.flatnonzero([r.day == day for r in rows])
        ids = {rows[i].idn for i in te} - {""}
        tr = np.flatnonzero(
            [r.panel == "early" and abs((r.day - day).days) > 1 and r.idn not in ids for r in rows]
        )
        w = base["weights"]([rows[i] for i in tr])
        for j, X in enumerate(mats):
            b, i = solve(X, y, tr, w)
            lp[te, j] = log_softmax(X[te] @ b + i, axis=1)
            if full and j in [2, 4]:
                idx, loss = shuffled[j == 2]
                v = idx[:, te]
                latest = d[v[:, :, 0]]
                older = (d[v[:, :, 1]] + d[v[:, :, 2]]) / np.maximum(1, (v[:, :, 1:] > 0).sum(2))[
                    :, :, None
                ]
                logits = X[te, :-12] @ b[:-12] + i + latest @ b[-12:-6] + older @ b[-6:]
                loss[:, te] = -log_softmax(logits, axis=2)[:, np.arange(len(te)), y[te]] / np.log(2)
    loss = -lp[np.arange(len(rows)), :, y] / np.log(2)
    return loss, lp, shuffled


def report(name, data, full):
    rows, x, h, d, slots = data
    y = np.array([r.y for r in rows])
    for clock in range(3):
        loss, lp, shuffled = apply(*data, clock, full)
        for panel in base["panels"]:
            ix = np.array([r.panel == panel for r in rows])
            if not ix.any():
                continue
            w = np.zeros(len(rows))
            w[ix] = base["weights"]([r for r, k in zip(rows, ix) if k]) / ix.sum()
            m = w @ loss
            print(
                name,
                clock,
                panel,
                sum(ix),
                "bits",
                m.round(6),
                "H-L",
                round(m[2] - m[4], 7),
                "A-L",
                round(m[3] - m[4], 7),
                "L-I",
                round(m[4] - m[5], 7),
            )
            if not full:
                continue
            print(
                "pooled",
                loss[ix].mean(0).round(5),
                "accuracy",
                (w @ (lp.argmax(2) == y[:, None])).round(4),
                "Brier",
                (w @ ((np.exp(lp) - np.eye(4)[y, None, :]) ** 2).sum(2)).round(4),
            )
            for own, (idx, l) in shuffled.items():
                a, b = (0, 2) if own else (2, 4)
                g = m[a] - l @ w
                print(
                    "rot",
                    clock,
                    panel,
                    "own",
                    own,
                    "won",
                    sum(g < m[a] - m[b] - 1e-12),
                    "reference",
                    np.quantile(g, [0.025, 0.5, 0.975]),
                )
            for key in ["day", "idn"]:
                part = np.array([getattr(r, key) for r in rows])
                for level in sorted(set(part[ix]) - {""}):
                    use = ix & (part != level)
                    if not use.any():
                        continue
                    q = base["weights"]([r for r, k in zip(rows, use) if k]) @ loss[use] / use.sum()
                    print(
                        clock,
                        panel,
                        "drop",
                        key,
                        level,
                        "G-H H-L",
                        round(q[0] - q[2], 6),
                        round(q[2] - q[4], 6),
                    )
            triple = ix & (h[:, 1, 2] > 0)
            used = set()
            count = 0
            # Disjoint spans include every slot from oldest of A3 and P3 through D.
            end = {}
            for r, z, valid in zip(rows, h, triple):
                if valid and int(z[z > 0].min()) > end.get(r.key, -1):
                    end[r.key] = slots[r.key, True][sum(j <= z[0, 0] for j in slots[r.key, True])]
                    count += 1
            if triple.any():
                print("triples", clock, panel, sum(triple), count, loss[triple].mean(0).round(6))


if __name__ == "__main__":
    src, lag = base["inputs"](*map(Path, sys.argv[1:3]))
    print("columns", labels)
    report("main", collect(src, lag), True)
    for mode, role in [("strict", 1), ("labelled", 1), ("min", 1), ("main", 2)]:
        report(mode + str(role), collect(src, lag, mode, role), False)
    report("dropMarch", collect(src, lag, drop=date(2015, 3, 2)), False)
