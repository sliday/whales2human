"""Annotated cuts in the recorded May release. All clocks stay local."""
import csv
import hashlib
import statistics
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

import xlrd

ROOT = Path(__file__).resolve().parents[1]


def number(z):
    try:
        v = Decimal(str(z).strip())
        return v if v.is_finite() else None
    except InvalidOperation:
        return None


def integer(z):
    v = number(z)
    return int(v) if v is not None and v == int(v) else None


def manifest(name):
    return {Path(f).name: sha for sha, f in map(str.split, (ROOT/name).read_text().splitlines())
            if f.startswith(("S04/", "S05/"))}


def verify(path, hashes):
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[path.name]:
        raise ValueError(path.name)


def may(folder):
    hashes = manifest("inputs.sha256")
    files = sorted(name for name in hashes if name.endswith(".xls"))
    assert len(files) == 27
    data = defaultdict(dict)
    earlier = defaultdict(list)
    duplicates = set()
    counts = Counter()
    for f in files:
        path = folder / f
        verify(path, hashes)
        stem = path.stem
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for index in range(1, sheet.nrows):
            cells = sheet.row_values(index)
            n, role = integer(cells[0]), integer(cells[1])
            times = [number(x) for x in cells[4:] if x != ""]
            counts["rows"] += 1
            if n != len(times) or not 2 <= n <= 40 or None in times:
                counts["structure"] += 1
                continue
            gaps = tuple(b-a for a, b in zip(times, times[1:]))
            if min(gaps) <= 0:
                counts["structure"] += 1
                continue
            prev = earlier[stem[:5], n]
            if any(tag != stem[:6] and max(abs(x-y) for x, y in zip(gaps, other)) < Decimal(".002")
                   for tag, other in prev):
                duplicates.add((stem, index+1))
            prev.append((stem[:6], gaps))
            data[stem][index+1] = (role, times)
            counts["unlabeled"] += role not in (0, 1)
    print("S04", counts, "later copies", sorted(duplicates))
    return data, duplicates


def load_tags(root):
    data, duplicates = may(root)
    for stem, rows in sorted(data.items()):
        day = "2018-05-20" if stem.startswith("sw140") else "2018-05-23"
        keep = [(ts[0], row, role, None) for row, (role, ts) in rows.items()
                if (stem, row) not in duplicates and role in (0, 1)]
        yield day, stem, keep, set()


def load_birth(path):
    expected = manifest("inputs.sha256")["Haifa_annotations.csv"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("S05 hash")
    rows, owners = defaultdict(list), defaultdict(list)
    lost = keys_zero = 0
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            rec, t, role = r["Recording"], number(r["TfS"]), integer(r["SegmentWhale"])
            if t is None or role is None or role <= 0:
                lost += 1
                continue
            rows[rec].append((t, i, role, integer(r["Coda"])))
            keys_zero += integer(r["Coda"]) == 0
            stamps = {t}
            for j in range(1, 40):
                t += number(r[f"ICI{j}"]) or Decimal(0)
                stamps.add(t)
            for stamp in stamps:
                owners[rec, stamp].append(i)
    conflict = {n for group in owners.values() if len(group) > 1 for n in group}
    print("S05 invalid", lost, "zero Coda", keys_zero, "shared-mark rows", len(conflict))
    for rec in sorted(rows):
        yield "2023-07-08", rec, rows[rec], conflict


def changes(rows):
    return {frozenset((a[1], b[1])): int(a[2] != b[2]) for a, b in zip(rows, rows[1:])}


def blocks(rows):
    active = []
    for r in sorted(rows):
        if active and r[0]-active[-1][0] > 10:
            yield active
            active = []
        active.append(r)
    if active:
        yield active


def summarize(day, scores, recs):
    print(day, scores)
    if not scores["steps"]:
        return
    rate = lambda s: (s["clock"]-s["row"])/s["steps"]
    vals = [rate(scores-rec) for rec in recs if scores["steps"] > rec["steps"]]
    print("rates", {k: scores[k]/scores["steps"] for k in ("clock", "row", "group", "uniform")})
    print("deficit", rate(scores), "omit one file", (min(vals), max(vals)) if vals else None)
    return rate(scores)


def score(files, drop_shared=False):
    totals, parts = defaultdict(Counter), defaultdict(list)
    for day, stem, rows, bad in files:
        c = Counter(eligible=len(rows))
        for group in blocks(rows):
            n = len(group)
            c["blocks"] += 1
            if len({r[0] for r in group}) < n:
                c["tied_rows"] += n
                continue
            labels = Counter(r[2] for r in group)
            if len(labels) != 2 or n < 3:
                c["other_rows"] += n
                continue
            if drop_shared and any(r[1] in bad for r in group):
                c["shared_rows_excluded"] += n
                continue
            a, b = labels.values()
            by_row = sorted(group, key=lambda r: r[1])
            time, order = changes(group), changes(by_row)
            common = time.keys() & order.keys()
            keys = {r[3] for r in group if r[3] is not None and r[3] > 0}
            c.update(dict(kept=1, steps=n-1, clock=sum(time.values()), row=sum(order.values()),
                          group=1, uniform=2*a*b/n, shared_neighbors=len(common),
                          shared_changes=sum(time[x] for x in common), mixed_runs=int(sum(order.values()) >= 2),
                          key_available=int(len(keys) == n), displaced=int(by_row != group),
                          lost=int(sum(time.values()) > sum(order.values())),
                          gained=int(sum(time.values()) < sum(order.values()))))
            if "--cases" in sys.argv:
                print("block", stem, group[0][1], n, sum(time.values()), sum(order.values()))
        print(stem, c["eligible"], c["kept"], c["steps"], c["clock"], c["row"])
        totals[day].update(c)
        parts[day].append(c)
    gain = [summarize(day, records, parts[day]) for day, records in sorted(totals.items())]
    vals = [x for x in gain if x is not None]
    if vals:
        print("equal dates", statistics.mean(vals), "deletions",
              [statistics.mean(vals[:i]+vals[i+1:]) for i in range(len(vals))] if len(vals) > 1 else [])


if __name__ == "__main__":
    score(load_tags(Path(sys.argv[1])))
    birth = list(load_birth(Path(sys.argv[2])))
    score(birth)
    print("excluding whole blocks with shared marks")
    score(birth, True)
