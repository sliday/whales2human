"""Independent CSV recount and BFGS fit. Compare with audit.py --detail output."""

import csv
import hashlib
import sys
from bisect import bisect_left as left
from bisect import bisect_right as right
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import combinations, pairwise
from pathlib import Path
from statistics import linear_regression, mode

import numpy as np
from scipy.optimize import minimize

root, report = map(Path, sys.argv[1:])
manifest = Path(__file__).resolve().parents[1] / "wearer-join.sha256"
tables = {}
for line in manifest.read_text().splitlines():
    digest, name = line.split()
    data = root / name
    assert hashlib.sha256(data.read_bytes()).hexdigest() == digest
    with data.open(encoding="utf-8-sig", newline="") as f:
        tables[name.split("/")[0]] = list(csv.DictReader(f))

calendar = {r["codaNUM2018"]: r["Date"].replace("/", "-") for r in tables["S01"]}
groups = defaultdict(list)
start, gaps, count, voice, end, complete = {}, {}, {}, {}, {}, set()
for i, row in enumerate(tables["S19A"], 2):
    groups[row["Tag"]].append(i)
    voice[i] = {"1.0": "B", "0.0": row["Whale"].strip()}.get(row["Focal"].strip())
    count[i] = int(row["nClicks"])
    gaps[i] = [D(row[f"ICI{k}"]) for k in range(1, min(41, count[i]))]
    start[i] = end[i] = D(row["TsTo"])
    for g in gaps[i]:
        if g <= 0:
            break
        end[i] += g
    else:
        if count[i] <= 40:
            complete.add(i)

day = {}
for tag, ids in groups.items():
    names = [tables["S19A"][i - 2]["codaNUM2018"] for i in ids]
    day[tag] = mode([calendar[n] for n in names if n in calendar])


def distance(i, j):
    if count[i] != count[j]:
        return D(100)
    return max((abs(a - b) for a, b in zip(gaps[i], gaps[j])), default=D(0))


blocked = set()
matched = defaultdict(list)
for a, b in combinations(groups, 2):
    if day[a] != day[b]:
        continue
    for i in groups[a]:
        for j in groups[b]:
            if distance(i, j) <= D(".002"):
                if "B" in (voice[i], voice[j]):
                    blocked.update((i, j))
                if count[i] >= 4:
                    matched[a, b].append((i, j))
                    matched[b, a].append((j, i))

spans, cases, marks = {}, {}, {}
off, displaced = set(), set()
exposed = defaultdict(set)
for tag, ids in groups.items():
    intervals = []
    spans[tag] = []
    cluster = {}
    histories = defaultdict(list)
    beats = []
    for i in sorted(ids, key=start.get):
        if not spans[tag] or start[i] > spans[tag][-1][1] + 30:
            spans[tag].append([start[i], end[i]])
        spans[tag][-1][1] = max(spans[tag][-1][1], end[i])
        cluster[i] = len(spans[tag]) - 1
        histories[voice[i]].append(i)
    for who, stream in histories.items():
        for k, (p, q) in enumerate(pairwise(stream)):
            dt = start[q] - start[p]
            if who is None or not 1.5 <= dt <= 8:
                continue
            due = [start[q] + dt, start[q] + 2 * dt]
            if who != "B":
                beats.extend(t for t in due if t <= start[q] + 12)
            if k + 2 < len(stream):
                s = start[stream[k + 2]]
                if s <= start[q] + 12 and min(abs(s - t) for t in due) > D(".500000001"):
                    off.add(stream[k + 2])
                    displaced.add(stream[(k + 3) % len(stream)])
    own = histories["B"]
    other = [i for i in ids if voice[i] not in ("B", None)]
    marks[tag] = [
        sorted(map(start.get, x))
        for x in (own, other, off.intersection(other), displaced.intersection(other))
    ] + [sorted(beats)]
    for k, i in enumerate(own):
        origin = end[i]
        nxt = own[k + 1] if k + 1 < len(own) else None
        if i not in complete or (nxt and start[nxt] <= origin):
            continue
        cap = min(origin + 60, spans[tag][cluster[i]][1])
        for j in ids:
            if j in blocked and end[j] >= origin - 60:
                cap = min(cap, start[j] - D("1e-20"))
            if j in other and j not in complete and end[j] + 7 > origin:
                cap = min(cap, end[j])
        if cap <= origin:
            continue
        event = nxt if nxt and start[nxt] <= cap and cluster[nxt] == cluster[i] else None
        due = None
        if k and cluster[own[k - 1]] == cluster[i] and 1.5 <= start[i] - start[own[k - 1]] <= 8:
            due = 2 * start[i] - start[own[k - 1]]
        intervals.append((origin, (start[event] if event else cap) - origin, event, due))
        if event:
            for j in off.intersection(other):
                diff = start[j] - start[event]
                if -1 < diff <= 1:
                    exposed["after" if diff > 0 else "before", event].add(j)
    cases[tag] = intervals

records = report.read_text().splitlines()
expected = {
    (s, int(b), int(a))
    for s, d, b, a in (line.split()[1:] for line in records if line.startswith("exposed "))
}
assert expected == {(s, b, a) for (s, b), cues in exposed.items() for a in cues}
print("Exposed events", Counter(s for s, _ in exposed))
probe_counts = Counter()
travel = {}
for (b, a), links in matched.items():
    if len(links) < 20:
        continue
    offsets = [(float(start[j]), float(start[i] - start[j])) for i, j in sorted(links)]
    best = max((d for _, d in offsets), key=lambda x: sum(abs(d - x) < 0.25 for _, d in offsets))
    fit = [(x, d) for x, d in offsets if abs(d - best) < 0.25]
    if len(fit) < 20:
        continue
    rate, intercept = linear_regression(*zip(*fit))
    if b < a:
        close_links = [
            (i, j)
            for i, j in links
            if abs(float(start[i] - start[j]) - rate * float(start[j]) - intercept) <= 0.05
        ]
        used = Counter(n for link in close_links for n in link)
        by_wearer = {
            i if voice[i] == "B" else j: start[i] - start[j]
            for i, j in close_links
            if used[i] == used[j] == 1
            and (voice[i] == "B") != (voice[j] == "B")
            and None not in (voice[i], voice[j])
        }
        for i in groups[b]:
            for j in groups[a]:
                if i not in by_wearer or j not in by_wearer:
                    continue
                lag = start[j] - start[i]
                if max(abs(lag + by_wearer[i]), abs(lag + by_wearer[j])) <= 10:
                    travel[i, j] = (by_wearer[j] - by_wearer[i]) * 500
    for j in groups[a]:
        t = float(start[j]) * (1 + rate) + intercept
        if not any(lo <= t <= hi for lo, hi in spans[b]):
            continue
        close = [i for i in groups[b] if abs(float(start[i]) - t) < 0.05]
        if any(voice[i] == "B" and distance(i, j) < D(".01") for i in close):
            continue
        found = {i for i in close if voice[i] != "B"}
        near = [i for i in groups[b] if voice[i] == "B" and abs(float(start[i]) - t) <= 1]
        if near:
            side = "after" if any(start[i] < t for i in near) else "before"
            probe_counts[side, bool(found)] += 1
            for i in near:
                assert not found.intersection(exposed.get((side, i), set()))
assert travel == {(int(w[1]), int(w[2])): D(w[3]) for w in map(str.split, records) if w[0] == "travel"}
print("Travel pairs", len(travel))
print("No overlap", probe_counts)
assert [probe_counts[k, x] for k in ("before", "after") for x in (True, False)] == [52, 4, 51, 12]

# Rebuild times in decimals and optimize with an unrelated solver.
design, starts, dates, lines = [], [], [], []
for tag, intervals in cases.items():
    own, other, unpredicted, shifted, beats = marks[tag]
    for _, elapsed, event, _ in intervals:
        if not event:
            continue
        starts.append(len(design))
        dates.append(day[tag])
        lines.append(event)
        for origin, length, target, due in intervals:
            if length < elapsed - D("1e-9"):
                continue
            t = elapsed + origin
            design.append(
                [
                    due is not None and abs(due - t) <= 0.5,
                    due is None,
                    np.log1p(left(own, t) - left(own, t - 60)),
                    np.log1p(left(other, t - 1) - left(other, t - 60)),
                    right(beats, t + D(".5")) > left(beats, t - D(".5")),
                    np.log1p(left(other, t) - left(other, t - 1)),
                    left(unpredicted, t) > left(unpredicted, t - 1),
                    left(shifted, t) > left(shifted, t - 1),
                ]
            )
            if event == target:
                design[-1], design[starts[-1]] = design[starts[-1]], design[-1]
index = np.repeat(np.arange(len(lines)), np.diff(starts + [len(design)]))
observed = {int(w[1]): list(map(float, w[2:])) for w in map(str.split, records) if w[0] == "score"}
assert len(lines) == len(observed) == 959
ref = np.array([observed[i] for i in lines])


def loss(w, x, train, test=False):
    eta = x @ w
    weights = np.exp(eta)
    denom = np.bincount(index, weights)
    lp = eta[starts] - np.log(denom)
    if test:
        return lp[~train]
    grad = x.T @ ((train / denom)[index] * weights) - x[starts][train].sum(0)
    return w @ w / 2 - lp[train].sum(), grad + w


for k, cols in enumerate(
    ([0, 1, 2, 3, 4], list(range(6)), list(range(7)), [0, 1, 2, 3, 4, 5, 7], [0, 1, 2, 3, 4, 6])
):
    x = np.array(design, float)[:, cols]
    errors = []
    for d in set(dates):
        train = np.array(dates) != d

        fit = minimize(loss, np.zeros(len(cols)), args=(x, train), method="BFGS", jac=True, tol=1e-8)
        errors.extend(abs(loss(fit.x, x, train, True) - ref[~train, k]))
    print("model", k, "max absolute log score discrepancy", max(errors))
    assert max(errors) < 1e-5
