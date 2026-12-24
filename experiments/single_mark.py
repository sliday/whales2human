"""One mark at a time. Compare earlier sound on the #794 clock."""

import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict, namedtuple
from itertools import product
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile as sf
import xlrd

HOME = Path(__file__).parent
FILES = {
    "140a": [2, 3, 15, 16],
    "140b": [11, 12, 13, 14, 25],
    "143a": [1, 2, 3, 4, 5, 6, 7, 9],
}
U = 1000000
T = U // 5
Tick = namedtuple(
    "Tick", "file t u count age band exact target own recent older gap offset"
)


def checked(root, name, manifest):
    hashes = {
        n: h
        for h, n in (s.split() for s in (HOME / manifest).read_text().splitlines() if s)
    }
    p = root / name
    with p.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == hashes[name]
    return p


def read(root, file):
    audio, fs = sf.read(
        checked(root, f"S04/{file}.flac", "may-audio.sha256"), always_2d=True
    )
    wave = audio.mean(1)
    sheet = xlrd.open_workbook(
        str(checked(root, f"S04/{file}.xls", "inputs.sha256"))
    ).sheet_by_index(0)
    a, b, own, times = set(), [], set(), {}
    for j in range(1, sheet.nrows):
        role = sheet.cell_value(j, 1)
        assert role in (0, 1)
        marks = []
        for x in sheet.row_values(j)[4:]:
            if x != "":
                u = round(x * U)
                marks.append(u)
                times.setdefault(u, set()).add(round(x * fs))
        if role:
            b.append(marks[0])
            own.update(marks)
        else:
            a.add(marks[0])
    b.sort()
    clicks = sorted(times)
    for t in range(0, len(wave) * U // fs - T + 1, T):
        idx = bisect_right(b, t)
        if not idx or not U <= t - b[idx - 1] <= 8 * U:
            continue
        band = clicks[bisect_right(clicks, t - 4 * T) : bisect_right(clicks, t - T)]
        if not band or band[0] < U:
            continue
        u = band[0]
        anchor = round(u * fs / U)
        values = []
        for shift in (0, round(fs * 0.5)):
            lo = anchor - round(fs * 0.5) - shift
            hi = anchor - round(fs * 0.020) - shift
            v = abs(np.diff(wave[lo:hi])).max()
            assert v == abs(np.diff(wave[:hi][lo:])).max()
            values.append(v)
        yield Tick(
            file,
            t,
            u,
            len(band),
            min(7, (t - b[idx - 1]) // U),
            int(any(x in a for x in band)),
            int(u in a),
            int(idx < len(b) and b[idx] <= t + T),
            int(any(x in own for x in band)),
            *values,
            int(bisect_left(clicks, u) == bisect_left(clicks, u - U // 2)),
            int(times[u] != {anchor}),
        )


def compare(data, key, extra=()):
    groups = defaultdict(list)
    for r in data:
        groups[(r.file, r.count, *(getattr(r, k) for k in extra))].append(r)
    p = n = 0
    files = set()
    pairs = []
    for group in groups.values():
        pos = [r for r in group if getattr(r, key)]
        neg = [r for r in group if not getattr(r, key)]
        if not pos or not neg:
            continue
        files.add(pos[0].file)
        p += len(pos)
        n += len(neg)
        pairs.extend(product(pos, neg))

    def score(attr):
        sign = -1 if attr == "gap" else 1
        return mean(
            0.5 + 0.5 * sign * int(np.sign(getattr(y, attr) - getattr(x, attr)))
            for x, y in pairs
        )

    return (
        p,
        n,
        len(files),
        len(pairs),
        *[score(k) if pairs else float("nan") for k in ("recent", "older", "gap")],
    )


def report(day, rows):
    files = sorted({x.file for x in rows})
    print(
        "phase",
        day,
        len(rows),
        sum(x.offset for x in rows),
        len({(x.file, x.u) for x in rows if x.offset}),
    )
    if "--detail" in sys.argv:
        for x in rows:
            print("tick", *x)
    first = {}
    for x in rows:
        first.setdefault((x.file, x.u), x)
    for key in ("band", "exact", "target"):
        print("main", day, key, *compare(rows, key))
        if key == "exact":
            continue
        print("first", day, key, *compare(first.values(), key))
        print("noB", day, key, *compare([x for x in rows if not x.own], key))
        if key == "target":
            for extra in [("age",), ("age", "band")]:
                print("age", day, len(extra), *compare(rows, key, extra))
        for file in files:
            print("file", file, key, *compare([x for x in rows if x.file == file], key))
            print("omit", file, key, *compare([x for x in rows if x.file != file], key))
        if day == "140":
            print(
                "drop",
                day,
                key,
                *compare(
                    [
                        x
                        for x in rows
                        if x.file not in ("sw140a_Coda_15", "sw140a_Coda_16")
                    ],
                    key,
                ),
            )


if __name__ == "__main__":
    for day, n, m in [("140", 782, 36), ("143", 508, 20)]:
        rows = [
            r
            for tag, ids in FILES.items()
            if tag.startswith(day)
            for i in ids
            for r in read(Path(sys.argv[1]), f"sw{tag}_Coda_{i}")
        ]
        assert (len(rows), sum(x.target for x in rows)) == (n, m)
        report(day, rows)
