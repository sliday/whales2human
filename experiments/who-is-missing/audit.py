"""Post-score coverage stress tests, no claim that bracketing means complete annotation."""

from pathlib import Path
import csv
from collections import defaultdict, Counter
import sys
from itertools import product
from scipy.optimize import linear_sum_assignment
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid
from score import duplicate, marks, outcomes


def instantaneous(trace, calls, off):
    out = Counter()
    for a, (t, _, _, _, own, _) in calls.items():
        _, z, d, _ = grid.get(trace, a, t, False)
        div = d & (z >= 2) & (z < 200)
        joint = np.zeros(len(d), bool)
        solo = joint.copy()
        for (k, b), offset in off.items():
            if k != a:
                continue
            _, p, v, w = grid.get(trace, b, t - offset, False)
            joint |= v
            solo |= w & (p < 30)
        for key, test in [("S", div & solo & ~joint), ("J", div & joint)]:
            n = (test & own).sum(), (test & ~own).sum()
            for j in (0, 1):
                out[key, j] += n[j]
            print("instant", a, key, *n)
    print("instant all", out)


def flags(trace, calls, off, view, data, source):
    by = defaultdict(lambda: defaultdict(list))
    with (data / grid.hashes[source][0]).open() as f:
        for r in csv.DictReader(f):
            a = r.get("Tag", r["REC"])[2:6]
            by[a][r["REC"][:9]].append(float(r["TsTo"]))
    meta = {}
    for a, r in view.items():
        t = r["t"]
        gap = np.full(len(t), np.inf)
        for (k, b), offset in off.items():
            if k != a:
                continue
            _, p, v, w = grid.get(trace, b, t - offset, False)
            valid = ((r["y"] == 2) & v) | ((r["y"] == 1) & w & (p < 30))
            gap = np.minimum(gap, np.where(valid, abs(p - r["z"]), np.inf))
        for s in set(r["start"][r["y"] > 0]):
            ids = t[(r["start"] == s) & (r["y"] > 0)]
            z = trace[a][2]
            i = t * 10
            div = trace[a][3][i] & (z[i] >= 2) & (z[i] < 200)
            last = max(t[(r["start"] == s) & div])
            lo, hi = s - 30, last + 31
            span = lambda times: min(times) < lo and max(times) > hi
            file = any(span(v) for v in by[a].values())
            bspan = any(
                span(calls[b][0] + offset)
                and trace[b][0] / 10 < lo - offset
                and trace[b][1] / 10 > hi - offset
                for (k, b), offset in off.items()
                if k == a
            )
            for i in ids[ids % 10 == 0]:
                if i + 10 > len(t) or not np.all(r["y"][i : i + 10] == r["y"][i]):
                    continue
                g = gap[i : i + 10]
                assert np.isfinite(g).all()
                meta[a, i] = dict(
                    span=min(calls[a][0]) <= i and max(calls[a][0]) >= i + 10,
                    file=file,
                    both=bspan and span(calls[a][0]),
                    A=span(calls[a][0]),
                    near=sum(g <= 8.7) >= 5,
                )
    return meta


def match(blocks, meta, gap=False):
    cells = defaultdict(lambda: [[], []])
    for b in blocks:
        a, i, s, y, z = b
        cells[a, int(z // 25), i + 5 - s < 60, gap and meta[a, i]["near"]][y - 1].append(b)
    for solo, joint in cells.values():
        if not solo or not joint:
            continue
        cost = np.array(
            [[abs(s[1] - j[1]) + abs(s[4] - j[4]) / 100000 for j in joint] for s in solo]
        )
        i, j = linear_sum_assignment(cost)
        for u, v in zip(i, j):
            yield solo[u], joint[v]


def info(pairs, m):
    if not pairs:
        return np.zeros(11, int)
    out = [len(pairs)]
    for group in zip(*pairs):
        hits = outcomes(group, m) > 0
        out.extend(
            [
                len({(r[0], r[2]) for r in group}),
                len({(r[0], r[2]) for r, h in zip(group, hits) if h[2]}),
                *hits.sum(0),
            ]
        )
    return np.array(out)


if __name__ == "__main__":
    data, repo = map(Path, sys.argv[1:3])
    trace = grid.sensors(data, repo)
    for src in grid.hashes:
        calls, off = grid.read(data, repo, src)
        print(src)
        instantaneous(trace, calls, off)
        view = grid.assign(trace, off)
        blocks, pairs = grid.subsets(view)
        meta = flags(trace, calls, off, view, data, src)
        assert len(meta) == len(blocks)
        by = Counter(p[0][0] for p in pairs)
        choices = [
            sorted(a for a in view if a.startswith(k)) for k in sorted(set(a[:3] for a in view))
        ]
        pref = [max(v, key=lambda a: by[a]) for v in choices]
        print("preferred", pref, "counts", by)
        for label, bad in [("all", set()), ("clean", duplicate(calls))]:
            m = marks(view, calls, bad)
            print(
                "rows: pairs, [descents, occupied descents, own, other, any occupied blocks] for S then J"
            )

            def show(name, x):
                print(label, name, info(x, m))

            show("original", pairs)
            for key in ("span", "file", "A", "both"):
                good = lambda b: meta[b[:2]][key]
                print("eligible blocks", key, Counter(b[3] for b in blocks if good(b)))
                show("retained-" + key, [p for p in pairs if all(map(good, p))])
                show("rematched-" + key, list(match([b for b in blocks if good(b)], meta)))
            for z in (False, True):
                sub = [p for p in pairs if meta[p[1][:2]]["near"] == z]
                show("joint-near=" + str(z), sub)
            show("same-depth-gap", list(match(blocks, meta, True)))
            show("preferred", [p for p in pairs if p[0][0] in pref])
            allviews = np.array(
                [info([p for p in pairs if p[0][0] in subset], m) for subset in product(*choices)]
            )
            print(
                "single views",
                len(allviews),
                allviews.min(0),
                allviews.max(0),
                "J>S on any",
                sum(allviews[:, 10] > allviews[:, 5]),
            )
