"""Recount using exact fractions, indexed role occurrences and explicit rotations."""
import csv
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

import xlrd

root = Path(sys.argv[1])
records = defaultdict(dict)
for file, pin, pick in (
    ("S01/sperm-whale-dialogues.csv",
     "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
     "sw091a sw091b sw097a sw100a sw100b sw115b sw133a sw133b sw134a"),
    ("S19A/roles.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
     "sw103a")
):
    data = (root/file).read_bytes()
    assert sha256(data).hexdigest() == pin
    for row, record in enumerate(csv.DictReader(data.decode("utf-8-sig").splitlines()), 2):
        name = record["REC"]
        if name[:6] not in pick.split():
            continue
        start = F(record["TsTo"])
        marks = [start]
        if int(record["nClicks"]) >= 3:
            for k in ("ICI1", "ICI2"):
                try:
                    marks.append(marks[-1]+F(record[k]))
                except ValueError:
                    break
        records[name[:6], name][row] = (int(record["Whale"] or 0), marks)

manifest = Path("experiments/inputs.sha256").read_bytes()
assert sha256(manifest).hexdigest() == "1ecde7c4472add1346e79068863b1a4c961bf191d8286b2cd1065d9872b94404"
for entry in manifest.decode().splitlines():
    if "S04/" not in entry or not entry.endswith(".xls"):
        continue
    digest, path = entry.split()
    name = Path(path).stem
    if name.startswith("sw140b_") and int(name.split("_")[-1]) in [7, 8, 28, 30, 31, 33, 36, 38]:
        continue
    data = (root/path).read_bytes()
    assert sha256(data).hexdigest() == digest
    sheet = xlrd.open_workbook(file_contents=data).sheet_by_index(0)
    assert sheet.name == "Sheet1"
    for i in range(1, sheet.nrows):
        who = {1: 1, 0: 2, "": 0}[sheet.cell_value(i, 1)]
        times = [F(str(v)) for v in sheet.row_values(i, 4) if v != ""]
        assert sheet.cell_value(i, 0) == len(times)
        records[name[:5], name][i+1] = (who, times[:3])


def audit(group, focal):
    ids = sorted(group, key=lambda k: group[k][1][0])
    times = [group[k][1][0] for k in ids]
    seq = [group[k][0] for k in ids]
    ends, scores, by_role = {}, {}, defaultdict(list)
    for j, label in enumerate(seq):
        by_role[label].append(j)
        arr = group[ids[j]][1]
        if times.count(times[j]) != 1 or len(arr) != 3 or not arr[0] < arr[1] < arr[2]:
            continue
        left, mid, right = arr
        ends[j] = right
        scores[j] = abs(2*mid-right-left)/(right-left)
    for b, at in by_role.items():
        if b < 1 or (focal and b != 1):
            continue
        for pos, (j, k) in enumerate(zip(at, at[1:])):
            a = k+1
            if k != j+1 or a not in ends or seq[a] <= 0 or seq[a] == b:
                continue
            if j not in ends or k not in ends:
                continue
            if not (ends[j] < times[k] <= times[j]+10 and ends[k] < times[a] <= times[k]+10):
                continue
            if bisect_right(times, ends[a]) != a+1:
                continue
            if pos+2 >= len(at) or times[at[pos+2]] > ends[a]+5 or at[pos+2] not in scores:
                yield None
                continue
            t = at[pos+2]
            yield (tuple(ids[z] for z in (j, k, a, t)), [scores[z] for z in (j, k, a, t)])


def calculate(tag, disputed=False, binary=False):
    issued = 0
    sample = []
    for (day, rec), g in sorted(records.items()):
        if day != tag or not disputed and rec in {"sw140b_Coda_27", "sw143a_Coda_8"}:
            continue
        for result in audit(g, len(tag) == 5 and not binary):
            issued += 1
            if result:
                lines, values = result
                sample.append(values)
                if "--cases" in sys.argv:
                    print("case", tag, rec, int(disputed), int(binary), *lines)
    n = len(sample)
    losses = []
    for i, (x, y, z, t) in enumerate(sample):
        h = abs(x+y-2*t)/2
        u = abs(3*x+3*y+2*z-8*t)/8
        r = abs(3*x+5*y-8*t)/8
        shifted = mean(abs(3*x+3*y+2*sample[(i+offset) % n][2]-8*t)/8 for offset in range(n))
        losses.append([h, u, r, shifted])
    daily = list(map(mean, zip(*losses)))
    print(tag, "issued", issued, "scored", n, *[f"{float(v):.8f}" for v in daily])
    return daily


def compare(label, groups):
    keep = [g for g in groups if g]
    if not keep:
        return
    h, u, r, shift = [mean(c) for c in zip(*keep)]
    print(label, "H U R shifted gainH% gainR%",
          *[f"{float(x):.8f}" for x in (h, u, r, shift, 100-100*u/h, 100-100*u/r)])


s01 = {tag: calculate(tag) for tag in sorted({t for t, _ in records if len(t) == 6})}
primary = [s01[t] for t in "sw091b sw097a sw100b sw115b sw133b sw134a".split()]
compare("primary", primary)
compare("plus-S19A", primary+[s01["sw103a"]])
for i, group in enumerate(primary):
    if group:
        compare(f"omit {i+1}", primary[:i]+primary[i+1:])
for d, b in ((False, False), (True, False), (False, True)):
    compare(f"May disputed={d} binary={b}", [calculate(t, d, b) for t in ("sw140", "sw143")])
