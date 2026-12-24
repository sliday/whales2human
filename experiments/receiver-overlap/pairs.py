"""Find complete cross-view matches before inspecting numbered pulse fields."""

import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import median, mean
import sys
import xlrd

HERE = Path(__file__).resolve().parents[1]
PILOT = {
    3236,
    3247,
    3307,
    3309,
    3340,
    3388,
    3418,
    726,
    49,
    141,
    80,
    87,
    215,
    219,
    312,
    355,
    1448,
    1660,
    1662,
    1665,
    1849,
    1861,
    1865,
    1763,
    1797,
    1875,
    1883,
    1913,
    1933,
    2897,
    2947,
    2951,
    3707,
    3720,
    3731,
    3921,
}
T = 10**16
M = T // 1000


def checked(p, h):
    assert sha256(p.read_bytes()).hexdigest() == h, p
    return p


def files(root):
    hashes = {}
    for manifest in ("inputs", "sensor-shape"):
        for line in (HERE / (manifest + ".sha256")).read_text().splitlines():
            h, k = line.split()
            name = Path(k).name
            if name.startswith("sw140") and name.endswith((".flac", ".xls")):
                hashes[name] = h
    paths = {}
    for name, h in hashes.items():
        if name.endswith(".flac") and name not in {
            f"sw140{s}.flac" for s in ["a_Coda_15", "a_Coda_16", "b_Coda_19", "b_Coda_21"]
        }:
            continue
        path = next(
            root / sub / name
            for sub in ("S04", "pair485", "receiver")
            if (root / sub / name).exists()
        )
        paths[name] = checked(path, h)
    return paths


def tags(root):
    data = checked(
        root / "S19A/sw103a.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    )
    lookup = checked(
        root / "join.csv", "abf903380d936b85da7b545c46bcfa2246c1930f82b6f052824e67248e2de011"
    )
    with lookup.open() as f:
        ids = {r["codaNUM"] for r in csv.DictReader(f)}
    with data.open() as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    marks = {}
    groups = defaultdict(set)
    unique = set()
    for i, r in rows.items():
        v = r["Tag"]
        date = r["Date"].replace("מרץ", "03").replace("מאי", "05")
        groups[date].add(v)
        n = int(r["nClicks"])
        times = [int(Decimal(r["TsTo"]) * T)]
        for k in range(1, min(n, 41)):
            gap = int(Decimal(r["ICI" + str(k)]) * T)
            if gap <= 0:
                break
            times.append(times[-1] + gap)
        marks[v, i] = times
        if n == len(times) and 4 <= n <= 40:
            unique.add((v, i))
    links = []
    for date, views in sorted(groups.items()):
        for a, b in combinations(sorted(views), 2):
            seqs = [[k for k in marks if k in unique and k[0] == v] for v in (a, b)]

            def candidates(rev):
                pairs = match(marks, *seqs, 2 * M, rev)
                if len(pairs) < 4:
                    return len(pairs), []
                delta = [marks[y][0] - marks[x][0] for x, y in pairs]
                center = median(delta)
                keep = []
                for (x, y), d in zip(pairs, delta):
                    if abs(d - center) > 1500 * M:
                        continue
                    if any(
                        u != x
                        and max(abs(marks[x][0] - marks[u][0]), abs(marks[y][0] - marks[v][0]))
                        <= 120 * T
                        and abs(e - d) <= 100 * M
                        for (u, v), e in zip(pairs, delta)
                    ):
                        keep.append((x, y))
                return len(pairs), keep

            count, valid = candidates(False)
            links += valid
            print(
                date,
                a,
                b,
                "unique / supported / reverse",
                count,
                len(valid),
                len(candidates(True)[1]),
            )
    print("earlier pilot lines with a link", sorted({k[1] for link in links for k in link} & PILOT))
    clips = Counter(sum(rows[k[1]]["codaNUM2018"] in ids for k in link) for link in links)
    print("index links per pair", clips)
    return marks, links, rows


def match(marks, left, right, tol, reverse=False):
    gaps = {k: [b - a for a, b in zip(marks[k], marks[k][1:])] for k in left + right}
    possible = []
    degree = Counter()
    for i, j in product(left, right):
        u, v = gaps[i], gaps[j]
        if len(u) == len(v) and all(
            abs(x - y) <= tol for x, y in zip(u, v[::-1] if reverse else v)
        ):
            possible.append((i, j))
            degree.update((i, j))
    return [(i, j) for i, j in possible if degree[i] == degree[j] == 1]


def may(root):
    fileset = files(root)
    marks = {}
    for name, p in sorted(fileset.items()):
        if not name.endswith(".xls"):
            continue
        sheet = xlrd.open_workbook(str(p)).sheet_by_index(0)
        for k in range(1, sheet.nrows):
            r = sheet.row_values(k)
            seq = [round(60000 * x) for x in r[4:] if x != ""]
            if len(seq) == r[0] and all(x < y for x, y in zip(seq, seq[1:])):
                marks[p.stem, k + 1] = seq
    links = []
    sides = [
        [k for k in marks if len(marks[k]) >= 4 and k[0].startswith("sw140" + v)] for v in "ab"
    ]
    print("S04 sheets / rows", len(set(k[0] for k in marks)), len(marks))
    for rev in (False, True):
        window = defaultdict(list)
        for i, j in match(marks, *sides, 120, rev):
            window[i[0], j[0]].append((i, j))
        for key, pairs in window.items():
            ds = [marks[j][0] - marks[i][0] for i, j in pairs]
            keep = [
                p
                for k, p in enumerate(pairs)
                if len(ds) >= 4 and abs(ds[k] - median(ds[:k] + ds[k + 1 :])) <= 900
            ]
            print("reverse" if rev else "forward", key, len(pairs), len(keep))
            if not rev:
                links.extend(keep)
    return marks, links


def positions(marks, links, unit):
    view = defaultdict(list)
    for k, seq in marks.items():
        view[k[0]].extend((u, k, j) for j, u in enumerate(seq))
    mate = {(i, j[0]): j for a, b in links for i, j in ((a, b), (b, a))}
    for a, b in links:
        for i, (u, v) in enumerate(zip(marks[a], marks[b])):

            def nearest(x, t):
                return min(
                    ((abs(s - t), k, j) for s, k, j in view[x[0]] if k != x),
                    default=(float("inf"), None, None),
                )

            da, db = nearest(a, u), nearest(b, v)
            c, f, dc, df = (a, b, da, db) if da[0] <= db[0] else (b, a, db, da)
            d, k, j = dc
            label = "neither"
            if d <= 2 * unit:
                label = "shared"
            elif d <= 10 * unit:
                if df[0] < 30 * unit:
                    label = "also close/intermediate"
                elif (k, f[0]) in mate and abs(marks[mate[k, f[0]]][j] - marks[f][i]) >= 30 * unit:
                    label = "matched competitor"
                else:
                    label = "one-sided"
            elif d >= 30 * unit:
                label = "both isolated"
            yield a, b, i, c, f, label, d / unit, df[0] / unit, k, j


def summary(root, out):
    out.mkdir(exist_ok=True, parents=True)
    for group in ("S19A", "S04"):
        if group == "S19A":
            marks, links, rows = tags(root)
            unit = M
        else:
            marks, links = may(root)
            unit = 60
        tally = Counter()
        values = defaultdict(list)
        with (out / (group + "-links.csv")).open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(
                "A rowA B rowB position nearer near_ms far_ms event rival_row rival_position long_near long_far delta_ms".split()
            )
            for a, b, i, c, far, label, d, e, k, j in positions(marks, links, unit):
                tally[label] += 1
                scores = []
                if group == "S19A" and label in (
                    "matched competitor",
                    "one-sided",
                    "both isolated",
                ):
                    x, y = [Decimal(rows[h[1]]["IPI" + str(i + 1)] or 0) for h in (c, far)]
                    if min(x, y) > 0 and 65535 not in (x, y):
                        scores = [int(x > 7), int(y > 7), x - y]
                        values[label].append(scores)
                w.writerow(
                    [
                        *a,
                        *b,
                        i + 1,
                        c[0],
                        round(d, 6),
                        round(e, 6),
                        label,
                        k[1] if k else "",
                        j + 1 if k else "",
                        *scores,
                        *[""] * (3 - len(scores)),
                    ]
                )
        print(group, len(links), sum(tally.values()), tally)
        for lab, seq in values.items():
            print(
                lab,
                "scored",
                len(seq),
                Counter((x, y) for x, y, d in seq),
                "mean ms",
                round(mean(d for x, y, d in seq), 6),
            )


if __name__ == "__main__":
    summary(*map(Path, sys.argv[1:]))
