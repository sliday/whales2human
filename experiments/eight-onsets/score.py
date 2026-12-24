"""Eight marked starts and a twenty-second depth forecast. See plan.md."""

import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, pairwise
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import expected_turn as prior

TAGS = prior.DEV + prior.LATER


def sample(root):
    marks = prior.read_calls(root, TAGS)
    out = []
    for tag in TAGS:
        p = prior.sensors(root, tag)[:, 0].astype(float)
        dates = marks[tag]
        roles = defaultdict(list)
        count = Counter()
        clicks = []
        for c in dates:
            clicks.extend((u, c.line) for u in accumulate(c.gaps, initial=c.start))
            if c.role > 1:
                roles[c.rec, c.role].append(c)
        near = {
            c.line: [u for u, k in clicks if k != c.line and abs(c.start - u) <= Decimal(".005")]
            for c in dates
        }
        blocks = [g[j - 7 : j + 1] for g in roles.values() for j in range(7, len(g))]
        last = None
        used = set()
        for block in sorted(blocks, key=lambda b: (b[-1].start, b[-1].line)):
            t = block[-1].start
            gaps = [b.start - a.start for a, b in pairwise(block)]
            if not all(0 < d <= 12 for d in gaps):
                count["gap"] += 1
                continue
            count["runs"] += 1
            if any(u <= t for c in block for u in near[c.line]):
                count["collision"] += 1
                continue
            k = int(10 * t)
            if k < 600 or k + 200 >= len(p) or not np.isfinite(p[k - 600 : k + 201]).all():
                count["pressure"] += 1
                continue
            if last is not None and t - last <= 20:
                count["spacing"] += 1
                continue
            ids = {c.line for c in block}
            if ids & used:
                count["reuse"] += 1
                continue
            used.update(ids)
            last = t
            recent = [c.role == 1 for c in dates if t - 20 <= c.start < t]

            def motion(i, p=p):
                return [p[i], p[i] - p[i - 50], p[i] - p[i - 200]]

            def cue(a):
                return np.log(float(sum(a[:3]) / sum(a[3:6])))

            q = cue(gaps)
            gaps[1], gaps[4] = gaps[4], gaps[1]
            count["+" if q > 0 else "-" if q < 0 else "tie"] += 1
            out.append(
                (
                    tag,
                    block[-1].line,
                    p[k + 200] - p[k],
                    p[k] - p[k - 200],
                    q,
                    cue(gaps),
                    sum(recent),
                    len(recent) - sum(recent),
                    float(gaps[-1]),
                    float(sum(gaps)),
                    *motion(k),
                    *motion(k - 200),
                )
            )
        print(tag, dict(count))
    return out


def evaluate(rows, label, lead=False, decoy=False, add=0, detail=False):
    tags = np.array([r[0] for r in rows])
    groups = np.where(tags == "085a", "078a", tags)
    a = np.array([r[1:] for r in rows])
    q = a[:, 4 if decoy else 3]
    y = a[:, 2 if lead else 1] + add * q
    motion = a[:, 12:15] if lead else a[:, 9:12]
    x = np.column_stack([motion, a[:, 5:9], abs(q), q])
    pred = np.zeros((len(a), 4))
    pred[:, 1] = 4 * motion[:, 1]
    w = np.array([1 / sum(tags == d) for d in tags])
    slopes = []
    for g in np.unique(groups):
        tr = groups != g
        weights = w[tr] / w[tr].sum()
        mu = weights @ x[tr]
        sd = np.sqrt(weights @ (x[tr] - mu) ** 2)
        z = (x - mu) / np.where(sd < 1e-10, 1, sd)
        for col, size in [(2, 8), (3, 9)]:
            v = z[tr, :size]
            beta = np.linalg.solve(
                (v.T * weights) @ v + 0.05 * np.eye(size), v.T @ (weights * y[tr])
            )
            pred[~tr, col] = weights @ y[tr] + z[~tr, :size] @ beta
        slopes.append(beta[-1])
    loss = (pred - y[:, None]) ** 2
    avg = np.average(loss, axis=0, weights=w)
    if detail:
        for tag in np.unique(tags):
            print(tag, "MSE", loss[tags == tag].mean(0))
        i = np.argmax(loss[:, 3] - loss[:, 2])
        print("largest harm", tags[i], int(a[i, 0]), q[i], y[i], pred[i, 2:])
    print(label, len(a), avg, "gain", 1 - avg[3] / avg[2], "slope", np.mean(slopes))


if __name__ == "__main__":
    data = sample(Path(sys.argv[1]))
    evaluate(data, "main", detail=True)
    evaluate(data, "lead", lead=True)
    evaluate(data, "decoy", decoy=True)
    for v in [1, 5]:
        evaluate(data, f"plant {v}", add=v)
    for group in sorted({r[0].replace("085a", "078a") for r in data}):
        evaluate([r for r in data if r[0].replace("085a", "078a") != group], "omit " + group)
