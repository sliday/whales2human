"""T01. Search for marks on a companion recorder in the minute before exit."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path
from statistics import median

# Exclusive sample limits on the 10 Hz S06 files, after the W02 release cuts.
# The first valid trailing pressure median is at sample 4.
STOP = {"sw061b": 268000, "sw078a": 355700, "sw078b": 189300, "sw078c": 438062,
        "sw085a": 342300, "sw090a": 397958, "sw090b": 324550, "sw106a": 306250,
        "sw106b": 321450, "sw114b": 233600, "sw119a": 334400, "sw119b": 315900}


def load(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check file version: {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def calls(root, name, hashes):
    records = defaultdict(list)
    for i, row in enumerate(load(root / name, hashes[name]), 2):
        tag = row["REC"][:6]
        if tag in STOP:
            gaps = tuple(Decimal(row[f"ICI{k}"]) for k in range(1, 5))
            valid = int(row["nClicks"]) >= 5 and min(gaps) > 0
            records[tag].append((i, Decimal(row["TsTo"]), gaps if valid else ()))
    return records


def unique(pairs):
    left = Counter(x[0] for x, y in pairs)
    right = Counter(y[0] for x, y in pairs)
    return [(x, y) for x, y in pairs if left[x[0]] == right[y[0]] == 1]


def align(a, b, anchors, tolerance, details):
    bins = defaultdict(list)
    for x, y in product(anchors[a], anchors[b]):
        if all(abs(u-v) < tolerance for u, v in zip(x[2], y[2])):
            bins[round(y[1]-x[1])].append((x, y))
    peaks = sorted((len(rows), k) for k, rows in bins.items())
    if not peaks or len(peaks) > 1 and peaks[-2][0] == peaks[-1][0]:
        print(a, b, "no unique peak")
        return []
    key = peaks[-1][1]
    matches = unique(bins[key])
    decoys = [len(unique(bins[key+j])) for j in range(-10, 11) if j]
    print(a, b, "links", len(matches), "decoy total/max", sum(decoys), max(decoys))
    if len(matches) < 5 or len(matches) <= max(decoys):
        return []
    if details:
        print("  S01 anchor rows", " ".join(f"{x[0]}/{y[0]}" for x, y in matches))
    offsets = [y[1]-x[1] for x, y in matches]
    times = [x[1] for x, y in matches]
    print("  offset min/median/max (s)", min(offsets), median(offsets), max(offsets),
          "anchor span (s)", max(times)-min(times))
    return matches


def audit(exits, dates, tables, tolerance, details):
    anchors = {tag: [c for c in records if c[2] and all(
        c[1] + sum(c[2]) < t-120 or c[1] > t+120 for t in exits[tag])]
        for tag, records in tables["S01"].items()}
    links = defaultdict(list)
    for tags in dates.values():
        for a, b in combinations(sorted(tags), 2):
            matches = align(a, b, anchors, tolerance, details)
            if matches:
                offset = median(y[1]-x[1] for x, y in matches)
                for target, peer, shift, i in ((a, b, offset, 0), (b, a, -offset, 1)):
                    times = [pair[i][1] for pair in matches]
                    links[target].append((peer, shift, min(times), max(times)))

    counts = Counter()
    results = defaultdict(Counter)
    for tag, times in exits.items():
        for t in times:
            if any(t-60 <= start < t for _, start, _ in tables["S01"][tag]):
                counts["local"] += 1
                continue
            candidates = [(peer, t+shift, lo < t-60 and hi > t)
                          for peer, shift, lo, hi in links[tag]
                          if (t+shift-60)*10 >= 4 and (t+shift)*10 <= STOP[peer]]
            if not candidates:
                reason = "coverage" if links[tag] else "no link"
                counts[reason] += 1
                if details:
                    print(tag, int(t*10), reason)
                continue
            bracketed = any(inside for peer, end, inside in candidates)
            group = "bracketed" if bracketed else "outside"
            counts[group] += 1
            for source, table in tables.items():
                flags = set()
                for peer, end, inside in candidates:
                    if inside != bracketed:
                        continue
                    if details:
                        print(tag, int(t*10), group, source, peer, "aligned exit (s)", end)
                    for row, start, gaps in table[peer]:
                        arrivals = {"start": start}
                        if gaps and sum(gaps) < Decimal(".5"):
                            arrivals["fast"] = start + sum(gaps)
                        for kind, at in arrivals.items():
                            lag = at-end
                            if -60 <= lag < 0:
                                flags.add(kind)
                            if abs(lag+60) <= 2 or abs(lag) <= 2:
                                flags.add(kind + "_boundary")
                            if details and -62 <= lag <= 2:
                                print(" ", peer, row, kind, lag)
                results[group, source].update(flags)
    print("Exits", dict(counts))
    for (group, source), marks in sorted(results.items()):
        print(group, source, counts[group], " ".join(f"{key}={marks[key]}" for key in
              ("start", "fast", "start_boundary", "fast_boundary")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    folder = Path("experiments")
    manifest = (folder / "inputs.sha256").read_text().splitlines()
    hashes = {name: h for h, name in map(str.split, manifest)}
    tables = {name[:3]: calls(args.root, name, hashes) for name in
              ("S01/sperm-whale-dialogues.csv", "S22/dswp-2014-2016-retagged-maor-2025.csv")}
    exits, dates = defaultdict(list), defaultdict(set)
    for row in load(folder / "departure-events.csv",
                    "d351e0a23fc39c2761058f2fd000b4d56c92b973af639eeab09df66ce32d279e"):
        exits[row["tag"]].append(Decimal(row["sample"]) / 10)
        dates[row["date"]].add(row["tag"])
    for ms in (2, 1):
        print("Gap tolerance (ms)", ms)
        audit(exits, dates, tables, Decimal(ms)/1000, args.details)
