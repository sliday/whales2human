"""Later-date test of #1887. From repository root pass the external data root."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean
import sys

import xlrd


def verified(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected bytes in {path.name}")
    return path


def prefix(t, x, y):
    if not all(v.is_finite() and v > 0 for v in (x, y)):
        return None
    return t+x+y, abs(x-y)/(x+y)


def load(root):
    streams = defaultdict(list)
    for name, digest, tags in [
        ("S01/sperm-whale-dialogues.csv",
         "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
         "sw091a sw091b sw097a sw100a sw100b sw115b sw133a sw133b sw134a"),
        ("S19A/roles.csv",
         "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
         "sw103a")
    ]:
        with verified(root/name, digest).open(encoding="utf-8-sig", newline="") as f:
            for line, r in enumerate(csv.DictReader(f), 2):
                tag = r.get("Tag", r["REC"][:6])
                if tag not in tags.split():
                    continue
                t = D(r["TsTo"])
                role = int(r["Whale"]) if r["Whale"].isdigit() else 0
                feature = None
                if int(r["nClicks"]) >= 3:
                    feature = prefix(t, D(r["ICI1"] or "NaN"), D(r["ICI2"] or "NaN"))
                streams[tag, r["REC"]].append((t, line, role, feature))
    manifest = verified(Path("experiments/inputs.sha256"),
                        "1ecde7c4472add1346e79068863b1a4c961bf191d8286b2cd1065d9872b94404")
    books = [s.split() for s in manifest.read_text().splitlines() if s.endswith(".xls")
             and "S04/" in s]
    assert len(books) == 27
    for digest, name in books:
        label = Path(name).stem
        if label in {"sw140b_Coda_"+str(i) for i in (7, 8, 28, 30, 31, 33, 36, 38)}:
            continue
        book = xlrd.open_workbook(str(verified(root/name, digest)))
        sheet = book.sheet_by_name("Sheet1")
        for j in range(1, sheet.nrows):
            n, focal, _, _, *cells = sheet.row_values(j)
            marks = [D(str(v)) for v in cells if v != ""]
            assert len(marks) == n and n > 0
            role = {1: 1, 0: 2, "": 0}[focal]
            feature = None
            if n >= 3:
                a, b, c = marks[:3]
                feature = prefix(a, b-a, c-b)
            streams[label[:5], label].append((marks[0], j+1, role, feature))
    return streams


def scan(rows, focal_only, totals):
    rows = sorted(rows)
    freq = Counter(r[0] for r in rows)
    totals["rows"] += len(rows)
    for i in range(2, len(rows)):
        first, second, cue = triple = rows[i-2:i+1]
        b = second[2]
        if not b or first[2] != b or not cue[2] or cue[2] == b or (focal_only and b != 1):
            continue
        if any(freq[t] != 1 or feat is None for t, _, _, feat in triple):
            continue
        if any(y[0]-x[0] > 10 or x[3][0] >= y[0] for x, y in zip(triple, triple[1:])):
            continue
        issue, u = cue[3]
        if i+1 < len(rows) and rows[i+1][0] <= issue:
            continue
        totals["issued"] += 1
        target = next((r for r in rows[i+1:] if r[2] == b), None)
        if target is None or target[0] > issue+5:
            totals["outside"] += 1
            continue
        if freq[target[0]] > 1 or target[3] is None:
            totals["invalid"] += 1
            continue
        h = (first[3][1]+second[3][1])/2
        yield (h, u, second[3][1], target[3][1], tuple(r[1] for r in (*triple, target)))


def date_score(cases, totals):
    losses = []
    for h, u, recent, target, _ in cases:
        a, b, c = [abs(p-target) for p in (h, (3*h+u)/4, (3*h+recent)/4)]
        rot = mean(abs((3*h+other[1])/4-target) for other in cases)
        losses.append((a, b, c, rot))
        totals["loseH"] += int(b > a)
        totals["loseR"] += int(b > c)
    return [float(mean(col)) for col in zip(*losses)]


def fmt(seq):
    return " ".join(f"{x:.8f}" for x in seq)


def report(label, days):
    s = sum((a for a, _ in days), Counter())
    valid = [v for _, v in days if v]
    print(label, *(f"{k}={s[k]}" for k in
                   "rows issued outside invalid loseH loseR".split()),
          "returns", s["issued"]-s["outside"]-s["invalid"], "dates", len(valid))
    if not valid:
        return

    def stats(v):
        h, u, r, rotation = map(mean, zip(*v))
        return [h, u, r, rotation, 100*(1-u/h), 100*(1-u/r), rotation-u]

    print(" H U R shifted gainH% gainR% shifted-U", fmt(stats(valid)))
    if len(valid) > 1:
        dropped = [stats(valid[:i]+valid[i+1:])[4:] for i in range(len(valid))]
        print(" drop-one ranges", *(fmt([min(col), max(col)]) for col in zip(*dropped)))


def main():
    streams = load(Path(sys.argv[1]))

    def score(tag, disputed=False, binary=False):
        totals, cases = Counter(), []
        for (key, rec), rows in sorted(streams.items()):
            if tag != key or (not disputed and rec in ("sw140b_Coda_27", "sw143a_Coda_8")):
                continue
            part = list(scan(rows, tag in ("sw140", "sw143") and not binary, totals))
            if "--cases" in sys.argv:
                for *_, lines in part:
                    print("case", tag, rec, int(disputed), int(binary), *lines)
            cases.extend(part)
        losses = date_score(cases, totals)
        print("date", tag, "rows issued scored H U R shifted", totals["rows"],
              totals["issued"], len(cases), fmt(losses))
        return totals, losses

    data = {tag: score(tag) for tag in sorted({k for k, rec in streams if len(k) == 6})}
    main_days = [data[tag] for tag in "sw091b sw097a sw100b sw115b sw133b sw134a".split()]
    report("primary", main_days)
    for a, b, c in product("ab", repeat=3):
        days = [data[t] for t in ("sw091"+a, "sw097a", "sw100"+b, "sw115b", "sw133"+c, "sw134a")]
        report("views-"+a+b+c, days)
    report("omit-April-1", main_days[1:])
    blocks = []
    for group in (main_days[1:3], main_days[3:4], main_days[4:6]):
        v = [x for _, x in group if x]
        blocks.append((sum((s for s, _ in group), Counter()), list(map(mean, zip(*v)))))
    report("grouped-after-April-1 (units are blocks)", blocks)
    report("S19A", [data["sw103a"]])
    report("plus-S19A", main_days+[data["sw103a"]])
    for disputed, binary in ((False, False), (True, False), (False, True)):
        report(f"S04 disputed={disputed} binary={binary}",
               [score(tag, disputed, binary) for tag in ("sw140", "sw143")])


if __name__ == "__main__":
    main()
