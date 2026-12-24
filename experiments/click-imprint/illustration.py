"""Compare sensor traces with published names in Beguš et al. (2025)."""

import csv
import hashlib
import sys
from collections import defaultdict
from itertools import combinations, product
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import source, vector, template, reversed_gaps, unit, native
from phase_free import S19A

SHIFTS = np.r_[0, np.arange(-170, -9), np.arange(10, 171)] / 10
# Manually read focal examples with full names, deduplicated across figures.
PRINTED = {
    "Pinchy": [(6893, 6914), (6930, 6937), (6940, 6958), (7059, 7073)],
    "Fork": [
        (6330, 6350),
        (6267, 6270),
        (6238, 6238),
        (6889, 6892),
        (6675, 6678),
        (7380, 7384),
        (6681, 6686),
    ],
    "Atwood": [(5086, 5095), (5063, 5074), (5169, 5175), (5190, 5193)],
    "Sam": [(7655, 7660)],
    "TBB": [(8546, 8560), (8566, 8571), (8624, 8626)],
}
# IDs on a, IDs on b, expected counts. First ID alone denotes consecutive IDs.
RUNS = {
    "sw14_119": [
        (8456, 8546, [5] * 15),
        (8471, 8566, [5] * 5 + [6]),
        (8530, 8624, [5, 7, 7]),
        (8516, 8610, [8] + [5] * 14 + [7, 7]),
    ],
    "sw15_090": [
        (7059, [*range(7344, 7350), 7359, 7353, 7360, 7361, 7354], [5] * 11),
        ([7092, 7093, 7094, 7096], [7380, 7381, 7382, 7384], [9, 9, 8, 8]),
    ],
    "sw15_091": [(7564, 7655, [5] * 6)],
}
FAULTS = {
    "sw14_119a": [(0, 1.2)],
    "sw14_119b": [(0, 1.2), (1021.2, 1021.3), (2819.8, 2819.8)],
    "sw15_090b": [(0, 1)],
    "sw15_091b": [(0, 1.1)],
}


def ids(run, side):
    start = run[side]
    return range(start, start + len(run[2])) if isinstance(start, int) else start


def annotations(path):
    data = defaultdict(dict)
    dates = {}
    with path.open(encoding="utf-8-sig") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            tag = row["Tag"]
            dates.setdefault(tag, row["Date"].replace("מרץ", "03").replace("מאי", "05"))
            n = int(row["nClicks"])
            start = float(row["TsTo"])
            g = np.array([float(row[f"ICI{k}"] or "nan") for k in range(1, min(41, n))])
            end = start + float(row["Duration"])
            if 3 <= n <= 41 and np.all(np.isfinite(g) & (g > 0)):
                end = max(end, start + np.cumsum(g)[-1])
            key = int(row["codaNUM2018"] or -line)
            assert key not in data[tag] and np.isfinite(end) and end >= start
            # The only overlength row is on a day with no second tag in S19A.
            assert n <= 41 or (line, tag, n) == (396, "sw061b", 54)
            data[tag][key] = (start, end, g, row["Focal"], line)
    links = {}
    for x, y in combinations(sorted(data), 2):
        if x[:5] == y[:5] and dates[x] == dates[y]:
            links.update(paired(data[x], data[y]))
    assert len(links) == 334
    named = {
        k: name
        for name, ranges in PRINTED.items()
        for lo, hi in ranges
        for k in range(lo, hi + 1)
    }
    assert len(named) == 172
    assert sorted(k for rows in data.values() for k in rows if k in named) == sorted(
        named
    )
    candidates = {p for p in links if set(p) & named.keys()}
    expected = {
        p
        for runs in RUNS.values()
        for run in runs
        for p in zip(ids(run, 0), ids(run, 1), strict=True)
        if set(p) & named.keys()
    }
    assert candidates == expected
    for base, runs in RUNS.items():
        for name, which, side in comparisons(base):
            if name not in PRINTED:
                continue
            other = 1 - side
            pair_ids = [
                (i, j) for r in runs for i, j in zip(ids(r, 0), ids(r, 1), strict=True)
            ]
            for k in which:
                p = pair_ids[k]
                assert named[p[side]] == name and p[other] not in named
                assert data["sw" + base[-3:] + "ab"[side]][p[side]][3] == "1.0"
                assert data["sw" + base[-3:] + "ab"[other]][p[other]][3] in (
                    "0.0",
                    "1.0",
                )
    print(
        "matches, double, named IDs, matched names, double among names",
        len(links),
        sum(links.values()),
        len(named),
        len(candidates),
        sum(links[p] for p in candidates),
    )
    return data, links


def paired(a, b):
    # #1940, preserving CSV order for exact ties.
    pairs = [
        (i, j, x - y)
        for (i, (x, _, s, _, _)), (j, (y, _, t, _, _)) in product(a.items(), b.items())
        if len(s) == len(t) >= 2 and np.all(abs(s - t) <= 0.002)
    ]
    if not pairs:
        return {}
    bins, counts = np.unique(np.rint([v for _, _, v in pairs]), return_counts=True)
    pairs = [p for p in pairs if abs(p[2] - bins[counts.argmax()]) <= 5]
    median = np.median([p[2] for p in pairs])
    for k in (0, 1):
        keep = {}
        for p in pairs:
            key = p[k]
            if key not in keep or abs(p[2] - median) < abs(keep[key][2] - median):
                keep[key] = p
        pairs = list(keep.values())
    return {(i, j): a[i][3] == b[j][3] == "1.0" for i, j, _ in pairs}


def verify(runs, records, links):
    a, b = records
    for run in runs:
        keys = list(zip(ids(run, 0), ids(run, 1), strict=True))
        first, second = keys[0]
        if second == 8610:
            assert all(
                (a[i][4], b[j][4]) == (3573 + k, 3667 + k)
                for k, (i, j) in enumerate(keys)
            )
        err = max(abs(a[i][2] - b[j][2]).max() for i, j in keys)
        print(
            first,
            second,
            "double, max gap error ms",
            sum(links[k] for k in keys),
            round(err * 1000, 6),
        )


def train(tag, marks, calls, wear):
    blocks = []
    faults = FAULTS.get(tag, [])
    safe = []
    g = np.diff(marks)
    for run in np.split(marks, np.flatnonzero((g < 0.25) | (g > 1.5)) + 1):
        for block in run[: len(run) // 48 * 48].reshape(-1, 48):
            t = native(tag, block)
            if t is None:
                continue
            if t[0] < wear[0] + 48 or t[-1] > wear[1] - 48:
                continue
            if any(
                t[0] <= end + 60 and t[-1] >= start - 60
                for start, end, *_ in calls.values()
            ):
                continue
            blocks.append(t)
            safe.append(
                not any(
                    t[0] <= end + 19 and t[-1] >= start - 19 for start, end in faults
                )
            )
    print(tag, "blocks, away from pressure flags", len(blocks), sum(safe))
    assert sum(safe) >= 20
    return blocks, safe


def windows(d, t):
    pos = (SHIFTS[:, None] + t) * 10
    i = pos.astype(int)
    j = i[:, :, None] + np.arange(-3, 2)
    f = (pos - i)[:, :, None, None]
    z = ((1 - f) * d[j] + f * d[j + 1]).reshape(len(pos), len(t), 15)
    assert j.min() >= 0 and j.max() + 1 < len(d) and np.isfinite(z).all()
    return z


def scores(tag, runs, side, calls, marks, folder, pins, wear):
    series, clean = [], []
    for run in runs:
        selected = ids(run, side)
        for k, n in zip(selected, run[2], strict=True):
            lo, hi, g, *_ = calls[k]
            assert len(g) == n - 1 and np.all(np.isfinite(g) & (g > 0))
            assert lo >= wear[0] + 48 and hi <= wear[1] - 48
            assert tag != "sw15_091a" or hi < 6414 or lo > 6450
            series.append(lo + np.r_[0, np.cumsum(g)])
            clean.append(
                not any(
                    lo - 0.4 <= y and hi + 0.4 >= x
                    for i, (x, y, *_) in calls.items()
                    if i not in selected
                )
            )
    t = np.concatenate(series)
    ix = np.floor(10 * (SHIFTS[:, None] + t))
    valid = np.ones(ix.shape, dtype=bool)
    for lo, hi in FAULTS.get(tag, []):
        valid &= (ix + 4 < round(lo * 10)) | (ix - 3 > round(hi * 10))
    blocks, safe = train(tag, marks, calls, wear)
    path = folder / (tag + "prh10.mat")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == pins[path.name]
    raw = loadmat(path, variable_names=["A", "M", "fs"], squeeze_me=True)
    assert raw["fs"] == 10
    out = []
    for key in ("A", "M"):
        d = np.diff(raw[key].astype(float), 2, axis=0)
        v = np.stack([vector(d, t) for t in blocks])
        w = template(v)
        z = windows(d, t)
        out.append(unit(z) @ w)
        if key == "A":
            alt = windows(d, np.concatenate([reversed_gaps(t) for t in series]))
            out.extend(
                [unit(alt) @ w, unit(z) @ template(v[safe]), np.linalg.norm(z, axis=2)]
            )
    return np.stack(out), np.array(clean), valid


def rank(y):
    return 1 + np.count_nonzero(y[1:] >= y[0])


def report(name, a, b, part, subset, valid):
    keep = np.isin(part, subset)
    print(name, len(subset), sum(keep))
    if not len(subset):
        return
    for label, x, y in zip(
        ("A", "reversed", "fault screen", "length", "M"),
        a[:, :, keep],
        b[:, :, keep],
        strict=True,
    ):
        values = (x.mean(1), y.mean(1), (y - x).mean(1))
        print(
            label,
            "other, named, difference (rank)",
            " ".join(f"{u[0]:.6f} ({rank(u)})" for u in values),
        )
    diff = b[0] - a[0]
    ok = valid[:, keep].all(1)
    if not ok.all():
        print(
            "A without flagged supports",
            rank(diff[ok][:, keep].mean(1)) if ok[0] else "abstain",
            "of",
            ok.sum(),
        )
    c = np.array([diff[0, part == k].mean() for k in subset])
    print("A by coda", c.round(4), "positive", sum(c > 0), "equal", round(c.mean(), 5))
    if len(subset) > 1:
        omit = np.stack([diff[:, keep & (part != k)].mean(1) for k in subset])
        ranks = list(map(rank, omit))
        halves = np.split(subset, [len(subset) // 2])
        print("A halves", *(round(diff[0, np.isin(part, h)].mean(), 5) for h in halves))
        print(
            "A omit",
            round(omit[:, 0].min(), 5),
            round(omit[:, 0].max(), 5),
            min(ranks),
            max(ranks),
        )

    assert np.all(c != 0)
    return sum(c > 0)


def comparisons(first):
    if first == "sw15_090":
        return [("Pinchy", range(11), 0), ("Fork", range(11, 15), 1)]
    if first == "sw15_091":
        return [("Sam", range(6), 1)]
    return [
        (name, subset, 1)
        for name, subset in [
            ("3d first", range(15)),
            ("3d second", range(15, 21)),
            ("5b", range(21, 24)),
            ("TBB", range(24)),
            ("double", range(15, 24)),
            ("without 8571", np.delete(np.arange(24), 20)),
            ("S10", range(24, 41)),
        ]
    ]


def launch(dialogues, retag):
    """Check the two disputed W02 line numbers without using their labels."""
    assert (
        hashlib.sha256(dialogues.read_bytes()).hexdigest()
        == "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    )
    with dialogues.open() as f:
        cases = {i: r for i, r in enumerate(csv.DictReader(f), 2) if i in (2100, 2152)}
    with retag.open() as f:
        rows = list(enumerate(csv.DictReader(f), 2))
    for line, x in cases.items():
        n = int(x["nClicks"])
        found = [
            (i, r["codaNUM2018"])
            for i, r in rows
            if r["Tag"] == x["REC"][:6]
            and int(r["nClicks"]) == n
            and abs(Decimal(r["TsTo"]) - Decimal(x["TsTo"])) <= Decimal(".001")
            and all(
                abs(Decimal(r[f"ICI{k}"]) - Decimal(x[f"ICI{k}"])) <= Decimal(".002")
                for k in range(1, n)
            )
        ]
        print("W02, S19A and ID", line, found)


def main(table, folder, path, dialogues=None):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    with table.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == source.edge.SHA256
    assert hashlib.sha256(path.read_bytes()).hexdigest() == S19A
    if dialogues:
        launch(dialogues, path)
    data, links = annotations(path)
    dep = source.LABELS / "deployments.csv"
    assert (
        hashlib.sha256(dep.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        == source.WEAR
    )
    with dep.open() as f:
        wear = {
            r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
            for r in csv.DictReader(f)
        }
    pins = {
        name: h
        for h, name in map(
            str.split, (source.LABELS / "inputs.sha256").read_text().splitlines()
        )
    }
    streams = source.next_click.read(table, [base + s for base in RUNS for s in "ab"])
    rates = []
    for base, runs in RUNS.items():
        tags = [base + s for s in "ab"]
        records = [data["sw" + t[-4:]] for t in tags]
        verify(runs, records, links)
        res = [
            scores(t, runs, i, records[i], streams[t], folder, pins, wear[t])
            for i, t in enumerate(tags)
        ]
        counts = np.concatenate([r[2] for r in runs])
        part = np.repeat(np.arange(len(counts)), counts)
        clean = res[0][1] & res[1][1]
        valid = res[0][2] & res[1][2]
        for name, which, owner in comparisons(base):
            idx = np.array(which)
            a, b = res[1 - owner][0], res[owner][0]
            print("partner, named", tags[1 - owner], tags[owner])
            hits = report(name, a, b, part, idx, valid)
            if name in PRINTED:
                rates.append((hits, len(which) * owner, len(which)))
            if not clean[idx].all():
                named_ids = np.array([k for run in runs for k in ids(run, owner)])
                print("excluded by nearby rows", named_ids[idx[~clean[idx]]])
                report(name + " screened", a, b, part, idx[clean[idx]], valid)
    r = np.array(rates)
    print("wins, always b, total", r.sum(0))
    print("equal names", (r[:, :2] / r[:, 2:]).mean(0).round(5))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
