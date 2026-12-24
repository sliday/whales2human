"""Is an outside onset recoverable from a pause in pooled marks?"""

import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import mean

import soundfile as sf
import xlrd

HOME = Path(__file__).parent
T = 200_000
U = 5 * T
OLD = ["091a", "097a", "100a", "103a", "115b", "133a", "134a"]
CLIPS = {
    "140a": [2, 3, 15, 16],
    "140b": [11, 12, 13, 14, 25],
    "143a": [1, 2, 3, 4, 5, 6, 7, 9],
}


def verified(root, manifest, name):
    digests = {
        n: h
        for h, n in (s.split() for s in (HOME / manifest).read_text().splitlines() if s)
    }
    p = root / name
    with p.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == digests[name], name
    return p


def us(x):
    return round(float(x) * U)


def read(old, may):
    data = defaultdict(list)
    limits = {}
    p = verified(
        old, "wearer-join.sha256", "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    )
    with p.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            name = r["Tag"][2:]
            if name not in OLD:
                continue
            assert r["Focal"] in ("0.0", "1.0")
            seq = [us(r["TsTo"])]
            for j in range(1, min(40, int(r["nClicks"]))):
                gap = r[f"ICI{j}"]
                if not gap or float(gap) <= 0:
                    break
                seq.append(seq[-1] + us(gap))
            data[name].append((r["Focal"] == "1.0", seq, i))
    for tag, ids in CLIPS.items():
        for i in ids:
            name = f"sw{tag}_Coda_{i}"
            sheet = xlrd.open_workbook(
                str(verified(may, "inputs.sha256", "S04/" + name + ".xls"))
            ).sheet_by_index(0)
            audio = sf.info(
                str(verified(may, "may-audio.sha256", "S04/" + name + ".flac"))
            )
            limits[name] = audio.frames * U // audio.samplerate
            for j in range(1, sheet.nrows):
                assert sheet.cell_value(j, 1) in (0, 1)
                data[name].append(
                    (
                        sheet.cell_value(j, 1) == 1,
                        [us(x) for x in sheet.row_values(j)[4:] if x != ""],
                        j + 1,
                    )
                )
    return data, limits


def flags(times, u):
    mid = bisect_left(times, u - U // 2)
    return int(mid == bisect_left(times, u)), int(mid == bisect_left(times, u - U))


def ticks(rows, limit, offset):
    b = sorted(s[0] for own, s, _ in rows if own)
    a = sorted(s[0] for own, s, _ in rows if not own)
    marks = sorted({x for _, s, _ in rows for x in s})
    for i, base in enumerate(b):
        for t in range(base + U + (offset - base) % T, base + 8 * U + 1, T):
            if t + T > limit or bisect_right(b, t) != i + 1:
                continue
            y = int(i + 1 < len(b) and b[i + 1] <= t + T)
            lo, hi = t - 4 * T, t - T
            j, k = bisect_right(marks, lo), bisect_right(marks, hi)
            if j == k or marks[j] < U:
                yield t, y, 0, 0, 0, 0, 0
                continue
            u = marks[j]
            now, past = flags(marks, u)
            assert flags(marks[:j], u) == (now, past)
            start = int(bisect_right(a, hi) > bisect_right(a, lo))
            yield t, y, k - j, u, start, now, past


def rate(n, d):
    return n / d if d else float("nan")


def result(rows, idx):
    # name, t, B, count, u, A, I, O
    groups = defaultdict(list)
    for r in rows:
        groups[r[0], r[3]].append(r)
    tests = [6, 7] if idx == 5 else [6, 7, 5]
    scores = [0.0] * len(tests)
    p = n = pairs = 0
    streams = set()
    for block in groups.values():
        pos = [r for r in block if r[idx]]
        neg = [r for r in block if not r[idx]]
        if not pos or not neg:
            continue
        p += len(pos)
        n += len(neg)
        streams.add(pos[0][0])
        count = len(pos) * len(neg)
        pairs += count
        for k, col in enumerate(tests):
            scores[k] += (
                count * (1 + mean(x[col] for x in pos) - mean(x[col] for x in neg)) / 2
            )
    return p, n, len(streams), pairs, *[rate(v, pairs) for v in scores]


def describe(label, rows, idx):
    conf = []
    for col in (6, 7):
        tp, fp, fn, tn = [
            sum((r[idx], r[col]) == key for r in rows)
            for key in [(1, 1), (0, 1), (1, 0), (0, 0)]
        ]
        conf.extend([tp, fp, fn, tn, (rate(tp, tp + fn) + rate(tn, tn + fp)) / 2])
    print(label, idx, *conf, "matched", *result(rows, idx))


def main(old, may):
    data, limits = read(old, may)
    for panel, expected in zip(
        ("old", "140", "143"), [(4235, 152), (2648, 107), (2125, 69)]
    ):
        names = [
            s
            for s in data
            if (s in OLD if panel == "old" else s.startswith("sw" + panel))
        ]
        for offset in (0, T // 2):
            allrows = [
                (s, *r)
                for s in names
                for r in ticks(data[s], limits.get(s, 10**18), offset)
            ]
            rows = [r for r in allrows if r[3]]
            if not offset:
                assert (len(allrows), sum(x[2] for x in allrows)) == expected
                print("panel", panel, len(allrows), len(rows), sum(x[2] for x in rows))
                if "--detail" in sys.argv:
                    for r in rows:
                        print("case", *r)
            if not offset:
                # After scoring: how much do overlapping windows and the last
                # wearer coda contribute? Never use these screens for prediction.
                own = {
                    s: sorted({x for b, seq, _ in data[s] if b for x in seq})
                    for s in names
                }
                unique = {}
                outside = []
                for r in rows:
                    s, t, _, _, u, *_ = r
                    unique.setdefault((s, u), r)
                    if bisect_right(own[s], t - T) == bisect_right(own[s], t - 4 * T):
                        outside.append(r)
                for idx in (5, 2):
                    describe("first " + panel, list(unique.values()), idx)
                    describe("no-B " + panel, outside, idx)
            for idx in (5, 2):
                if offset:
                    describe("offset " + panel, rows, idx)
                    continue
                describe("panel " + panel, rows, idx)
                for s in names:
                    describe("stream " + s, [r for r in rows if r[0] == s], idx)
                    print(
                        "omit",
                        panel,
                        s,
                        idx,
                        *result([r for r in rows if r[0] != s], idx),
                    )
                if panel == "140":
                    describe(
                        "both dropped",
                        [
                            r
                            for r in rows
                            if r[0] not in ("sw140a_Coda_15", "sw140a_Coda_16")
                        ],
                        idx,
                    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
