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
from itertools import combinations
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from datetime import date, timedelta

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

source = root/"S82R/Results.xlsx"
checked(source, "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29")
with ZipFile(source) as book:
    lookup = ["".join(p.itertext()) for p in ET.fromstring(book.read("xl/sharedStrings.xml"))]
    for _, el in ET.iterparse(book.open("xl/worksheets/sheet1.xml")):
        if not el.tag.endswith("}row"):
            continue
        index = int(el.attrib["r"])
        r = {}
        for cell in el:
            c = "".join(ch for ch in cell.attrib["r"] if ch.isalpha())
            s = cell.findtext("{*}v")
            if s:
                r[c] = lookup[int(s)] if cell.get("t") == "s" else s
        el.clear()
        if index == 1:
            col = {v: k for k, v in r.items()}
            continue
        key = F(r.get(col["codaNUM2018"], "0"))
        if key.denominator != 1 or not 1 <= key <= 4930:
            continue
        ident = r.get(col["IDN"], "")
        day = (date(1899, 12, 30)+timedelta(days=int(r[col["Date"]]))).isoformat()
        assert "2005" <= day < "2013"
        n = int(r[col["nClicks"]])
        file = r[col["Unit"]], r[col["REC"]]
        if all(file) and 3 <= n <= 10:
            push(day, file, index, int(ident) if ident.isdigit() else 0, 0,
                 [r.get(col["ICI%d" % j], "0") for j in range(1, n)])

multiplicity = Counter(row[0] for row in seen)


def tally(mode, guard=False, average=False):
    index = defaultdict(lambda: defaultdict(list))
    for token, (unit, rec), _, w, _, bits, label in seen:
        d, gaps = token
        if multiplicity[token] > 1 or not w or (mode == "parent" and (not label or d == "sw133a")):
            continue
        role = min(w, 2) if d.startswith("sw") else w
        rhythm = len(gaps)+1, {"relative": bits, "count": 0, "parent": label}[mode]
        index[d, unit, role, rhythm][rec].append(sum(gaps))

    changes = defaultdict(list)
    for (d, unit, w, label), files in index.items():
        def center(s):
            n = len(s)
            if average:
                return F(sum(s), n)
            return F(s[(n-1)//2]+s[n//2], 2)
        for a, b in combinations(sorted(files), 2):
            diff = center(sorted(files[a]))-center(sorted(files[b]))
            changes[d, unit, a, b].append((w, label, diff))

    byday = defaultdict(list)
    every, once = [], []
    for (d, unit, a, b), batch in changes.items():
        result = []
        for (x, u, lhs), (y, v, rhs) in combinations(batch, 2):
            if x == y or u == v or (guard and u[0] == v[0]):
                continue
            sign = lhs*rhs
            score = F(1, 2) if sign == 0 else F(sign > 0)
            result.append(score)
        if result:
            byday[d].append(mean(result))
            once.extend(result)
            every.extend(result if d.startswith("sw") else result*2)
    pairs = [p for v in byday.values() for p in v]
    print(mode, int(guard), int(average), len(byday), len(pairs), len(every), sum(every),
          *("%.9f" % x for x in (mean(map(mean, byday.values())), mean(pairs), mean(every))))
    if mode == "relative" and not average:
        # Influence diagnostics added after the scoring run.
        bootstrap(mean(byday[d]) for d in sorted(byday))
        matched_control(changes, guard)
        multi = [mean(s) for s in byday.values() if len(s) >= 2]
        print("multiple pairs", len(multi), float(mean(multi)), "one orientation", len(once), float(mean(once)))
        for d, v in sorted(byday.items()):
            print("date", d, len(v), "%.9f" % mean(v))


def matched_control(changes, guard):
    # Post hoc. On the same files, can role X alone reproduce the ordering?
    results = defaultdict(list)
    def score(ab):
        return F(1, 2) if ab == 0 else F(ab > 0)
    for (d, unit, a, b), entries in changes.items():
        diff = {(w, u): p for w, u, p in entries}
        both, own = [], []
        for x, u, p in entries:
            if d.startswith("sw") and x != 1:
                continue
            for y, v, q in entries:
                if x == y or u == v or (guard and u[0] == v[0]) or (x, v) not in diff:
                    continue
                both.append(score(p*q))
                own.append(score(p*diff[x, v]))
        if both:
            results[d].append((mean(both), mean(own), len(both)))
    daily = []
    for d, triples in sorted(results.items()):
        daily.append([mean(row[i] for row in triples) for i in (0, 1)])
        print("matched day", d, len(triples), sum(row[2] for row in triples), *map(float, daily[-1]))
    print("matched", len(daily), sum(map(len, results.values())),
          sum(row[2] for batch in results.values() for row in batch),
          *[float(mean(col)) for col in zip(*daily)])
    bootstrap(x-y for x, y in daily)


for average in (False, True):
    for guard in (False, True):
        tally("relative", guard, average)
tally("count")
tally("parent")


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


seen = no_coincidences(seen)
tally("relative")
