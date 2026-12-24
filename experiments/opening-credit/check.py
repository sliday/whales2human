"""Second reconstruction using Decimal clocks and the #1810 independent reader."""

import importlib.util
import sys
from decimal import Decimal as D
from itertools import accumulate, takewhile
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

spec = importlib.util.spec_from_file_location(
    "reader", Path(__file__).resolve().parents[1] / "before-joining/check.py"
)
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def clocks(root):
    tags, _, bad = reader.rebuild(root)
    bounds = {
        r["tag"][-4:]: (int(r["on_whale_s"]) + 90, int(r["off_whale_s"]) - 30)
        for r in reader.read(root / "deployments.csv")
    }
    for tag, group in tags.items():
        group.sort(key=lambda r: (r.t, r.i))
        waits = list(reader.intervals(group, bad))
        if not waits or tag[2:] in ("078c", "091a", "133a"):
            continue
        lo, hi = bounds[tag[2:]]
        all_times = set()
        opens, seconds, thirds = [], [], []
        for row in group:
            sequence = list(
                accumulate(takewhile(lambda g: g > 0, row.gaps), initial=row.t)
            )
            all_times.update(sequence)
            if row.a:
                opens.append(row.t)
                if len(sequence) >= 2:
                    seconds.append(sequence[1])
                if len(sequence) >= 3:
                    thirds.append((row.t, sequence[2]))
        marks = np.array(sorted(all_times), object)
        for event in waits:
            if not event.target or not lo <= event.end + event.wait <= hi:
                continue
            members = [event] + [
                u
                for u in waits
                if u.i != event.i
                and lo <= u.end + event.wait <= hi
                and u.wait >= event.wait - D("1e-9")
            ]
            if len(members) < 2:
                continue
            t = np.array([u.end + event.wait for u in members], object)
            at = np.column_stack(
                [marks.searchsorted(t - D(k) / 5) for k in (15, 10, 5, 4, 3, 2, 1, 0)]
            )
            bins = np.diff(at, axis=1)
            cols = []
            for g in (0, 1):
                edge = t - D(g) / 5
                index = at[:, 7 - g]
                block = np.log1p(bins[:, : 7 - g])
                age = np.minimum(1, (edge - marks[index - 1]).astype(float))
                labels = []
                for seq in (opens, sorted(seconds)):
                    counts = np.searchsorted(seq, edge) - np.searchsorted(seq, t - 1)
                    labels.append(np.log1p(counts))
                cols.extend([block, index > at[:, 2], age, *labels])
            ready = np.log1p([sum(u - 1 <= a and b < u for a, b in thirds) for u in t])
            yield (
                event.target,
                ([u.i for u in members], np.column_stack([*cols, ready])),
            )


def verify(root, path):
    expected = {}
    matches = {}
    for line in path.read_text().splitlines():
        p = line.split()
        if line.startswith("return "):
            expected[int(p[1]), int(p[2])] = (int(p[3]), np.array(p[4:], float))
        if line.startswith("match "):
            matches[int(p[2])] = tuple(map(int, p[3:]))
    features = dict(clocks(root))
    all_rows = []
    for day, key, state, _ in reader.races(root):
        ids, z = features.pop(key)
        assert len(ids) == len(state) == expected[0, key][0]
        np.testing.assert_allclose(z[:, 9], state[:, -1], atol=1e-12)
        for j in range(1, len(ids)):
            if np.array_equal(z[0, 2:7], z[j, 2:7]) and z[0, 9] != z[j, 9]:
                assert matches.pop(key) == (ids[0], ids[j], np.sign(z[0, 9] - z[j, 9]))
                break
        day = "-".join(f"{int(v):02}" for v in reversed(day.split("-")))
        all_rows.append((day, key, np.column_stack([state[:, :17], z])))
    assert not features and not matches
    for drop in (0, 1):
        chosen = [row for row in all_rows if not drop or row[0] != "2015-03-02"]
        days, keys, mats = zip(*chosen)
        truth = np.vstack([expected.pop((drop, k))[1] for k in keys])
        sizes = [len(m) for m in mats]
        groups = np.repeat(np.arange(len(mats)), sizes)
        x = np.vstack([m - m[0] for m in mats])
        print(
            "returns, members, C D R",
            len(keys),
            len(x),
            (np.vstack([m[0] for m in mats])[:, [26, 27, 38]] > 0).sum(0),
            flush=True,
        )
        s = list(range(17))
        p = list(range(26))
        lead = s + list(range(28, 36))
        worst = 0
        for i, cols in enumerate(
            (
                s,
                s + [26],
                p,
                p + [26],
                p + [27],
                p + [38],
                lead,
                lead + [36],
                lead + [37],
            )
        ):
            design = x[:, cols]
            for day in sorted(set(days)):
                test = np.array(days) == day

                def loss(b, design=design, test=test, groups=groups):
                    w = np.exp(design @ b)
                    denom = np.bincount(groups, weights=w)
                    return (
                        np.log(denom[~test]).sum() + b @ b / 2,
                        design.T @ (w * ((~test) / denom)[groups]) + b,
                    )

                fit = minimize(
                    loss,
                    np.zeros(len(cols)),
                    jac=True,
                    method="BFGS",
                    options={"gtol": 1e-7},
                )
                score = -np.log(
                    np.bincount(groups, weights=np.exp(design @ fit.x))[test]
                )
                error = np.max(abs(score - truth[test, i]))
                assert error < 1e-5, (day, i, error)
                worst = max(worst, error)
        print("max absolute score error", worst, flush=True)
    assert not expected


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
