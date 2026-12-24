"""Four-outcome prediction on already supplied role-1 starts."""

from runpy import run_path
from pathlib import Path
import sys
from math import log
from datetime import date
from decimal import Decimal as D
from collections import Counter, defaultdict
from typing import NamedTuple
import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax, log_softmax


def ratio(g):
    return log(g[-1] * (len(g) - 1) / sum(g[:-1]))


def history(past, role, t):
    subset = [r for r in past if r[3] == role]
    out = []
    for u in subset[::-1][:3]:
        if u[0] + sum(u[2]) > t - D(".1"):
            break
        out.append(u)
    return subset, out


def inputs(data, repo):
    lag = run_path(str(repo / "experiments/intervening-call/run.py"))
    return lag["sources"](data), lag


def weights(rows):
    count = Counter(r.day for r in rows)
    return np.array([len(rows) / len(count) / count[r.day] for r in rows])


panels = ["early", "late", "S04"]


class Row(NamedTuple):
    panel: str
    day: date
    idn: str
    key: tuple
    pos: int
    left: int
    a: int
    p: int
    y: int
    x: list
    recent: bool
    t: D
    orig: int


def features(g, t, past, own, other, history, a, symbol):
    p = history[0]
    v = p[2]
    u, w = map(log, g[:2])
    s = symbol(v)
    n = 0
    for r in past[::-1]:
        if r[3] != p[3]:
            break
        n += 1
    recent = bool(a and a[0] > p[0])
    return list(
        map(
            float,
            [
                u,
                w,
                log(sum(g[:2])),
                abs(w - u),
                u * u,
                w * w,
                u * w,
                log(v[0] / g[0]),
                log(v[1] / g[1]),
                ratio(v),
                log(sum(v)),
                log(len(v) + 1),
                s == 0,
                s == 2,
                np.mean([symbol(h[2]) == s for h in history]),
                t - p[0],
                len(own),
                len(other),
                n,
                bool(a),
                t - a[0] if a else 30,
                recent,
            ],
        )
    )


def make(src, lag, mode="main", role=1):
    symbols = lag["core"]["symbol"]

    def symbol(g):
        return symbols(g, "main")

    ids = {k[1]: r[4] for k, v in src[0]["S19A"].items() for r in v if r[4] and r[3] == 1}
    rows = []
    segments = defaultdict(list)
    for panel, k, block, omit in lag["blocks"](src, mode):
        if panel not in panels:
            continue
        past = []
        for pos, row in enumerate(block):
            t, i, g, r, idn = row
            s = symbol(g)
            if i in omit or s is None:
                past = []
                continue
            if past and not 0 < t - past[-1][0] <= 10:
                past = []
            if not past:
                key = (panel, k, pos)
            past = [p for p in past if t - p[0] <= 30]
            if r == role:
                own, h = history(past, role, t)
                other, j = history(past, 3 - role, t)
                if h:
                    a = j[0] if j else None
                    loc = len(segments[key]) - 1 if a else -1
                    if a:
                        assert segments[key][loc][0] == a[0]
                    v = features(g, t, past, own, other, h, a, symbol)
                    assert features(g[:2], t, past, own, other, h, a, symbol) == v
                    left = pos - len(past) + past.index(min(h[0], a) if a else h[0])
                    rows.append(
                        Row(
                            panel,
                            date.fromisoformat(k[0]),
                            ids.get(k[1], ""),
                            key,
                            pos,
                            left,
                            loc,
                            symbol(h[0][2]),
                            s if len(g) > 2 else 3,
                            v,
                            bool(v[-1]),
                            t,
                            i,
                        )
                    )
            else:
                segments[key].append((t, s, sum(g), pos))
            past.append(row)
    return rows, segments


def model(x, y, tr, te, w):
    mu = np.average(x[tr], axis=0, weights=w)
    sd = np.sqrt(np.average((x[tr] - mu) ** 2, axis=0, weights=w))
    X = np.column_stack([np.ones(len(x)), (x - mu) / np.where(sd < 1e-8, 1, sd)])
    z = X[tr]
    targets = np.eye(4)[y[tr]]

    def obj(b):
        lp = log_softmax(z @ b.reshape(-1, 4), axis=1)
        loss = -w @ (targets * lp).sum(1) + 2 * b @ b
        return loss, (z.T @ (w[:, None] * (np.exp(lp) - targets))).ravel() + 4 * b

    fit = minimize(
        obj,
        np.zeros(X.shape[1] * 4),
        jac=True,
        method="L-BFGS-B",
        options={"ftol": 1e-14, "gtol": 1e-9, "maxiter": 2000},
    )
    assert fit.success and max(abs(fit.jac)) < 0.0002
    return softmax(X[te] @ fit.x.reshape(-1, 4), axis=1)


def forecast(rows, drop=None):
    x = np.array([r.x for r in rows])
    y = np.array([r.y for r in rows])
    out = np.zeros((len(rows), 4))
    for d in sorted({r.day for r in rows}):
        te = np.array([i for i, r in enumerate(rows) if r.day == d])
        ids = {rows[i].idn for i in te} - {""}
        tr = np.array(
            [
                i
                for i, r in enumerate(rows)
                if r.panel == "early"
                and abs((r.day - d).days) > 1
                and r.idn not in ids
                and drop not in (r.day, r.idn)
            ]
        )
        assert len(tr) > 0
        out[te] = model(x, y, tr, te, weights([rows[i] for i in tr]))
    return out


def labels(rows, segs):
    return np.array([segs[r.key][r.a][1] if r.a >= 0 else -1 for r in rows])


def disjoint(rows, mask):
    end = {}
    selection = np.zeros(len(rows), bool)
    for i, r in enumerate(rows):
        if mask[i] and r.left > end.get(r.key, -1):
            end[r.key] = r.pos
            selection[i] = True
    return selection


def support(rows, segments, p):
    m = p[:, :3].argmax(1)
    a = labels(rows, segments)
    own = np.array([r.p for r in rows])
    y = np.array([r.y for r in rows])
    conflict = (a >= 0) & (a != m) & (m == own)
    info = conflict & (y != m) & (y < 3)
    choices = np.array([len(set(z[1] for z in segments[r.key])) > 1 for r in rows])
    print(
        "panel starts history conflict discordant informative informative-disjoint movable-conflict"
    )
    for k in sorted({r.day for r in rows}) + panels:
        ix = np.array([k in (r.day, r.panel) for r in rows])
        print(
            k,
            *(
                int((ix & v).sum())
                for v in (
                    ix,
                    a >= 0,
                    conflict,
                    disjoint(rows, conflict),
                    info,
                    disjoint(rows, info),
                    choices & conflict,
                )
            ),
        )


if __name__ == "__main__":
    rows, segments = make(*inputs(*map(Path, sys.argv[1:3])))
    support(rows, segments, forecast(rows))
