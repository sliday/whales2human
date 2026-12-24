"""Independent primary replay. Run after score.py --detail, using the same verified inputs."""

import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import groupby
from math import ceil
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
        r["codaNUM2018"]: r["Date"].replace("/", "-") for r in read(root / "S01/DominicaCodas.csv")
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
                rec=r["REC"],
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
        stop = min([flag, e + 60, max(y.end for y in x.cluster)] + [t for t in blocks if t > e])
        if stop <= e:
            continue
        x.target = None
        if future and future.cluster is x.cluster and future.t <= stop and future.t < flag:
            x.target = future.i
            stop = future.t
        x.wait = stop - e
        x.due = None
        if j and b[j - 1].cluster is x.cluster and 1.5 <= x.t - b[j - 1].t <= 8:
            x.due = x.t * 2 - b[j - 1].t
        yield x


def races(root):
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
        pair = {}
        for rec in {x.rec for x in waits}:
            seq = [x for x in waits if x.rec == rec]
            for u, v in zip(seq[::2], seq[1::2]):
                if abs(u.wait - v.wait) > D("1e-9"):
                    pair[u.i], pair[v.i] = v.i, u.i
        on, off = bounds[tag[2:]]
        (path,) = (root / "S06").glob("*_" + tag[2:] + "prh*.mat")
        m = loadmat(path, squeeze_me=True, variable_names=["p", "A", "fs", "pitch"])
        p, pitch, A = [m[name].astype(float) for name in ("p", "pitch", "A")]
        fs = D(str(m["fs"]))
        outside = [r for r in rows if r.a]
        beats = []
        for _, seq in groupby(sorted(outside, key=lambda x: x.who), key=lambda x: x.who):
            prev = None
            for y in seq:
                if prev and 1.5 <= y.t - prev <= 8:
                    beats += [y.t + k * (y.t - prev) for k in (1, 2) if k * (y.t - prev) <= 12]
                prev = y.t
        streams = [[x.t for x in rows if x.b], [x.t for x in outside], sorted(beats)]
        for x in waits:
            if not x.target:
                continue
            race = [
                y
                for y in waits
                if y.wait + D("1e-9") >= x.wait and on + 90 <= y.end + x.wait <= off - 30
            ]
            if x not in race or len(race) < 2:
                continue
            race.remove(x)
            cases = [x] + race
            t = np.array([y.end + x.wait for y in cases], object)
            b, a, beat = [np.array(seq, object) for seq in streams]
            recent = np.searchsorted(a, t) - np.searchsorted(a, t - 1)
            err = np.array([float(abs(y.due - u)) if y.due else 4 for u, y in zip(t, cases)])
            ix = np.array(
                [[ceil((u - D("1.5") - D(k) / 10) * fs) - 1 for k in range(21)] for u in t]
            )
            z, w = ix[:, 0], ix[:, -1]
            old = np.array([ceil((u - D("11.5")) * fs) - 1 for u in t])
            steps = (np.diff(A[ix], axis=1) ** 2).sum(2) ** 0.5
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
                    np.log1p(np.maximum(0, p[z])),
                    p[z] < 1,
                    p[z] > 10,
                    (p[z] - p[w]) * 0.5,
                    (p[z] - p[old]) * 0.1,
                    pitch[z],
                    pitch[z] - pitch[w],
                    np.log(steps[:, :10].mean(1) + 1e-10),
                    np.log(steps[:, 10:].mean(1) + 1e-10),
                    np.log1p(recent),
                )
            )
            ids = [y.i for y in cases]
            rival = pair.get(x.i)
            yield dates[tag], x.target, features, ids.index(rival) if rival in ids else None


def verify(root, log):
    expected = {}
    for line in log.read_text().splitlines():
        if line.startswith("event "):
            parts = line.split()
            expected[int(parts[2])] = (int(parts[4]), list(map(float, parts[6:12])))
    ds, lines, mats, partners = zip(*races(root))
    assert set(lines) == set(expected)
    lengths = [len(x) for x in mats]
    assert lengths == [expected[i][0] for i in lines]
    labels = np.repeat(np.arange(len(lines)), lengths)
    first = np.cumsum(lengths) - lengths
    design = np.vstack([x - x[0] for x in mats])
    result = np.zeros((len(lines), 6))
    eta = np.zeros((len(labels), 2))
    for day in sorted(set(ds)):
        test = np.array(ds) == day
        for k, width in enumerate((5, 5, 8, 8, 17, 17)):
            X = design[:, list(range(width)) + ([-1] if k % 2 else [])]

            def objective(b, X=X, test=test):
                w = np.exp(X @ b)
                sums = np.bincount(labels, weights=w)
                loss = np.log(sums[~test]).sum() + b @ b / 2
                return loss, X.T @ (w * ((~test) / sums)[labels]) + b

            opt = minimize(
                objective, np.zeros(X.shape[1]), method="BFGS", jac=True, options={"gtol": 1e-7}
            )
            logits = X @ opt.x
            result[test, k] = -np.log(np.bincount(labels, weights=np.exp(logits))[test])
            if k >= 4:
                eta[test[labels], k - 4] = logits[test[labels]]
    error = np.abs(result - np.array([expected[i][1] for i in lines])).max()
    print(len(lines), len(design), "max log probability difference", error)
    print("gains", (result[:, 1::2] - result[:, ::2]).mean(0))
    pairs = [eta[i + j] for i, j in zip(first, partners) if j]
    opposite = [u for u, v in pairs if u * v < 0]
    print("pairs, opposite, state wins", len(pairs), len(opposite), sum(x < 0 for x in opposite))
    assert error < 1e-5


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
