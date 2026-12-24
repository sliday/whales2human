"""Reanalyse one pinned CSV. Add --cases to inspect the comparison units."""
import csv
from bisect import bisect_left, bisect_right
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


def pulse(row, j):
    reading = D(row[f"IPI{j}"] or "NaN")
    return reading if reading.is_finite() and reading > 0 else None


marks = defaultdict(list)
for i, row in enumerate(rows, 2):
    tag = row["Tag"]
    if tag not in tags or row["Focal"] not in {"0.0", "1.0", "0", "1"}:
        counts["other tag or unassigned"] += 1
        continue
    n = int(row["nClicks"])
    t = D(row["TsTo"])
    gaps = [D(row[f"ICI{j}"] or "NaN") for j in range(1, min(n, 40))]
    if not (2 <= n <= 40 and t.is_finite() and all(g.is_finite() and g > 0 for g in gaps)):
        counts["incomplete"] += 1
        continue
    counts["calls"] += 1
    for j, delta in enumerate([D(0)] + gaps, 1):
        t += delta
        marks[tags[tag]].append((t * 1000, int(D(row["Focal"])), i, j))
        counts["marks"] += 1

# The nearest-neighbour condition after isolation is sufficient.
# A third mark within either 10 ms window would veto the pair.
by_date = defaultdict(list)
by_role = defaultdict(list)
used = set()
for day, group in sorted(marks.items()):
    group.sort()
    times = [a[0] for a in group]
    choices = {}
    for i, (t, r, _, _) in enumerate(group):
        lo, hi = bisect_left(times, t - 10), bisect_right(times, t + 10)
        rivals = sorted((abs(times[j] - t), j) for j in range(lo, hi) if group[j][1] != r)
        if rivals and (len(rivals) == 1 or rivals[0][0] != rivals[1][0]):
            choices[i] = rivals[0][1]
    for i, j in sorted(choices.items()):
        if j <= i or choices.get(j) != i:
            continue
        counts["mutual within 10"] += 1
        gap = times[j] - times[i]
        if gap <= 2:
            counts["too close"] += 1
            continue
        if bisect_right(times, times[j] + 10) - bisect_left(times, times[i] - 10) != 2:
            counts["third mark"] += 1
            continue
        pair = [group[i], group[j]]
        ipis = [pulse(rows[line - 2], slot) for _, _, line, slot in pair]
        if None in ipis:
            counts["missing pulse"] += 1
            continue
        first, last = (int(abs(x - gap) <= D("0.10")) for x in ipis)
        scores = first, last, first - last
        by_date[day].append(scores)
        used.update(m[2] for m in pair)
        by_role[pair[0][1]].append(scores)
        counts["scored"] += 1
        counts[f"hits {first}{last}"] += 1
        if details:
            print("case", day, [m[2:] for m in pair], pair[0][1], scores)

print(counts, "distinct scored rows", len(used))
for role, group in sorted(by_role.items()):
    print("Leading Focal", role, "N", len(group), "total", *map(sum, zip(*group)))
summarize("Hits", by_date, ["first", "last", "gain"])
