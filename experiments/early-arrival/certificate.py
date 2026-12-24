"""An independent integer/rational certificate for May's four/five threshold.

All positions from the second reader. The only rounded quantities in the
certificate are outward integer minorants of margins and majorants of costs.
"""

from bisect import bisect_right
from collections import defaultdict
import argparse
import csv
from fractions import Fraction as F
import json
from math import ceil, floor
from pathlib import Path
import sys
import numpy as np
import soundfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from independent import maybook, refit

T = 10**12
HALF = F(1, 2)


def cover(points, budget):
    # Rightmost chosen location can be the right endpoint itself.
    points = sorted(points)
    a = [(key, t) for key, t, _ in points]
    prefix = [0]
    split = []
    for key, t, w in points:
        assert w >= 0
        prefix.append(prefix[-1] + w)
        split.append(bisect_right(a, (key, t - 1)))
    prev = [0] * len(prefix)
    for _ in range(budget):
        row = [0]
        for i, j in enumerate(split, 1):
            row.append(max(row[-1], prev[j] + prefix[i] - prefix[j]))
        prev = row
    return prev[-1]


def moment(e, o, winner):
    delta = o - int(winner == 0)
    return int(winner == 1) - (e / (e + o) if e + o else 0) - HALF * delta, delta


def certify(groups, budget):
    # Reprice an O nonwinner at fixed winner status. The winner's
    # interaction is evaluated directly at maximum admissible co-coverage.
    points = []
    outside = []
    lower = dmin = 0
    for loc, z, p in groups:
        o = sum((v for v, k in zip(p, z) if k == 0), F())
        e = sum((v for v, k in zip(p, z) if k == 1), F())
        a, d = moment(e, o, z[0])
        lower += floor(a * T)
        dmin += floor(d * T)
        m = 1 / (e + o) - HALF if e + o else F(0)
        loss = [m * v if k == 0 else F(0) for v, k in zip(p, z)]
        for (s, t), v, k in zip(loc, p, z):
            if k == 0:
                outside.append((s, t, ceil(v * T)))
        side = [(*loc[0], F(1))]
        side.extend((*x, v) for x, k, v in zip(loc[1:], z[1:], p[1:]) if k == 0)
        u = cover(side, budget) - 1
        assert 0 <= u <= o - (p[0] if z[0] == 0 else 0)
        qe = e - (p[0] if z[0] == 1 else 0)
        qo = o - (p[0] if z[0] == 0 else 0)
        after = moment(qe + u, qo - u, 2)[0]
        loss[0] = a - after - m * u
        assert loss[0] >= 0
        points.extend((*x, ceil(v * T)) for x, v in zip(loc, loss) if v)
    upper = cover(points, budget)
    residual = dmin - cover(outside, budget)
    assert upper < lower and residual > 0
    return dict(
        window_budget=budget,
        scale=T,
        margin_floor=lower,
        loss_ceiling=upper,
        excess_floor=residual,
        margin_remaining_floor=lower - upper,
    )


def build(root, out):
    impl, book = maybook(root)
    waits = impl.build_cases(book)[0]
    arr = impl.sheet_arrays(book)
    with (out / "S04-events.csv").open() as f:
        ids = {
            (r["record"], int(r["origin"])): i for i, r in enumerate(csv.DictReader(f))
        }
    data = np.load(out / "S04-private.npz")
    x, first, dates, z = [data[n] for n in ("x", "first", "dates", "z")]
    idx = np.r_[first, len(x)]
    p, q = data["p"], refit(x, first, dates)
    models = ([], [])
    for i, d, members in impl.risk_structure(waits):
        origin = waits[i]
        block = ids[origin["stem"], origin["line"]]
        positions = defaultdict(list)
        for r in range(idx[block], idx[block + 1]):
            positions[(tuple(np.round(x[r], 10)), int(z[r]))].append(r)
        times = []
        labels = []
        rows = []
        for j in [i] + [j for j in members if j != i]:
            w = waits[j]
            s = w["stem"]
            t = w["E"] + d
            xj = impl.key_to_x(impl.cov_key(arr[s], t, 1, 2, 60)[0])[1:]
            k = max(
                [
                    1 + int(len(r.times) >= 3 and r.times[2] < t)
                    for r in book[s]["rows"]
                    if r.focal == 0 and r.times and t - 1 <= r.first < t
                ]
                + [0]
            )
            options = positions[tuple(np.round(xj, 10)), k]
            assert (
                options
                and max(p[options]) == min(p[options])
                and max(q[options]) == min(q[options])
            )
            rows.append(options.pop())
            times.append((s, t))
            labels.append(k)
        assert not any(positions.values())
        for sample, fit in zip(models, (p, q)):
            prob = [F(float(fit[r])) for r in rows]
            total = sum(prob)
            assert abs(total - 1) < F(1, 10**12)
            sample.append((times, labels, [v / total for v in prob]))
    assert len(ids) == len(models[0]) == 248
    return models, book


def score(groups, labels):
    # Positive and negative terms rounded toward an upper bound on the margin.
    total = 0
    den = 0
    for (_, _, p), z in zip(groups, labels):
        o = sum((v for v, k in zip(p, z) if k == 0), F())
        e = sum((v for v, k in zip(p, z) if k == 1), F())
        a, b = moment(e, o, z[0])
        total += ceil(a * T)
        den += floor(b * T)
    return total, den


def attack(root, book, models):
    first = models[0]
    original = [z.copy() for _, z, _ in first]
    anchors = sorted((loc[0][0], loc[0][1] - HALF) for loc, z, _ in first if z[0] == 1)
    changes = defaultdict(list)
    for name, start in anchors:
        meta = soundfile.info(str(root / "S04" / (name + ".flac")))
        if not 0 <= start < start + F(3, 10) < F(meta.frames, meta.samplerate):
            continue
        for i, (loc, _, _) in enumerate(first):
            for j, (key, t) in enumerate(loc):
                if name == key and start < t <= start + 1:
                    changes[name, start].append((i, j, 1 + int(t > start + F(3, 10))))
    state = original
    path = []
    for _ in range(5):
        best = None
        for anchor, ops in changes.items():
            if anchor in path:
                continue
            labels = [z.copy() for z in state]
            for i, j, k in ops:
                labels[i][j] = max(k, labels[i][j])
            result = score(first, labels)[0]
            if best is None or result < best[0]:
                best = result, anchor, labels
        path.append(best[1])
        state = best[2]
    # Rebuild the affected cells from scratch for the joint configuration.
    marks = [(key, [t, t + F(3, 20), t + F(3, 10)]) for key, t in path]
    distance = min(
        abs(x - y)
        for key, m in marks
        for x in m
        for r in book[key]["rows"]
        for y in r.times
    )
    for (loc, z, p), new in zip(first, state):
        for (s, t), before, after in zip(loc, z, new):
            assert after == max(
                [before]
                + [1 + int(m[2] < t) for k, m in marks if k == s and 0 < t - m[0] <= 1]
            )
    scores = [score(g, state) for g in models]
    assert all(a < 0 < b for a, b in scores)
    return dict(
        trains=len(path),
        inside_file=True,
        files=len(set(k for k, t in path)),
        min_distance_ms=float(1000 * distance),
        margin_ceilings=[v[0] for v in scores],
        excess_floors=[v[1] for v in scores],
        scale=T,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    opt = cli.parse_args()
    data, book = build(opt.root, opt.out)
    result = {k: certify(g, 4) for k, g in zip(("original", "refit"), data)}
    print(result, flush=True)
    result["construction"] = attack(opt.root, book, data)
    print(result["construction"])
    (opt.out / "certificate.json").write_text(
        json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    )
