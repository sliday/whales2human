"""Separate rational-time reconstruction. No imports from the primary scorer."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import xlrd

HERE = Path(__file__).resolve().parents[1]


def digest(p, expected):
    if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
        raise ValueError(p.name)


def parsed(x):
    try:
        return Fraction(str(x))
    except ValueError:
        return None


def raw_rows(folder):
    rows = {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        if "S04/" not in line:
            continue
        sha, ref = line.split()
        path = folder / Path(ref).name
        digest(path, sha)
        table = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for j in range(1, table.nrows):
            cells = [z.value for z in table.row(j)]
            t = tuple(parsed(v) for v in cells[4:] if v != "")
            if not (2 <= len(t) <= 40 and parsed(cells[0]) == len(t) and None not in t
                    and tuple(sorted(set(t))) == t):
                print("invalid May count or times", path.stem, j+1, len(t))
                continue
            rows[path.stem, j+1] = parsed(cells[1]), t
    assert len({f for f, _ in rows}) == 27
    dup = set()
    for a, b in combinations(sorted(rows), 2):
        if a[0][:5] != b[0][:5] or a[0][:6] == b[0][:6]:
            continue
        u, v = rows[a][1], rows[b][1]
        if len(u) == len(v) and all(abs((u[k]-v[k])-(u[k-1]-v[k-1])) < Fraction(1, 500)
                                   for k in range(1, len(u))):
            dup.add(b)
    print("cross-tag pairs removed", len(dup))
    return rows, dup


def split_export(rows, bad):
    ret = Counter()
    for file, listing in sorted(rows.items()):
        ordered = sorted(listing, key=lambda k: listing[k][0])
        breaks = [0]+[i for i in range(1, len(ordered))
                      if listing[ordered[i]][0]-listing[ordered[i-1]][0] > 10]+[len(ordered)]
        for left, right in zip(breaks, breaks[1:]):
            group = ordered[left:right]
            n = len(group)
            if n < 3 or set(group) & bad:
                continue
            tags = {key: listing[key][1] for key in group}
            if len(set(tags.values())) != 2 or len({listing[key][0] for key in group}) < n:
                continue
            ret["blocks"] += 1
            ret["steps"] += n-1
            for k, seq in (("clock", group), ("row", sorted(group))):
                ret[k] += sum(tags[seq[i]] != tags[seq[i-1]] for i in range(1, n))
            edges = {tuple(sorted(e)) for e in zip(group, group[1:])}
            other = sorted(group)
            shared = edges.intersection(zip(other, other[1:]))
            ret["shared"] += len(shared)
            ret["changes among shared"] += sum(tags[a] != tags[b] for a, b in shared)
    print("blocks, steps, switches", ret)
    return ret


def main():
    raw, dup = raw_rows(Path(sys.argv[1]))
    delta = []
    for day, expected in [("sw140", (14, 267, 185, 182)), ("sw143", (9, 122, 87, 78))]:
        files = defaultdict(dict)
        for (file, key), (flag, t) in raw.items():
            if file.startswith(day) and (file, key) not in dup and flag in (0, 1):
                files[file][key] = (t[0], flag)
        report = split_export(files, set())
        assert tuple(report[k] for k in ("blocks", "steps", "clock", "row")) == expected
        delta.append(Fraction(report["clock"]-report["row"], report["steps"]))
    print("May percentage points", 100*float(sum(delta)/len(delta)))
    path = Path(sys.argv[2])
    digest(path, "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7")
    files = defaultdict(dict)
    exact, ns = defaultdict(set), defaultdict(set)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            f = row["Recording"]
            t = Fraction(row["TfS"])
            layer = int(row["SegmentWhale"])
            assert layer > 0
            files[f][i] = (t, layer)
            rounded = round(t*10**9)
            for j in range(40):
                if j:
                    dt = parsed(row["ICI"+str(j)]) or Fraction(0)
                    t += dt
                    rounded += round(dt*10**9)
                exact[f, t].add(i)
                ns[f, rounded].add(i)
    assert len(files) == 17
    # Added after scoring to compare the nanosecond convention of #183.
    for rule in ({}, exact, ns):
        excluded = {v for group in rule.values() if len(group) > 1 for v in group}
        print("exclude shared rows", len(excluded))
        report = split_export(files, excluded)
        assert report["clock"] == report["row"]


if __name__ == "__main__":
    main()
