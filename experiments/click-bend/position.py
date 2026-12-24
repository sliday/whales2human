"""Check every candidate in views.txt with unrounded times and alternate matches."""

import csv
import hashlib
import re
import sys
import wave
from collections import defaultdict
from decimal import Decimal as D
from itertools import accumulate, product
from pathlib import Path
from statistics import median

P = Path(__file__).resolve().parent


def check_offset(x, y, k, tol):
    if len(x) != len(y):
        return None
    delta = [b - a for a, b in zip(x, y)]
    focal = delta.pop(k - 1) if k else 0
    if max(delta) - min(delta) > tol:
        return None
    mid = median(delta)
    return mid, focal - mid, max(abs(z - mid) for z in delta)


def ipis(v):
    return [D(v.get(f"IPI{k}") or 0) for k in range(1, int(v["nClicks"]) + 1)]


def change(a, b, k):
    u, v = ipis(a), ipis(b)
    others = [
        abs(x - y)
        for i, (x, y) in enumerate(zip(u, v, strict=True), 1)
        if i != k and min(x, y) > 0
    ]
    x, y = u[k - 1], v[k - 1]
    contact = abs(x - y) if min(x, y) > 0 else None
    if not others:
        return contact, 0, None, None
    return contact, len(others), median(others), max(others)


def other_matches(a, b, k, j):
    return sum(
        x == y and x > 0 and (i, l) != (k, j)
        for i, x in enumerate(ipis(a), 1)
        for l, y in enumerate(ipis(b), 1)
    )


def rows_and_times(root, hashes):
    path = Path(root) / "retag.csv"
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != hashes["S19A/dswp-2014-2016-retagged-maor-2025.csv"]
    ):
        raise ValueError(path.name)
    times = {}
    tags = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = dict(enumerate(csv.DictReader(stream), 2))
    for i, row in rows.items():
        n = int(row["nClicks"])
        if not 4 <= n <= 41:
            continue
        g = [D(row["ICI" + str(k)] or 0) * 1000000 for k in range(1, n)]
        if min(g) < 20000 or max(g) > 600000:
            continue
        times[i] = tuple(accumulate(g, initial=D(row["TsTo"]) * 1000000))
        tags[row["REC"][:6]].append(i)
    return rows, times, tags


def links(rows, times, ids, a, b, i, j, scale):
    left = {
        c: val
        for c in ids
        if (val := check_offset(times[a], times[c], i, scale * 2000)) is not None
    }
    right = {
        d: val
        for d in ids
        if (val := check_offset(times[b], times[d], j, scale * 2000)) is not None
    }
    return [
        (c, d)
        for c, d in product(left, right)
        if rows[c]["Whale"] != rows[d]["Whale"]
        and rows[c]["REC"] == rows[d]["REC"]
        and abs(left[c][0] - right[d][0]) <= scale * 100000
    ]


def borderline(root, rows, hashes):
    audio = []
    for i, clip in [(39, 1224), (40, 1251)]:
        p = Path(root) / f"{clip}.wav"
        if hashlib.sha256(p.read_bytes()).hexdigest() != hashes["S07/" + p.name]:
            raise ValueError(p.name)
        with wave.open(str(p)) as w:
            if w.getframerate() != 120000 or w.getnchannels() != 2:
                raise ValueError(p.name)
            width = w.getsampwidth() * 2
            audio.append(w.readframes(w.getnframes()))
            delta = w.getnframes() - (D(rows[i]["Duration"]) + 1) * 120000
            print(
                "crop",
                clip,
                "err_frames",
                delta,
                "rounded_gate",
                abs(round(delta)) <= 1,
            )
    approx = round((D(rows[40]["TsTo"]) - D(rows[39]["TsTo"])) * 120000)
    offsets = []
    for lag in range(approx - 600, approx + 601):
        n = min(len(audio[0]) - lag * width, len(audio[1]))
        if (
            n >= 1200 * width
            and memoryview(audio[0])[lag * width : lag * width + n]
            == memoryview(audio[1])[:n]
        ):
            offsets.append(lag)

    def index(i, k):
        return round(sum(D(rows[i][f"ICI{j}"]) for j in range(1, k)) * 120000)

    print(
        "relaxed_alignment",
        offsets,
        "frame_separation",
        [s + index(40, 3) - index(39, 18) for s in offsets],
    )


def main(data, wav):
    hashes = {
        name: h
        for h, name in (
            s.split() for s in (P / "stereo.sha256").read_text().splitlines()
        )
    }
    rows, times, tags = rows_and_times(data, hashes)
    tested = 0
    for line in (P / "views.txt").read_text().splitlines():
        if not re.match(r"^sw\d{3}[abc] sw", line):
            continue
        src, dst, *args = line.split()
        a, b, i, j = map(int, args[:4])
        if a not in tags[src] or b not in tags[src]:
            raise ValueError(line)
        tested += 1
        pairs = links(rows, times, tags[dst], a, b, i, j, 1)
        if not pairs and "candidates=0" in line:
            continue
        if len(pairs) != 1:
            raise ValueError(line)
        c, d = pairs[0]
        if f"link={c},{d} " not in line:
            raise ValueError(line)
        wide = links(rows, times, tags[dst], a, b, i, j, 2)

        def lag(q, r, i=i, j=j):
            return times[r][j - 1] - times[q][i - 1]

        print(
            a,
            b,
            "->",
            c,
            d,
            "double-tolerance matches",
            len(wide),
            "lags_us",
            round(lag(a, b), 4),
            round(lag(c, d), 4),
            "other exact matches",
            other_matches(rows[a], rows[b], i, j),
            other_matches(rows[c], rows[d], i, j),
        )
        for x, y, k in [(a, c, i), (b, d, j)]:
            off, err, worst = check_offset(times[x], times[y], k, 2000)
            print(
                " row",
                x,
                y,
                "index",
                k,
                "clock_us offset err max_other",
                round(off, 4),
                round(err, 4),
                round(worst, 4),
                "delta_IPI_ms n median max",
                *change(rows[x], rows[y], k),
            )
    print("attempts verified", tested)
    borderline(wav, rows, hashes)


if __name__ == "__main__":
    main(*sys.argv[1:])
