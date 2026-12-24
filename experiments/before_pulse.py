"""Paired history comparison for #2181. All time intervals are half-open."""

import hashlib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile as sf
import xlrd

HOME = Path(__file__).parent
MAY = {
    "140a": [2, 3, 15, 16],
    "140b": [11, 12, 13, 14, 25],
    "143a": [1, 2, 3, 4, 5, 6, 7, 9],
}


def inputs(remote, may):
    h = {}
    for manifest in ("paired-opening", "may-audio", "inputs"):
        for line in (HOME / (manifest + ".sha256")).read_text().splitlines():
            if line:
                digest, name = line.split()
                if name.startswith(("Remote/", "S04/")):
                    assert h.setdefault(name, digest) == digest
    paths = []
    years = defaultdict(list)
    for name in h:
        if name.startswith("Remote/") and name.endswith(".xls"):
            year, num = re.match(r"Remote/(CETI\d+)-(\d+)", name).groups()
            years[year].append((int(num), name))
    for year, series in sorted(years.items()):
        prev = -100
        for num, name in sorted(series):
            if num > prev + 5:
                block = f"{year}-{num:03}"
            prev = num
            paths.append(("Remote", block, remote, name, name[:-3] + "WAV"))
    assert len(paths) == 33
    for tag, ids in MAY.items():
        for i in ids:
            name = f"sw{tag}_Coda_{i}"
            paths.append(
                (tag[:3], name, may, "S04/" + name + ".xls", "S04/" + name + ".flac")
            )
    for _, _, root, sheet, audio in paths:
        for name in (sheet, audio):
            with (root / name).open("rb") as f:
                assert hashlib.file_digest(f, "sha256").hexdigest() == h[name], name
    return paths


def credit(a, b):
    return int(a < b) + 0.5 * int(a == b)


def peak(x, lo, hi, cut=None):
    if cut is None:
        return np.abs(np.diff(x[lo:hi])).max()
    a, b = cut
    return max(peak(x, u, v) for u, v in [(lo, a), (b, hi)] if v - u >= 2)


def measure(audio, sheet, remote, flow, symmetric=False):
    y, fs = sf.read(str(audio), dtype="float64", always_2d=True)
    x = y.mean(axis=1)
    half = round(fs * 0.5)
    guard = round(fs * 0.02)
    book = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
    for j in range(0 if remote else 1, book.nrows):
        clicks = [
            round(fs * float(v))
            for v in book.row_values(j)[0 if remote else 4 :]
            if v != ""
        ]
        flow["rows"] += 1
        if (
            len(clicks) < 2
            or clicks[0] >= clicks[1]
            or min(clicks) < 0
            or max(clicks) >= len(x)
        ):
            flow["invalid"] += 1
            continue
        a, b = clicks[:2]
        if a < fs:
            flow["edge"] += 1
            continue
        windows = [
            (u - half - shift, u - guard - shift) for shift in (0, half) for u in (a, b)
        ]
        levels = [peak(x, l, r) for l, r in windows]
        for (lo, hi), value in zip(windows, levels):
            assert peak(x[:hi], lo, hi) == value
        clipped = any(np.max(abs(y[lo:hi])) >= 0.999 for lo, hi in windows)
        l, r = windows[1]
        mid = round((a + b) / 2)
        first_cut = (a - round(0.010 * fs), a + guard)
        before, after = (0.015, 0.015) if symmetric else (0.010, 0.020)
        cuts = [first_cut, (mid - round(before * fs), mid + round(after * fs))]
        removed = []
        if all(l <= u < v <= r and max(u - l, r - v) >= 2 for u, v in cuts):
            removed = [credit(levels[0], peak(x, l, r, c)) for c in cuts]
        yield (
            j + 1,
            credit(*levels[:2]),
            credit(*levels[2:]),
            int(clipped),
            int(not l <= a < r),
            *removed,
        )


def avg(rows):
    return np.array([mean(r[k] for r in rows) for k in (1, 2)])


def report(name, groups, flow):
    allrows = [r for rows in groups.values() for r in rows]
    print(
        "summary",
        name,
        dict(flow),
        len(allrows),
        avg(allrows),
        *[dict(Counter(r[k] for r in allrows)) for k in (1, 2)],
    )
    scores = []
    for group, rows in sorted(groups.items()):
        print("block", group, len(rows), avg(rows) if rows else "-")
        if rows:
            scores.append(avg(rows))
    if name == "Remote":
        for year in ("CETI22", "CETI23"):
            rows = [r for g, rs in groups.items() if g.startswith(year) for r in rs]
            if rows:
                print("year", year, len(rows), avg(rows))
        print(
            "equal",
            np.mean(scores, axis=0),
            sum(int(a > b) for a, b in scores),
            len(scores),
        )
        leave = np.array(
            [np.mean(scores[:i] + scores[i + 1 :], axis=0) for i in range(len(scores))]
        )
    else:
        leave = np.array(
            [
                avg([r for g, rs in groups.items() if g != drop for r in rs])
                for drop in groups
            ]
        )
        if name == "140":
            print(
                "without 15/16",
                avg(
                    [
                        r
                        for g, rs in groups.items()
                        if g not in ("sw140a_Coda_15", "sw140a_Coda_16")
                        for r in rs
                    ]
                ),
            )
    delta = leave[:, 0] - leave[:, 1]
    print("range", name, leave.min(0), leave.max(0), delta.min(), delta.max())
    for test, k, v in [("exclude rails", 3, 0), ("outside", 4, 1)]:
        rows = [r for r in allrows if r[k] == v]
        print(test, name, len(rows), avg(rows) if rows else "-")
    cuts = [r for r in allrows if len(r) == 7]
    print(
        "remove",
        name,
        len(cuts),
        [mean(r[i] for r in cuts) for i in (1, 5, 6)] if cuts else "-",
    )


def main(remote, may, symmetric=False):
    panels = defaultdict(lambda: defaultdict(list))
    flows = defaultdict(Counter)
    for panel, block, root, sheet, audio in inputs(remote, may):
        rows = list(
            measure(
                root / audio, root / sheet, panel == "Remote", flows[panel], symmetric
            )
        )
        panels[panel][block].extend(rows)
        if "--detail" in sys.argv:
            for row in rows:
                print("row", panel, block, Path(sheet).stem, *row)
    for panel in panels:
        report(panel, panels[panel], flows[panel])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]), symmetric="--symmetric-midpoint" in sys.argv[3:])
