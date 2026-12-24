"""Post-score denominators, alternative readings and concentration after independent review."""

import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases as cs
import refit
import score


def gains(rows, p, a):
    m = p[:, :3].argmax(1)
    own = np.array([r.p for r in rows])
    y = np.array([r.y for r in rows])
    conflict = (own == m) & (a >= 0) & (a != m)
    info = conflict & (y < 3) & (y != m)
    return score.gain(a, p, y, m, own), conflict, info


def mean_gain(rows, ix, delta):
    w = cs.weights([rows[i] for i in ix])
    return w @ delta[ix] / len(ix)


def detail(rows, seg, p, a, src, lag):
    shifts = score.rotate(rows, seg)
    print("segment order", list(dict.fromkeys(key[0] for key in seg)))
    print(
        "segments by panel and length one", Counter((k[0], len(v) == 1) for k, v in seg.items())
    )
    delta, c, info = gains(rows, p, a)
    future = np.array(
        [
            next((sym for t, sym, _, _ in seg[r.key] if r.t < t <= r.t + 30), -1)
            if r.a >= 0
            else -1
            for r in rows
        ]
    )
    later = gains(rows, p, future)[0]
    m = p[:, :3].argmax(1)
    directed = p.copy()
    i = np.flatnonzero(c)
    directed[i, a[i]] *= 1.5
    directed[:, :3] *= ((1 - p[:, 3]) / directed[:, :3].sum(1))[:, None]
    generic = p.copy()
    u = np.arange(len(rows))
    generic[:, :3] *= ((1 - p[:, 3] - directed[u, m]) / (1 - p[:, 3] - p[u, m]))[:, None]
    generic[u, m] = directed[u, m]
    print(
        "winner changes: directed/generic, directed/baseline, generic/baseline",
        *[
            sum(x[i].argmax(1) != y[i].argmax(1))
            for x, y in ((directed, generic), (directed, p), (generic, p))
        ],
    )
    blocks = {(panel, k): block for panel, k, block, _ in lag["blocks"](src, "main")}
    for group in cs.panels:
        ix = np.flatnonzero([r.panel == group for r in rows])
        ns = ix[future[ix] >= 0]
        print(
            group,
            "past and future, all / restricted",
            *[(len(v), mean_gain(rows, v, delta), mean_gain(rows, v, later)) for v in (ix, ns)],
        )
        selected = ix[info[ix]]
        if group != "S04":
            marked = []
            for i in selected:
                row = rows[i]
                pos = seg[row.key][row.a][3]
                marked.append(blocks[row.key[:2]][pos][1] in src[2])
            print("same-date cross-tag gap matches", sum(marked), len(marked))
        print("support", Counter(str(rows[i].day) for i in selected))
        w = cs.weights([rows[i] for i in ix]) / len(ix)
        null = (
            score.gain(
                shifts[:, ix],
                p[ix],
                np.array([rows[i].y for i in ix]),
                m[ix],
                np.array([rows[i].p for i in ix]),
            )
            @ w
        )
        print(
            "strict / ties",
            sum(null < w @ delta[ix] - 1e-12),
            sum(abs(null - w @ delta[ix]) <= 1e-12),
        )
        for day in sorted({rows[i].day for i in ix}):
            hit = np.array([rows[i].day == day for i in ix])
            print(
                day,
                len(ix[hit]),
                "contribution",
                w[hit] @ delta[ix[hit]],
                "without",
                mean_gain(rows, ix[~hit], delta),
            )


def alternatives(src, lag, rows, a):
    # Changing the scale of the objective is equivalent to changing the penalty.
    old = cs.model

    def averaged(x, y, tr, te, w):
        return old(x, y, tr, te, w / w.sum())

    try:
        cs.model = averaged
        score.assess("mean loss", rows, cs.forecast(rows), a)
    finally:
        cs.model = old
    lookup = {
        (p, k): block for p, k, block, omit in lag["blocks"](src, "main") if p in cs.panels
    }
    alt = []
    for r in rows:
        panel, key, start = r.key
        past = lookup[panel, key][start : r.pos]
        n = sum(v[3] == 1 for v in past)
        tail = 0
        for v in reversed(past):
            if v[3] != 1:
                break
            tail += 1
        x = r.x.copy()
        x[16:19] = [n, len(past) - n, tail]
        alt.append(r._replace(x=x))
    score.assess("segment counts", alt, cs.forecast(alt), a)


if __name__ == "__main__":
    data, repo = map(Path, sys.argv[1:3])
    src, lag = cs.inputs(data, repo)
    rows, seg = cs.make(src, lag)
    a = cs.labels(rows, seg)
    detail(rows, seg, cs.forecast(rows), a, src, lag)
    alternatives(src, lag, rows, a)
    refit.insert_breaks(data, repo, src)
    rows, seg = cs.make(src, lag)
    score.assess("barriers", rows, cs.forecast(rows), cs.labels(rows, seg))
