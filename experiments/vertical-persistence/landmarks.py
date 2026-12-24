"""Pair landmarks before comparing outcomes. No cross-recorder coda alignment required."""

import csv, sys, hashlib
from collections import defaultdict
from pathlib import Path
from decimal import Decimal as D
from functools import lru_cache
from itertools import combinations
import numpy as np
from scipy.io import loadmat

clocks = {
    "119a": ("119b", "1870.1730", 7260),
    "061b": ("061c", "3833.8352", 7260),
    "090a": ("090b", "1449.8021", 7260),
    "091a": ("091b", "2000.2433", 10860),
    "106a": ("106b", "12898", 0),
    "114a": ("114b", "4286", 0),
    "100a": ("100b", "2751", 0),
}
checks = {
    "roles.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "deployments.csv": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
}


def verified(path, h):
    if hashlib.sha256(path.read_bytes()).hexdigest() != h:
        raise ValueError(path)
    return path


def read(d, key):
    with verified(d / key, checks[key]).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


@lru_cache(None)
def sensor(d, repo, k):
    pins = {
        r[0]: r[1]
        for r in csv.reader(
            (repo / "experiments/frame-qc/files.tsv").read_text().splitlines(), delimiter="\t"
        )
    }
    (path,) = (d / "S06").glob("sw??_" + k + "prh10.mat")
    tr = loadmat(
        verified(path, pins[path.name]), squeeze_me=True, variable_names=["fs", "p", "pitch"]
    )
    assert tr["fs"] == 10
    (row,) = [r for r in read(d, "deployments.csv") if r["tag"][-4:] == k]
    p = tr["p"].astype(float)
    return (
        p,
        np.rad2deg(tr["pitch"].astype(float)),
        max(2, int(row["on_whale_s"])),
        min(len(p) // 10, int(row["off_whale_s"])),
    )


@lru_cache(None)
def listing(d, key):
    marks = defaultdict(list)
    by = defaultdict(list)
    for i, r in enumerate(read(d, key)):
        k = r.get("Tag", r["REC"])[2:6]
        n = int(r["nClicks"])
        if not 3 <= n <= 41:
            continue
        g = tuple(D(r[f"ICI{j}"]) for j in range(1, n))
        if not all(x.is_finite() and x > 0 for x in g):
            continue
        t = D(r["TsTo"])
        v = g[-1] * (n - 2) / sum(g[:-1])
        role = 1 if int(r["Whale"]) == 1 else 2
        marks[k].append(
            (
                t,
                i,
                t + sum(g),
                role,
                float(sum(g) / (n - 1)),
                int(v >= D(".8")) + int(v > D("1.25")),
                g,
            )
        )
        if role == 1:
            by[k[:3], n].append((k, i, g))
    bad = set()
    for z in by.values():
        for (a, i, g), (b, j, h) in combinations(z, 2):
            if a != b and max(abs(x - y) for x, y in zip(g, h)) < D(".002"):
                bad.update([i, j])
    return {k: sorted(v) for k, v in marks.items()}, bad


def features(trace, time):
    p, a, lo, hi = trace
    i = int(time * 10)
    if time - 60 < lo or time + 60 > hi:
        return
    raw = p[i - 600 : i]
    if not np.isfinite(raw).all() or np.max(abs(np.diff(raw))) > 5:
        return
    ps = np.median(raw.reshape(60, 10), axis=1)
    angles = a[i - 50 : i].reshape(5, 10)
    if min(np.isfinite(angles).sum(1)) < 5:
        return
    pitch = np.nanmedian(angles, axis=1).mean()
    depth = ps[-5:].mean()
    speed = (depth - ps[-10:-5].mean()) / 5
    return np.array(
        [depth, speed, pitch, depth - ps[-35:-30].mean(), ps[-30:].std(), ps[-60:-55].mean()]
    )


def coda(stream, u, v, bad):
    return [r for r in stream if u <= r[0] and r[2] < v and r[1] not in bad]


def context(seq):
    own = [r for r in seq if r[3] == 1]
    other = [r for r in seq if r[3] == 2]
    agree = int(own[-1][5] == other[-1][5]) if own and other else -1
    faster = -1
    if len(seq) >= 2:
        p, q = seq[-2:]
        if p[3] == q[3] and q[0] - p[2] >= D(".1"):
            faster = int(q[4] < p[4])
    return int(bool(own)), int(bool(other)), faster, agree


def rows(data, repo, key="roles.csv", clean=False, slip=0, phase=0):
    marks, bad = listing(data, key)
    if not clean:
        bad = set()
    for a, (b, offset, prefix) in clocks.items():
        shift = D(offset) + slip
        A, B = (sensor(data, repo, k) for k in (a, b))
        for t in range(phase, B[3], 60):
            if t - 60 < prefix:
                continue
            u = t + shift
            x, y = features(A, u), features(B, t)
            if x is None or y is None:
                continue
            s = coda(marks[a], u - 30, u - 1, bad)
            r = coda(marks[b], t - 30, t - 1, bad) if b in marks else None
            own, other, fast, agree = context(s)
            near = abs(x[0] - y[0])
            shallow = max(x[0], y[0]) < 30
            safe = shallow and min(x[2], y[2]) >= -20 and max(x[1], y[1]) < 0.5
            yield dict(
                a=a,
                b=b,
                t=t,
                off=shift,
                primary=bool(prefix),
                x=x,
                y=y,
                mark=int(bool(s)),
                own=own,
                other=other,
                fast=fast,
                agree=agree,
                bmark=-1 if r is None else int(bool(r)),
                early=int(bool(coda(marks[a], u - 60, u - 31, bad))),
                shallow=shallow,
                safe=safe,
                near=near <= 10,
                apart=near >= 30,
            )


if __name__ == "__main__":
    d, repo = map(Path, sys.argv[1:3])
    data = list(rows(d, repo))
    for a in clocks:
        print(
            a,
            "all [n, marked, own, accel possible, both roles, instrument B] safe shallow near apart",
        )
        for rule in [None, "safe", "shallow", "near", "apart"]:
            group = [r for r in data if r["a"] == a and (rule is None or r[rule])]
            print(
                rule or "all",
                len(group),
                *(
                    sum(r[k] > b for r in group)
                    for k, b in [
                        ("mark", 0),
                        ("own", 0),
                        ("fast", -1),
                        ("agree", -1),
                        ("bmark", 0),
                    ]
                ),
            )
