"""Recount from source rows using fractions and a different enumeration."""
import csv
import hashlib
import sys
from random import Random
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import accumulate
from pathlib import Path
from statistics import mean
from bisect import bisect_left
from math import log

import xlrd


def bootstrap(values):
    # Added after scoring. Resample entire dates, preserving each day's estimate.
    rng = Random(1923)
    x = list(map(float, values))
    samples = sorted(sum(rng.choices(x, k=len(x)))/len(x) for _ in range(100000))
    print("date bootstrap", "%.9f" % samples[2499], "%.9f" % samples[97499])


root = Path(sys.argv[1])
seen = []


def checked(p, h):
    data = p.read_bytes()
    if hashlib.sha256(data).hexdigest() != h:
        raise ValueError(p.name)
    return data


def push(day, place, index, who, at, intervals, label=None):
    v = tuple(round(F(x)*10000000) for x in intervals)
    if len(v) < 2 or len(v) > 9 or min(v) < 1:
        return
    bits = 0
    for j, value in enumerate(v):
        others = sorted(v)
        others.remove(value)
        k = len(others)//2
        middle = others[k]+others[(len(others)-1)//2]
        if 4*value >= 3*middle:
            bits += 1 << j
    seen.append(((day, v), place, index, who, round(F(at)*10000000), bits, label))


raw = checked(root/"S19A/roles.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
csvrows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
counts = Counter(r["Tag"] for r in csvrows if r["Focal"])
selected = {max((k for k in counts if k[:5] == t), key=counts.get) for t in {k[:5] for k in counts}}
assert len(selected) == 14 and "sw133a" in selected
for i, r in enumerate(csvrows, 2):
    key = r["Tag"]
    if key not in selected or not all(r[k] for k in ("REC", "Unit", "guy_coda_type")):
        continue
    w = int(r["Whale"])
    who = w if (w == 1 and r["Focal"] == "1.0") or (w >= 2 and r["Focal"] == "0.0") else 0
    n = int(r["nClicks"])
    if n in range(3, 11):
        push(key, (r["Unit"], r["REC"]), i, who, r["TsTo"],
             [r["ICI%d" % j] or "0" for j in range(1, n)], r["guy_coda_type"])

lines = Path("experiments/inputs.sha256").read_text(encoding="utf-8").splitlines()
rows = [s for s in lines if s.endswith(".xls") and "  S04/" in s]
files = {s.split()[1]: s.split()[0] for s in rows}
digest = hashlib.sha256(b"".join((s+"\n").encode() for s in sorted(rows))).hexdigest()
if len(files) != 27 or digest != "31d2cf60bea1a9126b5db85d24fadb79bc371c70f48be9350a849ca5fc216f8a":
    raise ValueError("Check the S04 workbook list")
for path, digest in sorted(files.items()):
    data = checked(root/path, digest)
    rec = Path(path).stem
    code, number = rec.split("_Coda_")
    if int(number) not in {"sw140b": [11, 12, 13, 14, 25], "sw143a": [1, 2, 3, 4, 5, 6, 7, 9]}.get(code, []):
        continue
    table = xlrd.open_workbook(file_contents=data).sheet_by_index(0)
    assert table.name == "Sheet1"
    for i in range(1, table.nrows):
        n = int(table.cell_value(i, 0))
        if 3 <= n <= 10:
            times = [F(str(t)) for t in table.row_values(i, 4, n+4)]
            push(code, (code, rec), i+1, 2-int(table.cell_value(i, 1)), times[0],
                 [times[k]-times[k-1] for k in range(1, n)])

multiplicity = Counter(row[0] for row in seen)
def index(rows):
    data = defaultdict(lambda: defaultdict(list))
    for token, file, row, role, t, bits, _ in rows:
        d, v = token
        if multiplicity[token] == 1 and role:
            data[d, file, len(v)][role].append((t, sum(v), bits, row))
    return data


data = index(seen)


def check(source="all", reverse=False, width=10, same=False, disjoint=False):
    groups = defaultdict(list)
    for (d, file, count), roles in data.items():
        may = d in ("sw140b", "sw143a")
        if (source == "tags" and may) or (source == "May" and not may) or 1 not in roles:
            continue
        for side in sorted(set(roles)-{1}):
            a, b = (1, side) if reverse else (side, 1)
            line = sorted(roles[b])
            times = [x[0] for x in line]
            for cue in roles[a]:
                t = cue[0]
                j = bisect_left(times, t)
                if j == 0 or j == len(line):
                    continue
                before, after = line[j-1:j+1]
                if max(t-before[0], after[0]-t) > width*10000000:
                    continue
                if times.count(before[0]) != 1 or times.count(after[0]) != 1:
                    continue
                if before[0]+before[1] >= t or t+cue[1] >= after[0]:
                    continue
                if same and len({before[2], cue[2], after[2]}) > 1:
                    continue
                group = (d, file, count, side, cue[2] if same else None)
                groups[group].append((before, cue, after))

    byday = defaultdict(list)
    marks = set()
    for key, cases in groups.items():
        ordered = sorted(cases, key=lambda row: row[1])
        size = len(cases)
        for i, (left, anchor, right) in enumerate(ordered):
            def gain(candidate):
                return abs(log(left[1])-log(candidate[1]))-abs(log(right[1])-log(candidate[1]))
            null = []
            for shift in range(1, size):
                u, c, v = ordered[(i+shift) % size]
                if disjoint and {u, v}.intersection({left, right}):
                    continue
                null.append(gain(c))
            if null:
                byday[key[0]].append((gain(anchor), mean(null)))
                marks.update((key[:2], e[3]) for e in (left, anchor, right))
    total = [r for seq in byday.values() for r in seq]
    days = [(mean(x for x, _ in seq), mean(y for _, y in seq)) for seq in byday.values()]
    effects = [x-y for x, y in days]
    tail = sum(sum(x for i, x in enumerate(effects) if k & (1 << i)) <= 5e-13
               for k in range(1 << len(days)))
    print(source, reverse, width, same, "disjoint", disjoint, len(days), len(total), len(marks),
          sum(x > 0 for x, _ in total), "%.9f" % mean(x for x, _ in days),
          "%.9f" % mean(y for _, y in days), "%.9f" % mean(effects), tail, 2**len(effects))
    if not (reverse or same or disjoint) and source == "all" and width == 10:
        bootstrap(mean(x-y for x, y in byday[d]) for d in sorted(byday))
        for d, seq in sorted(byday.items()):
            print("date", d, len(seq), "%.9f" % mean(x-y for x, y in seq))
        # Post hoc diagnostic for repeatedly used endpoints.
        print("different from all-shifts mean", sum(abs(x-y) > 1e-12 for x, y in total))


check()
check("tags")
check("May")
check("tags", reverse=True)
check(width=5)
check(same=True)
# Post hoc sensitivity excluding any control sharing a B endpoint with its target.
check(disjoint=True)


# Added after scoring following the shared-click concern in #1923. Keep the
# historical rows without timestamps out of this screen. Match within excerpt.
def no_coincidences(rows):
    groups = defaultdict(lambda: ([], []))
    for (tag, gaps), file, row, who, start, bits, label in rows:
        if tag.startswith("sw") and who and multiplicity[tag, gaps] == 1:
            marks = list(accumulate(gaps, initial=start))
            groups[tag, file][int(who == 1)].append((row, marks))
    remove = set()
    pairs = 0
    for (tag, file), (others, focal) in groups.items():
        for i, a in focal:
            for j, b in others:
                if a[-1]+100000 < b[0] or b[-1]+100000 < a[0]:
                    continue
                if sum(any(abs(x-y) <= 100000 for y in b) for x in a) >= 2:
                    pairs += 1
                    remove.update(((tag, file, i), (tag, file, j)))
    print("post hoc overlapping marks", pairs, "dropped calls", len(remove))
    return [r for r in rows if (r[0][0], r[1], r[2]) not in remove]


data = index(no_coincidences(seen))
check()
