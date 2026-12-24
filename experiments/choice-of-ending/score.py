from pathlib import Path
import sys
from collections import defaultdict
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases as cs


def rotate(rows, segments, short=False):
    rng = np.random.default_rng(1853)
    a = cs.labels(rows, segments)
    out = np.tile(a, (999, 1))
    indexes = defaultdict(list)
    for i, r in enumerate(rows):
        if r.a >= 0:
            indexes[r.key, r.a].append(i)
    for k, z in segments.items():
        for group in [0, 1] if short else [0]:
            subset = [i for i, row in enumerate(z) if int(short and row[2] < cs.D(".5")) == group]
            if not subset:
                continue
            y = np.array([z[i][1] for i in subset])
            shifts = rng.integers(len(y), size=999)
            for j, i in enumerate(subset):
                if (k, i) in indexes:
                    out[:, indexes[k, i]] = y[(j + shifts) % len(y), None]
    return out


def gain(a, p, y, m, own):
    j = np.arange(len(m))
    q = p[j, a]
    denom = p[j, (m + 1) % 3] + p[j, (m + 2) % 3]
    c = (own == m) & (a >= 0) & (a != m)
    informative = c & (y != m) & (y < 3)
    return np.where(informative, (a == y) * np.log(1.5) - np.log1p(0.5 * q / denom), 0.0)


def assess(tag, rows, p, a, detail=False, swaps=()):
    y = np.array([r.y for r in rows])
    m = p[:, :3].argmax(1)
    own = np.array([r.p for r in rows])
    j = np.arange(len(rows))
    c = (own == m) & (a >= 0) & (a != m)
    info = c & (y != m) & (y < 3)
    q = p.copy()
    q[j[c], a[c]] *= 1.5
    q[:, :3] *= (p[:, :3].sum(1) / q[:, :3].sum(1))[:, None]
    g = p.copy()
    g[:, :3] *= ((q[j, (m + 1) % 3] + q[j, (m + 2) % 3]) / (p[j, (m + 1) % 3] + p[j, (m + 2) % 3]))[
        :, None
    ]
    g[j, m] = q[j, m]
    assert np.allclose(g.sum(1), 1) and np.allclose(q.sum(1), 1)
    f = np.stack([p, g, q], axis=1)
    loss = -np.log(f[j, :, y])
    diff = loss[:, 1] - loss[:, 2]
    assert np.allclose(diff, gain(a, p, y, m, own))
    sq = ((f - np.eye(4)[y, None, :]) ** 2).sum(2)
    for panel in cs.panels:
        k = np.array([r.panel == panel for r in rows])
        if not k.any():
            continue
        w = np.zeros(len(rows))
        w[k] = cs.weights([r for r in rows if r.panel == panel]) / k.sum()
        focus = k & info
        expected = (p[focus, a[focus]] / (1 - p[focus, 3] - p[focus, m[focus]])).sum()
        print(
            tag,
            panel,
            "N",
            sum(k),
            "conflict",
            sum(c & k),
            "A M third stop",
            *(
                int(sum(k & c & check))
                for check in (y == a, y == m, (y != m) & (y != a) & (y < 3), y == 3)
            ),
            "expected-A",
            round(expected, 5),
            "loss",
            (w @ loss).round(9),
            "gain",
            round(w @ diff, 9),
        )
        if not detail:
            continue
        print(panel, "brier", (w @ sq).round(9), "continuing gain", w @ diff / (w @ (y < 3)))
        for i, s in enumerate(swaps):
            null = gain(s[:, k], p[k], y[k], m[k], own[k]) @ w[k]
            print(
                panel,
                "rotation",
                i,
                sum(null < w @ diff - 1e-12),
                np.quantile(null, [0.025, 0.50, 0.975]),
            )
        for field in ("day", "idn"):
            level = [getattr(r, field) for r in rows]
            for v in sorted({z for z, jj in zip(level, k) if jj and z}):
                keep = k & np.array([z != v for z in level])
                if keep.any():
                    w2 = cs.weights([r for r, b in zip(rows, keep) if b]) / keep.sum()
                    print(
                        panel,
                        "omit",
                        field,
                        v,
                        "gain v base, generic",
                        np.round(w2 @ (loss[keep, :2] - loss[keep, 2, None]), 8),
                    )
    return c


def main(args):
    src, lag = cs.inputs(*map(Path, args))
    rows, segs = cs.make(src, lag)
    a = cs.labels(rows, segs)
    p = cs.forecast(rows)
    c = assess("main", rows, p, a, True, [rotate(rows, segs, f) for f in [False, True]])
    dis = cs.disjoint(rows, c)
    assess("disjoint", rows, p, np.where(dis, a, -1))
    for recent in (True, False):
        assess(
            "recent=" + str(recent), rows, p, np.where([r.recent == recent for r in rows], a, -1)
        )
    future = np.array(
        [
            next((s for t, s, d, j in segs[r.key] if r.t < t <= r.t + 30), -1) if r.a >= 0 else -1
            for r in rows
        ]
    )
    assess("same-past", rows, p, np.where(future >= 0, a, -1))
    assess("future", rows, p, future)
    for mode, role in [("strict", 1), ("labelled", 1), ("min", 1), ("two", 1), ("main", 2)]:
        alt, h = cs.make(src, lag, mode, role)
        assess(mode + str(role), alt, cs.forecast(alt), cs.labels(alt, h))
    for drop in sorted({r.day for r in rows if r.panel == "early"}) + sorted(
        {r.idn for r in rows if r.idn and r.panel == "early"}
    ):
        take = np.array([drop not in (r.day, r.idn) for r in rows])
        alt = [r for r, t in zip(rows, take) if t]
        assess("refit-" + str(drop), alt, cs.forecast(alt), a[take])


if __name__ == "__main__":
    main(sys.argv[1:3])
