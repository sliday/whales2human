"""Reanalyse one pinned CSV. Add --cases to inspect the comparison units."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2":
    raise SystemExit("Wrong release")
with path.open(encoding="utf-8-sig", newline="") as stream:
    rows = list(csv.DictReader(stream))
counts = Counter(rows=len(rows))
details = "--cases" in sys.argv


def summarize(name, grouped, labels):
    print(name, "date N", *labels)
    daily = []
    for day, sample in sorted(grouped.items()):
        values = [float(mean(column)) for column in zip(*sample)]
        print(day, len(sample), *[f"{v:.8f}" for v in values])
        daily.append(values)
    if len(daily) < 2:
        print("No deletion estimate")
        return
    for label, values in zip(labels, zip(*daily)):
        omissions = [(sum(values) - v) / (len(values) - 1) for v in values]
        print(label, f"{mean(values):.8f}", "omit", f"{min(omissions):.8f}",
              f"{max(omissions):.8f}", "positive", sum(v > 0 for v in values),
              "/", len(values))


tags = dict(zip(
    "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
    ("2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 "
     "2015-03-31").split()
))


def prefix(row):
    gaps = [D(row[k] or "NaN") for k in ("ICI1", "ICI2")]
    if int(row["nClicks"]) < 3 or not all(x.is_finite() and x > 0 for x in gaps):
        return None
    return sum(gaps), abs(gaps[0] - gaps[1]) / sum(gaps)


traces = defaultdict(list)
for i, row in enumerate(rows, 2):
    if row["REC"][:6] not in tags:
        counts["other tags"] += 1
        continue
    role = row["Whale"]
    traces[row["REC"]].append((D(row["TsTo"]), i, int(role) if role.isdigit() else 0, row))

daily = defaultdict(list)
used = set()
for name, trace in sorted(traces.items()):
    trace.sort()
    times = Counter(x[0] for x in trace)
    day = tags[name[:6]]
    for i in range(2, len(trace)):
        previous, latest, cue = window = trace[i-2:i+1]
        counts["triples"] += 1
        if previous[2] != latest[2] or cue[2] == latest[2] or min(x[2] for x in window) <= 0:
            counts["roles"] += 1
            continue
        if (any(times[x[0]] != 1 for x in window)
                or max(latest[0]-previous[0], cue[0]-latest[0]) > 10):
            counts["times"] += 1
            continue
        features = [prefix(x[3]) for x in window]
        if None in features:
            counts["bad prefix"] += 1
            continue
        early, late, a = features
        cut = cue[0] + a[0]
        if (previous[0] + early[0] >= latest[0] or latest[0] + late[0] >= cue[0]
                or (i+1 < len(trace) and trace[i+1][0] <= cut)):
            counts["overlap"] += 1
            continue
        counts["issued"] += 1
        history = (early[1]+late[1])/2
        update = (3*history+a[1])/4
        recent = (3*history+late[1])/4
        target = next((x for x in trace[i+1:] if x[2] == latest[2]), None)
        if target is None or target[0] > cut + 5:
            counts["no listed B in horizon"] += 1
            continue
        label = prefix(target[3])
        if times[target[0]] > 1 or label is None:
            counts["tie or invalid B"] += 1
            continue
        counts["scored"] += 1
        used.update(x[1] for x in (*window, target))
        x, y, z = [abs(p-label[1]) for p in (history, update, recent)]
        counts["loss to history"] += int(y > x)
        counts["loss to recent"] += int(y > z)
        counts["tie with history"] += int(y == x)
        counts["tie with recent"] += int(y == z)
        daily[day].append((x, y, z, x-y, z-y))
        if details:
            print("case", day, *(k[1] for k in window), target[1], float(x), float(y), float(z))
print(counts, "excerpts", len(traces), "distinct scored rows", len(used), "prefix clicks", len(used)*3)
summarize("Absolute error", daily, ["history", "update", "recent", "gain_history", "gain_recent"])
