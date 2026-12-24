"""Rebuild all eligible times and peak ranks from integer PCM after checking inputs."""

import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile
import xlrd
from scipy.stats import rankdata

S = 1000000


def clocks(root):
    for spec in ("140a:2,3,15,16", "140b:11,12,13,14,25", "143a:1,2,3,4,5,6,7,9"):
        tag, ids = spec.split(":")
        for i in ids.split(","):
            stem = root / "S04" / f"sw{tag}_Coda_{i}"
            table = xlrd.open_workbook(str(stem.with_suffix(".xls"))).sheet_by_index(0)
            seq = [
                (
                    int(row[1].value),
                    [round(x.value * S) for x in row[4:] if x.value != ""],
                )
                for row in list(table.get_rows())[1:]
            ]
            x, rate = soundfile.read(str(stem.with_suffix(".flac")), dtype="int16")
            assert x.ndim == 1 and rate == 60000
            delta = np.abs(x[1:].astype(np.int32) - x[:-1])
            starts = {c[0] for b, c in seq if b}
            other = {c[0] for b, c in seq if not b}
            own = {u for b, c in seq if b for u in c}
            marks = own | {u for b, c in seq if not b for u in c}
            for t in range(0, (len(x) * S // rate) - 199999, 200000):
                age = t - max([u for u in starts if u <= t] + [-10 * S])
                if age < S or age > 8 * S:
                    continue
                band = {u for u in marks if 200000 <= t - u < 800000}
                if not band or min(band) < S:
                    continue
                u = min(band)
                frame = round(u * 3 / 50)
                levels = [
                    int(delta[j - 30000 : j - 1201].max())
                    for j in (frame, frame - 30000)
                ]
                gap = int(not any(0 < u - v <= 500000 for v in marks))
                yield (
                    stem.name,
                    t,
                    (
                        u,
                        len(band),
                        min(7, age // S),
                        int(bool(other & band)),
                        int(u in other),
                        int(any(0 < j - t <= 200000 for j in starts)),
                        int(bool(own & band)),
                        *levels,
                        gap,
                    ),
                )


def compare(rows, k, match):
    groups = defaultdict(list)
    for name, r in rows:
        groups[(name, r[1], *(r[i] for i in match))].append(r)
    scores = np.zeros(3)
    p = n = pairs = 0
    files = set()
    for key, rs in groups.items():
        labels = np.array([r[k] for r in rs], bool)
        m = int(labels.sum())
        if not m or m == len(rs):
            continue
        files.add(key[0])
        p += m
        n += len(rs) - m
        pairs += m * (len(rs) - m)
        for j, col in enumerate((7, 8, 9)):
            ranks = rankdata([r[col] * (1 if col == 9 else -1) for r in rs])
            scores[j] += ranks[labels].sum() - m * (m + 1) / 2
    return p, n, len(files), pairs, *(scores / pairs if pairs else [np.nan] * 3)


def verify(root, path):
    expected = {}
    targets = {}
    for s in path.read_text().splitlines():
        p = s.split()
        if p[0] == "tick":
            expected[p[1], int(p[2])] = (
                *map(int, p[3:10]),
                *(round(float(x) * 32768) for x in p[10:12]),
                int(p[12]),
            )
        elif p[0] != "phase":
            targets[tuple(p[:3])] = np.array(p[3:], float)
    data = list(clocks(root))
    for name, t, row in data:
        assert row == expected.pop((name, t)), (name, t, row)
    assert not expected
    for (mode, who, target), truth in targets.items():
        day = who[2:5] if who.startswith("sw") else who
        rows = [(name, r) for name, t, r in data if name[2:5] == day]
        if mode == "first":
            keep = {}
            for name, r in rows:
                keep.setdefault((name, r[0]), (name, r))
            rows = list(keep.values())
        elif mode == "noB":
            rows = [(n, r) for n, r in rows if not r[6]]
        elif mode == "drop":
            rows = [
                (n, r) for n, r in rows if n not in ("sw140a_Coda_15", "sw140a_Coda_16")
            ]
        elif mode in ("file", "omit"):
            rows = [(n, r) for n, r in rows if (n == who) == (mode == "file")]
        k = {"band": 3, "exact": 4, "target": 5, "1": 5, "2": 5}[target]
        match = {"1": [2], "2": [2, 3]}.get(target, [])
        actual = compare(rows, k, match)
        np.testing.assert_allclose(actual, truth, atol=1e-12, rtol=0)
        if mode == "main" and target == "band":
            print(
                "post hoc",
                day,
                "match gap",
                compare(rows, k, [9]),
                "gap and age",
                compare(rows, k, [9, 2]),
            )
            by_file = [
                v[4] - v[5]
                for (m, f, t), v in targets.items()
                if m == "file" and f[2:5] == day and t == "band" and v[3]
            ]
            print(
                "equal file advantage",
                mean(by_file),
                "wins",
                sum(x > 0 for x in by_file),
                len(by_file),
            )
    print("verified clocks and summary rows", len(data), len(targets))


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))
