"""Decimal and BFGS replay adapted from #1810 check.py (7f838bb21). Run after score.py --detail, using the same verified inputs."""

import csv
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate, groupby, pairwise
from math import ceil, dist, log
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def rebuild(root):
    days = {
        r["codaNUM2018"]: r["Date"].replace("/", "-")
        for r in read(root / "S01/DominicaCodas.csv")
    }
    tags = defaultdict(list)
    for i, r in enumerate(read(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv"), 2):
        t = D(r["TsTo"])
        n = int(r["nClicks"])
        gaps = [D(r["ICI" + str(j)]) for j in range(1, min(n, 41))]
        end = t
        for g in gaps:
            if g <= 0:
                break
            end += g
        tags[r["Tag"]].append(
            SimpleNamespace(
                i=i,
                tag=r["Tag"],
                t=t,
                end=end,
                n=n,
                gaps=gaps,
                complete=n <= 40 and min(gaps) > 0,
                who=r["Whale"],
                b=r["Focal"] == "1.0",
                a=r["Focal"] == "0.0",
                day=days.get(r["codaNUM2018"]),
            )
        )
    dates = {}
    groups = defaultdict(list)
    for tag, rows in tags.items():
        dates[tag] = Counter(x.day for x in rows if x.day).most_common()[0][0]
        for x in rows:
            groups[dates[tag], x.n].append(x)
    bad = set()
    for rows in groups.values():
        for x in rows:
            if x.b:
                for y in rows:
                    if x.tag != y.tag and all(
                        abs(u - v) <= D(".002") for u, v in zip(x.gaps, y.gaps)
                    ):
                        bad.update([x.i, y.i])
    return tags, dates, bad


def intervals(rows, bad):
    end = D("-Infinity")
    for x in rows:
        if x.t > end + 30:
            cluster = []
        cluster.append(x)
        x.cluster = cluster
        end = max(end, x.end)
    b = [x for x in rows if x.b]
    flagged = [x for x in rows if x.i in bad]
    blocks = [x.end for x in rows if x.a and not x.complete]
    for j, x in enumerate(b):
        e = x.end
        future = b[j + 1] if j + 1 < len(b) else None
        if not x.complete or (future and future.t <= e):
            continue
        if any(f.t <= e and f.end >= e - 60 for f in flagged) or any(
            t <= e < t + 7 for t in blocks
        ):
            continue
        flag = min([f.t for f in flagged if f.t > e] + [D("Infinity")])
        stop = min(
            [flag, e + 60, max(y.end for y in x.cluster)] + [t for t in blocks if t > e]
        )
        if stop <= e:
            continue
        x.target = None
        if (
            future
            and future.cluster is x.cluster
            and future.t <= stop
            and future.t < flag
        ):
            x.target = future.i
            stop = future.t
        x.wait = stop - e
        x.due = None
        if j and b[j - 1].cluster is x.cluster and 1.5 <= x.t - b[j - 1].t <= 8:
            x.due = x.t * 2 - b[j - 1].t
        yield x


def races(root, log_clicks, log_pairs):
    tags, dates, bad = rebuild(root)
    bounds = {
        r["tag"][-4:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
        for r in read(root / "deployments.csv")
    }
    for tag, rows in sorted(tags.items()):
        if tag[2:] in ("078c", "091a", "133a"):
            continue
        rows.sort(key=lambda x: (x.t, x.i))
        waits = list(intervals(rows, bad))
        if not waits:
            continue
        on, off = bounds[tag[2:]]
        (path,) = (root / "S06").glob("*_" + tag[2:] + "prh*.mat")
        m = loadmat(path, squeeze_me=True, variable_names=["p", "A", "fs"])
        p, A = [m[name].astype(float) for name in ("p", "A")]
        fs = D(str(m["fs"]))
        marks = Counter()
        for row in rows:
            for stamp in accumulate(row.gaps, initial=row.t):
                marks[stamp] += 1
                if stamp == row.end:
                    break
        times = sorted(marks)
        ends = sorted(r.end for r in rows if not r.complete)

        def clear(t, span, times=times, ends=ends):
            return all(
                bisect_left(seq, t - back) == bisect_left(seq, t)
                for seq, back in ((times, span), (ends, span + 7))
            )

        def whole(t, p=p, fs=fs, clear=clear):
            return (
                clear(t, D("2.4"))
                and min(p[ceil((t - D("2.3")) * fs) - 1 : ceil(t * fs)]) >= 1
            )

        def motion(t, fs=fs, A=A):
            idx = [ceil((t - D(k) / 10) * fs) - 1 for k in range(24)]
            lengths = [dist(A[u], A[v]) for u, v in pairwise(idx)]
            return [log(1e-10 + sum(lengths[i : i + 10]) / 10) for i in (0, 10, 3, 13)]

        scored = False
        outside = [r for r in rows if r.a]
        beats = []
        for _, seq in groupby(
            sorted(outside, key=lambda x: x.who), key=lambda x: x.who
        ):
            prev = None
            for y in seq:
                if prev and 1.5 <= y.t - prev <= 8:
                    beats += [
                        y.t + k * (y.t - prev) for k in (1, 2) if k * (y.t - prev) <= 12
                    ]
                prev = y.t
        streams = [[x.t for x in rows if x.b], [x.t for x in outside], sorted(beats)]
        for x in waits:
            if not x.target:
                continue
            race = [
                y
                for y in waits
                if y.wait + D("1e-9") >= x.wait
                and on + 90 <= y.end + x.wait <= off - 30
            ]
            if x not in race or len(race) < 2:
                continue
            race.remove(x)
            cases = [x] + race
            t = np.array([y.end + x.wait for y in cases], object)
            b, a, beat = [np.array(seq, object) for seq in streams]
            err = np.array(
                [float(abs(y.due - u)) if y.due else 4 for u, y in zip(t, cases)]
            )
            features = np.column_stack(
                (
                    err <= 0.5,
                    [y.due is None for y in cases],
                    np.log1p(np.searchsorted(b, t) - np.searchsorted(b, t - 60)),
                    np.log1p(np.searchsorted(a, t - 1) - np.searchsorted(a, t - 60)),
                    np.searchsorted(beat, t + D(".5"), side="right")
                    > np.searchsorted(beat, t - D(".5")),
                    np.log1p(np.searchsorted(b, t) - np.searchsorted(b, t - 12)),
                    [float(y.end - y.t) for y in cases],
                    err.clip(max=4),
                    np.array([motion(u) for u in t]),
                )
            )
            scored = True
            for panel, mask in (
                ("main", [True] * len(t)),
                ("clear", [clear(u, D(".6")) for u in t]),
                ("full", [whole(u) for u in t]),
            ):
                if mask[0] and sum(mask) > 1:
                    yield panel, dates[tag], x.target, features[mask]
        if not scored:
            continue
        candidates = []
        for r in rows:
            if r.i in bad or not (r.complete and (r.a or r.b)):
                continue
            for i, t in enumerate(accumulate(r.gaps, initial=r.t), 1):
                if (
                    not on + 90 <= t <= off - 30
                    or (tag == "sw106a" and t > 30000)
                    or marks[t] != 1
                ):
                    continue
                j = ceil(t * fs) - 1
                if (
                    not np.all(p[j - 4 : j + 3] >= 1)
                    or not np.isfinite(A[j - 4 : j + 3]).all()
                ):
                    continue
                if i == 1 and whole(t):
                    candidates.append((r, p[j]))
                item = log_clicks.pop((r.i, i))
                assert item[0] == tag and item[1] == ("A" if r.a else "B") + (
                    "1" if i == 1 else "+"
                )
                assert int(item[2]) == (clear(t, D(".5")) and t not in ends)
                assert int(item[3]) == (t * fs - j <= D(".5"))
                steps = [log(1e-10 + dist(A[k], A[k - 1])) for k in range(j - 3, j + 3)]
                np.testing.assert_allclose(
                    steps, list(map(float, item[4:])), rtol=0, atol=1e-12
                )
        while candidates:
            choices = [
                (abs(u.t - v.t), u.i, v.i, u.t, v.t)
                for u, z in candidates
                for v, y in candidates
                if u.b and v.a and abs(z - y) <= 5 and abs(u.t - v.t) <= 300
            ]
            if not choices:
                break
            _, i, j, t, s = min(choices)
            x, y = motion(t), motion(s)
            np.testing.assert_allclose(
                log_pairs.pop((i, j)),
                [x[2] - x[3], y[2] - y[3], x[0] - x[1], y[0] - y[1]],
                rtol=0,
                atol=1e-12,
            )
            candidates = [(r, z) for r, z in candidates if r.i not in (i, j)]


def verify(root, logfile):
    clicks, pairs, expected = {}, {}, {}
    for line in logfile.read_text().splitlines():
        p = line.split()
        if p[0] == "click":
            clicks[int(p[1]), int(p[2])] = p[3:]
        if p[0] == "pair":
            pairs[int(p[1]), int(p[2])] = list(map(float, p[3:]))
        if p[0] == "event":
            cols = (8, 11) if p[1] == "main" else (5, 6)
            expected[p[1], int(p[2])] = int(p[3]), [float(p[k]) for k in cols]
    print("clicks and matched pairs", len(clicks), len(pairs))
    rows = list(races(root, clicks, pairs))
    assert not clicks and not pairs
    for panel in ("main", "clear", "drop", "full"):
        ds, lines, mats = zip(
            *[
                (d, i, m)
                for label, d, i, m in rows
                if label == panel
                or (panel == "drop" and label == "main" and d != "02-03-2015")
            ]
        )
        counts, ref = zip(*(expected.pop((panel, i)) for i in lines))
        assert tuple(map(len, mats)) == counts
        design = np.vstack([x - x[0] for x in mats])
        labels = np.repeat(np.arange(len(lines)), counts)
        result = np.zeros((len(lines), 3))
        for day in sorted(set(ds)):
            test = np.array(ds) == day
            for k, extra in enumerate(([], [8, 9], [10, 11])):
                X = design[:, list(range(8)) + extra]

                def objective(b, X=X, test=test, labels=labels):
                    w = np.exp(X @ b)
                    sums = np.bincount(labels, weights=w)
                    loss = np.log(sums[~test]).sum() + b @ b / 2
                    return loss, X.T @ (w * ((~test) / sums)[labels]) + b

                opt = minimize(
                    objective,
                    np.zeros(X.shape[1]),
                    method="BFGS",
                    jac=True,
                    options={"gtol": 1e-7},
                )
                logits = X @ opt.x
                result[test, k] = -np.log(
                    np.bincount(labels, weights=np.exp(logits))[test]
                )
        error = np.abs(result[:, 1:] - result[:, [0]] - ref).max()
        print(panel, len(lines), len(design), "max gain error", error)
        assert error < 1e-5
    assert not expected


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
