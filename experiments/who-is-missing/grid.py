"""Blind exposure and matching. No outcome tabulations."""

import csv
from collections import defaultdict
from pathlib import Path
import hashlib
import sys
import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter
from scipy.optimize import linear_sum_assignment

tags = "119a 119b 078a 078b 078c 090a 090b 091a 091b".split()
hashes = {
    "S01": ("dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
    "S19A": ("roles.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}


def read(data, repo, source="S01"):
    name, h = hashes[source]
    assert hashlib.sha256((data / name).read_bytes()).hexdigest() == h
    sys.path.insert(0, str(repo / "experiments/listing-share"))
    from measure import clocks

    calls = defaultdict(list)
    with (data / name).open(encoding="utf-8-sig") as f:
        for j, r in enumerate(csv.DictReader(f)):
            k = r.get("Tag", r["REC"])[2:6]
            if k not in tags:
                continue
            g = [float(r.get(f"ICI{i}") or 0) for i in range(1, 41)]
            calls[k].append(
                (
                    float(r["TsTo"]),
                    float(r["Duration"]),
                    int(float(r["nClicks"])),
                    g,
                    int(r["Whale"]) == 1,
                    j,
                )
            )
    cols = {k: tuple(np.array(x) for x in zip(*sorted(calls[k]))) for k in tags}
    offsets = clocks(cols, 4)
    for (a, b), x in offsets.items():
        assert abs(offsets[b, a] + x) < 0.01
    return cols, offsets


def sensors(data, repo):
    pins = dict(
        s.split()[::-1]
        for s in (repo / "experiments/listing-share/inputs.sha256").read_text().splitlines()
        if s
    )
    out = {}
    for k in tags:
        (path,) = (data / "S06").glob("sw??_" + k + "prh10.mat")
        assert hashlib.sha256(path.read_bytes()).hexdigest() == pins[path.name]
        x = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "fs"])
        assert x["fs"] == 10
        p = x["p"].astype(float)
        angle = np.degrees(x["pitch"].astype(float))
        worn = np.flatnonzero(p > 20)
        p[0] = p[1]
        depth = np.roll(median_filter(p, 5, mode="nearest"), 2)
        speed = (np.roll(depth, 10) - np.roll(depth, 60)) / 5

        def prev50(a):
            cs = np.r_[0.0, a.cumsum(dtype=float)]
            return (cs - np.roll(cs, 50))[:-1]

        n = prev50(np.isfinite(angle))
        pitch = prev50(np.nan_to_num(angle)) / np.maximum(n, 1)
        pitch[n == 0] = np.nan
        down = (speed >= 0.5) & (pitch <= -20)
        level = (abs(speed) < 0.3) & (abs(pitch) < 20)
        out[k] = (worn[0], worn[-1], depth, down, level)
    return out


def get(trace, k, t, restrict):
    lo, hi, z, d, l = trace[k]
    i = np.rint(10 * t).astype(int)
    use = (i >= lo + 64) & (i <= hi)
    if restrict:
        cuts = {"078c": 16346, "091a": 6432}
        stops = {"119a": 33470, "119b": 31620, "090b": 32485}
        if k in cuts:
            use &= abs(t - cuts[k]) > 60
        if k in stops:
            use &= t < stops[k]
    j = i.clip(0, len(z) - 1)
    return use, z[j], use & d[j], use & l[j]


def assign(trace, offsets, remove="", slip=0, restrict=False, pairs=False):
    out = {}
    for a in tags:
        if a == remove:
            continue
        t = np.arange(trace[a][1] // 10 + 1)
        ok, z, d, l = get(trace, a, t, restrict)
        div = d & (z >= 2) & (z < 200)
        n = np.zeros(len(t), int)
        joint = np.zeros(len(t), bool)
        other = joint.copy()
        close = joint.copy()
        for (k, b), offset in offsets.items():
            if k != a or b == remove:
                continue
            live, p, v, w = get(trace, b, t - offset + slip, restrict)
            n += live
            joint |= v
            other |= w & (p < 30)
            close |= v & (abs(p - z) <= 8.7)
        ix = t[div]
        surf = (z < 2).cumsum()
        first = ix[np.r_[True, (np.diff(ix) > 30) | (np.diff(surf[ix]) > 0)]] if ix.size else ix
        if not ix.size:
            continue
        start = first[np.maximum(0, first.searchsorted(t, "right") - 1)]
        labels = np.where(
            div & ((n == 1) if pairs else True), np.where(joint, 2, other.astype(int)), 0
        )
        out[a] = dict(t=t, z=z, start=start, y=labels, close=close & (labels == 2))
    return out


def subsets(view):
    blocks = []
    matched = []
    for a, row in view.items():
        y = row["y"]
        cells = defaultdict(lambda: [[], []])
        for i in np.arange(0, len(y) - 9, 10):
            if not y[i] or not np.all(y[i : i + 10] == y[i]):
                continue
            s = row["start"][i]
            assert row["start"][i + 9] == s
            z = row["z"][i : i + 10].mean()
            b = (a, i, s, y[i], z)
            blocks.append(b)
            cells[int(z // 25), i + 5 - s < 60][y[i] - 1].append(b)
        for solo, joint in cells.values():
            if not solo or not joint:
                continue
            cost = np.array(
                [[abs(s[1] - j[1]) + abs(s[4] - j[4]) / 100000 for j in joint] for s in solo]
            )
            i, j = linear_sum_assignment(cost)
            matched.extend((solo[u], joint[v]) for u, v in zip(i, j))
    return blocks, matched


def report(view):
    blocks, matches = subsets(view)
    print("tag solo_s joint_s close_s descents_S J blocks_S J matched_pairs descents_matched_S J")
    for a in list(view) + ["all"]:
        sub = [r for k, r in view.items() if a in ("all", k)]
        b = [r for r in blocks if a in ("all", r[0])]
        m = [r for r in matches if a in ("all", r[0][0])]
        print(
            a,
            *(sum(np.sum(r["y"] == j) for r in sub) for j in (1, 2)),
            sum(np.sum(r["close"]) for r in sub),
            *(sum(len(set(r["start"][r["y"] == j])) for r in sub) for j in (1, 2)),
            *(sum(r[3] == j for r in b) for j in (1, 2)),
            len(m),
            *(len({(r[j][0], r[j][2]) for r in m}) for j in (0, 1)),
        )
    if matches:
        print(
            "median abs diff time & depth",
            np.median([[abs(i[1] - j[1]), abs(i[4] - j[4])] for i, j in matches], 0),
        )


if __name__ == "__main__":
    data, repo = map(Path, sys.argv[1:3])
    tr = sensors(data, repo)
    for source in hashes:
        calls, off = read(data, repo, source)
        print(source, off)
        report(assign(tr, off))
