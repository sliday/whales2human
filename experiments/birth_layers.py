"""Reproduce the S05 CSV and test W01 inter-annotation gaps on synthetic layers."""
import argparse
import csv
import hashlib
import io
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from statistics import median

from .check_inputs import manifest
from .closing import CSV_FILES, opening

S = 10**9
WORKBOOK = "b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625"


def read(path):
    if path.suffix.lower() == ".xlsx":
        import openpyxl
        if hashlib.sha256(path.read_bytes()).hexdigest() != WORKBOOK:
            raise ValueError("Unexpected supplement")
        book = openpyxl.load_workbook(path, read_only=True, data_only=True)
        try:
            stream = io.StringIO(newline="")
            csv.writer(stream).writerows(book.active.iter_rows(min_row=2, values_only=True))
            data = stream.getvalue().encode()
        finally:
            book.close()
    else:
        data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != manifest()[CSV_FILES["birth"]]:
        raise ValueError("Bytes differ from the S05 CSV")
    return data


@dataclass(frozen=True)
class Row:
    number: int
    segment: str
    label: int
    start: int
    end: int
    clicks: int
    kind: str


def classify(gaps, launch):
    g = [x / S for x in gaps]
    if opening(g) is None:
        return "ordinary"
    if launch:
        if max(g[:2]) > .23 + 1e-10:
            return "ordinary"
        g = [round(x, 7) for x in g]
        if opening(g) is None:
            return "ordinary"
    k = next((i + 1 for i in range(7, len(g)) if g[i] >= .1), None)
    if k is None:
        return "abstain"
    return "hit" if len(g) - k <= 2 else "miss"


def parse(data):
    segments = defaultdict(list)
    differences = []
    for i, r in enumerate(csv.DictReader(io.StringIO(data.decode())), 2):
        gaps = [round(Decimal(r[f"ICI{j}"]) * S) for j in range(1, 40)]
        while gaps and not gaps[-1]:
            gaps.pop()
        start = round(Decimal(r["TfS"]) * S)
        kind = classify(gaps, True)
        if kind != classify(gaps, False):
            differences.append(i)
        segments[r["Recording"]].append(Row(i, r["Recording"], int(r["SegmentWhale"]),
                                            start, start + sum(gaps), 1 + len(gaps), kind))
    counts = Counter(r.kind for group in segments.values() for r in group)
    print("launch", counts, "raw changes", differences)
    if (counts["hit"], counts["miss"]) != (79, 5) or differences:
        raise ValueError("Investigate extraction before comparing lags")
    return {seg: sorted(rows, key=lambda r: (r.start, r.number)) for seg, rows in segments.items()}


def label(rows, policy):
    ends = {}
    for r in rows:
        if policy == "recorded":
            k = r.label
        elif policy in ("highest", "strict"):
            # Follow-up to #159. Lower gaps in the numbering remain unused.
            minimum = r.start + (policy == "strict")
            k = 1 + max((j for j, t in ends.items() if t >= minimum), default=0)
        else:
            free = [j for j in ends if ends[j] <= r.start]
            if not free:
                k = len(ends) + 1
            elif policy == "first":
                k = min(free)
            else:
                k = min(free, key=lambda j: (-ends[j], j))
        ends[k] = r.end
        yield r, k


def assign(segments, policy):
    following, switch, labels = {}, {}, {}
    for rows in segments.values():
        last = {}
        labels.update(label(rows, policy))
        for r in rows:
            k = labels[r]
            if k in last:
                following[last[k]] = r
            last[k] = r
            if r.kind == "hit":
                j = bisect_right(rows, r.end, key=lambda row: row.start)
                if j < len(rows):
                    switch[r] = labels[rows[j]] != k
    return following, switch, labels


def describe(sample):
    return (len(sample), *(sum(t < ms * 10**6 for t in sample) for ms in (300, 600, 1000)),
            round(median(sample) / S, 6) if sample else None)


def score(segments, policy):
    following, switch, labels = assign(segments, policy)
    lag = {r: q.start - r.end for r, q in following.items() if q.start > r.end}
    hits = [r for r in labels if r.kind == "hit"]
    controls = [r for r in labels if r.kind in ("ordinary", "abstain") and r.clicks >= 3]
    base = defaultdict(list)
    for r in controls:
        if r in lag:
            base[r.segment, labels[r]].append(lag[r])
    ratios = {r: lag[r] / median(base[r.segment, labels[r]]) for r in hits
              if r in lag and base[r.segment, labels[r]]}
    print("\n", policy, "same labels", sum(labels[r] == r.label for r in labels), "/", len(labels))
    print("switches", sum(switch.values()), "/", len(switch))
    for name, group in (("all", labels), ("hit", hits), ("comparison", controls)):
        valid = [r for r in group if r in lag]
        print(name, "rows", len(group), "last", sum(r not in following for r in group),
              "nonpositive", sum(r in following and r not in lag for r in group),
              "to hit", sum(following[r].kind == "hit" for r in valid),
              "lags", describe([lag[r] for r in valid]))
    print("scored", len(ratios), "median ratio", median(ratios.values()))
    for key in ("segment", "layer"):
        def group(r):
            return r.segment if key == "segment" else labels[r]

        for value in sorted(set(map(group, labels))):
            selected = [ratios[r] for r in ratios if group(r) == value]
            omitted = [ratios[r] for r in ratios if group(r) != value]
            print(value, *(describe([lag[r] for r in rows if r in lag and group(r) == value])
                            for rows in (hits, controls)),
                  "ratio", round(median(selected), 5) if selected else None,
                  "without", round(median(omitted), 5) if omitted else None)
    return {r: following[r] for r in hits if r in lag}, switch, ratios


def compare(original, rival):
    old, switches, ratios = original
    new, changed, other = rival
    common = set(ratios) & set(other)
    print("common scores", len(common), "same successors", sum(old[r] == new.get(r) for r in old),
          "/", len(old), "same hit follow-up status", 79 - len(set(old) ^ set(new)),
          "same switch", sum(switches[r] == changed[r] for r in switches), "/", len(switches))
    print("changed successors (CSV row, recorded, synthetic, zero if censored)")
    for r in sorted(set(old) | set(new), key=lambda x: x.number):
        if old.get(r) != new.get(r):
            print(r.number, old[r].number if r in old else 0, new[r].number if r in new else 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="S05 supplementary workbook or original CSV")
    parser.add_argument("--export", type=Path, help="optional new external CSV path")
    args = parser.parse_args()
    data = read(args.source)
    print("CSV SHA-256", hashlib.sha256(data).hexdigest())
    if args.export:
        with args.export.open("xb") as out:
            out.write(data)
    segments = parse(data)
    original = score(segments, "recorded")
    for policy in ("first", "recent", "highest", "strict"):
        compare(original, score(segments, policy))
