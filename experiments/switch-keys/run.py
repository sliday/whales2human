"""Reanalyse one pinned CSV. Add --cases to inspect the comparison units."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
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
    "sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091a sw097a sw100a sw103a sw115b sw133a sw134a".split(),
    ("2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 "
     "2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24 "
     "2016-05-12 2016-05-13").split()
))


timed = defaultdict(list)
for i, row in enumerate(rows, 2):
    if row["Tag"] not in tags:
        counts["other tag"] += 1
        continue
    role = D(row["Focal"] or "NaN")
    t = D(row["TsTo"] or "NaN")
    key = D(row["codaNUM2018"] or "NaN")
    if (role not in (0, 1) or not t.is_finite() or not key.is_finite()
            or key <= 0 or key % 1):
        counts["invalid"] += 1
        continue
    timed[tags[row["Tag"]]].append((t, int(key), int(role), i))


def edges(block):
    return {tuple(sorted([a[3], b[3]])): int(a[2] != b[2]) for a, b in zip(block, block[1:])}


daily = defaultdict(list)
for day, events in sorted(timed.items()):
    blocks = []
    for item in sorted(events):
        if not blocks or item[0] - blocks[-1][-1][0] > 10:
            blocks.append([])
        blocks[-1].append(item)
    for block in blocks:
        n = len(block)
        counts["blocks"] += 1
        if min(len({row[i] for row in block}) for i in (0, 1)) != n:
            counts["ambiguous rows"] += n
            continue
        a = sum(row[2] for row in block)
        if n < 3 or not 0 < a < n:
            counts["short or uniform rows"] += n
            continue
        timed_edges = edges(block)
        key_edges = edges(sorted(block, key=lambda x: x[1]))
        shared = timed_edges.keys() & key_edges.keys()
        assert all(timed_edges[e] == key_edges[e] for e in shared)
        counts["shared"] += len(shared)
        counts["shared switches"] += sum(timed_edges[e] for e in shared)
        x, y = sum(timed_edges.values()), sum(key_edges.values())
        counts["scored blocks"] += 1
        counts["rows scored"] += n
        counts["listed clicks"] += sum(int(rows[q[3]-2]["nClicks"]) for q in block)
        counts["time changes"] += x
        counts["key changes"] += y
        counts["opportunities"] += n - 1
        counts["blocks no gain"] += int(x <= y)
        expected = 2 * a * (n - a) / n / (n - 1)
        daily[day].extend([(x/(n-1), y/(n-1), expected, (x-y)/(n-1))] * (n-1))
        if details:
            print("block", day, block[0][3], n, x, y, len(shared))

print(counts)
summarize("Switches", daily, ["timed", "by_key", "random", "deficit"])
