"""Second enumeration and separate linear solver, with a post hoc speed check."""

import csv
import sys
from collections import defaultdict, deque
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import expected_turn as parent


def rebuild(root):
    with parent.table(root, "retag.csv") as f:
        rows = list(enumerate(csv.DictReader(f), 2))
    for tag in parent.DEV + parent.LATER:
        name, digest, *_ = next(
            s.split()
            for s in (parent.HERE / "lead-runs/motion.tsv").read_text().splitlines()
            if s[5:9] == tag
        )
        source = loadmat(
            parent.verified(root / "S06" / name, digest),
            variable_names=["p", "fs"],
            squeeze_me=True,
        )
        if source["fs"] != 10:
            raise ValueError(tag)
        p = source["p"].astype(float)[:-600]
        if tag in parent.OFF:
            p = p[: 10 * (parent.OFF[tag] - 30)]
        records = sorted((Decimal(r["TsTo"]), i, r) for i, r in rows if r["REC"][2:6] == tag)
        train = defaultdict(lambda: deque(maxlen=8))
        ticks = []
        last = -100
        seen = set()
        for t, i, r in records:
            u = t
            ticks.append((u, i))
            for j in range(1, min(41, int(r["nClicks"]))):
                u += Decimal(r[f"ICI{j}"])
                ticks.append((u, i))
        for t, i, r in records:
            if r["Focal"] != "0.0" or int(r["Whale"]) <= 1 or r["IDN"] != "0":
                continue
            block = train[r["REC"], r["Whale"]]
            if block and not 0 < t - block[-1][0] <= 12:
                block.clear()
            block.append((t, i))
            k = int(t * 10)
            if len(block) < 8 or t - last <= 20 or k < 600 or k + 200 >= len(p):
                continue
            if not np.isfinite(p[k - 600 : k + 201]).all() or any(j in seen for _, j in block):
                continue
            close = [(u, j) for u, j in ticks if block[0][0] - Decimal(".005") <= u <= t]
            if any(j != l and abs(v - u) <= Decimal(".005") for v, l in block for u, j in close):
                continue
            seen.update(l for _, l in block)
            last = t
            a = [v for v, _ in block]
            q = np.log(float((a[3] - a[0]) / (a[6] - a[3])))
            roles = [int(c["Whale"]) for u, _, c in records if t - 20 <= u < t]
            own = roles.count(1)
            shift = (a[5] - a[4]) - (a[2] - a[1])
            yield (
                tag,
                i,
                q,
                own,
                len(roles) - own,
                float(t - a[6]),
                float(t - a[0]),
                p[k],
                p[k] - p[k - 50],
                p[k] - p[k - 200],
                p[k + 200] - p[k],
                p[k - 200] - p[k - 250],
                np.log(float((a[3] - a[0] + shift) / (a[6] - a[3] - shift))),
            )


def check(rows):
    tags = np.array([r[0] for r in rows])
    group = np.where(tags == "078a", "085a", tags)
    _, q, own, other, gap, total, depth, recent, before, y, previous, fake = np.array(
        [r[1:] for r in rows]
    ).T
    X = np.column_stack([depth, recent, before, own, other, gap, total, abs(q), q])
    error = np.zeros((len(q), 6))
    for g in set(group):
        hold = group == g
        train = ~hold
        w = np.array([1 / list(tags).count(t) for t in tags[train]])
        w /= sum(w)
        a = np.average(X[train], axis=0, weights=w)
        s = np.sqrt(np.average((X[train] - a) ** 2, axis=0, weights=w))
        z = (X - a) / np.where(s < 1e-10, 1, s)
        for j in range(2):
            v = np.column_stack([np.ones(len(q)), z[:, : 8 + j]])
            penalty = np.sqrt(0.05) * np.eye(v.shape[1])[1:]
            beta = np.linalg.lstsq(
                np.vstack([v[train] * np.sqrt(w[:, None]), penalty]),
                np.r_[y[train] * np.sqrt(w), np.zeros(len(penalty))],
                rcond=None,
            )[0]
            error[hold, j] = y[hold] - v[hold] @ beta
        for j, res in [(2, y - 4 * recent), (4, before - 4 * previous)]:
            den = w @ q[train] ** 2
            slope = (w @ (q[train] * res[train])) / den if den else 0
            error[hold, j] = res[hold]
            error[hold, j + 1] = res[hold] - slope * q[hold]
    scores = {d: (error[tags == d] ** 2).mean(axis=0) for d in np.unique(tags)}
    avg = np.mean(list(scores.values()), axis=0)
    print("history, pace, speed, adjusted, earlier speed, earlier adjusted", len(rows), avg)
    print(
        "both signs",
        np.mean(
            [s[:3] for d, s in scores.items() if min(q[tags == d]) < 0 < max(q[tags == d])], axis=0
        ),
    )
    residual = y - 4 * recent
    for omit in ["none", *np.unique(group)]:
        losses = []
        for d in np.unique(tags[group != omit]):
            test = tags == d
            keep = (group != omit) & (group != group[test][0])
            wt = np.array([1 / sum(tags == day) for day in tags[keep]])
            loss = [np.mean(residual[test] ** 2)]
            for cue in [q, fake]:
                denom = wt @ cue[keep] ** 2
                coef = wt @ (cue[keep] * residual[keep]) / denom if denom else 0
                loss.append(np.mean((residual[test] - coef * cue[test]) ** 2))
            losses.append(loss)
        print("omit", omit, "speed, adjusted, swapped", np.mean(losses, axis=0))
    np.testing.assert_allclose(avg[:3], [11.10997283, 11.54849083, 6.42796308], atol=1e-7)
    if len(rows) != 92:
        raise ValueError("Check count")


if __name__ == "__main__":
    check(list(rebuild(Path(sys.argv[1]))))
