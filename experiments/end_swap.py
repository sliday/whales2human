"""Keep marked starts fixed and exchange local coda lengths one for one."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from itertools import combinations, pairwise, product
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
import xlrd
from scipy.optimize import linear_sum_assignment

NS = 10**9
TAGS = {"106a", "114b", "119a", "061b", "078a", "085a", "090a",
        "091a", "097a", "100a", "103a", "115b", "133a", "134a"}
CLIPS = {"sw140b": {11, 12, 13, 14, 25}, "sw143a": {1, 2, 3, 4, 5, 6, 7, 9}}


class Call(NamedTuple):
    day: str
    tag: str
    rec: str
    bout: str
    row: int
    start: int
    duration: int
    gaps: tuple
    role: int  # 1 wearer, 0 unknown, >1 local nonwearer role

    def complete(self):
        return all(g > 0 for g in self.gaps)

    def valid(self):
        return self.complete() and abs(sum(self.gaps) - self.duration) <= 100_000


class Gap(NamedTuple):
    before: Call
    cue: Call
    target: Call
    single: bool
    room: int

    def age(self):
        return self.cue.start - self.before.start

    def score(self, duration):
        t = self.target.start - self.cue.start - duration
        if NS//4 <= t < 2*NS:
            return -1
        return int(2*NS <= t < 4*NS)


def ns(value):
    return round(Decimal(str(value or 0)) * NS)


def read(root, source, names=None):
    def checked(key, path):
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[key]:
            raise ValueError(f"Unexpected data for {key}")
        return path

    hashes = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, key = line.split()
        hashes[key] = digest
    if source == "S19A":
        name = "dswp-2014-2016-retagged-maor-2025.csv"
        with checked("retagged/"+name, root/"S22"/name).open(encoding="utf-8-sig", newline="") as stream:
            for i, r in enumerate(csv.DictReader(stream), 2):
                tag = r["Tag"]
                day = datetime.strptime(r["Date"][-4:]+tag[2:5], "%Y%j").date().isoformat()
                if names is not None and names.setdefault(tag, r["Name"]) != r["Name"]:
                    raise ValueError(f"Inconsistent name for {tag}")
                gaps = tuple(ns(r.get(f"ICI{k}")) for k in range(1, int(r["nClicks"])))
                role = int(r["Whale"]) if r["Focal"] else 0
                if r["Focal"] and (role < 1 or float(r["Focal"]) != int(role == 1)):
                    raise ValueError(f"Check role at row {i}")
                yield Call(day, tag, r["REC"], r["Bout"], i, ns(r["TsTo"]), ns(r["Duration"]), gaps, role)
        return
    for key in hashes:
        if not (key.startswith("S04/") and key.endswith(".xls")):
            continue
        path = checked(key, root/key)
        tag = path.name[:6]
        day = "2018-05-20" if tag[2:5] == "140" else "2018-05-23"
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            role = {1: 1, 0: 2, "": 0}[row[1]]
            times = [ns(t) for t in row[4:] if t != ""]
            if len(times) != row[0]:
                raise ValueError((key, i+1))
            gaps = tuple(b-a for a, b in pairwise(times))
            yield Call(day, tag, path.name, "", i+1, times[0], times[-1]-times[0], gaps, role)


def disputes(calls):
    by_size = defaultdict(list)
    for c in calls:
        if c.role == 1 and c.gaps and c.complete():
            by_size[c.day, len(c.gaps)].append(c)
    bad = set()
    for views in by_size.values():
        for a, b in combinations(views, 2):
            if a.tag != b.tag and all(abs(x-y) <= 2_000_000 for x, y in zip(a.gaps, b.gaps)):
                bad.update((a, b))
    return bad


def chosen(c):
    if c.rec.endswith(".xls"):
        return int(Path(c.rec).stem.split("_")[-1]) in CLIPS.get(c.tag, set())
    return c.tag[2:] in TAGS


def gaps(calls):
    bad = disputes(calls)
    groups = defaultdict(list)
    for c in calls:
        if chosen(c):
            groups[c.tag, c.rec, c.bout].append(c)
    counts = Counter()
    result = []
    for group in groups.values():
        group.sort(key=lambda c: (c.start, c.row))
        ties = Counter(c.start for c in group)
        wearers = [c for c in group if c.role == 1]
        counts["terminal wearer"] += int(bool(wearers))
        for a, b in pairwise(wearers):
            middle = [c for c in group if a.start < c.start < b.start]
            others = [c for c in middle if c.role > 1]
            if not others:
                counts["no other"] += 1
                continue
            c = others[-1]
            room = min((m.start-c.start for m in group if m.start > c.start and m.role == c.role),
                       default=2*NS)
            if any(ties[m.start] > 1 for m in (a, c, b)):
                counts["tie"] += 1
            elif a in bad or b in bad:
                counts["dispute"] += 1
            elif any(m.role == 0 for m in middle):
                counts["unknown"] += 1
            elif not all(m.valid() for m in (a, c, b)):
                counts["incomplete"] += 1
            elif a.start + a.duration >= c.start:
                counts["busy"] += 1
            elif b.start - a.start > 12*NS:
                counts["long gap"] += 1
            elif not 0 < c.duration <= 2*NS or c.duration > room:
                counts["duration"] += 1
            else:
                result.append(Gap(a, c, b, len(others) == 1, room))
    print("views", len(calls), "selected marks", sum(map(len, groups.values())), "groups", len(groups),
          "wearer starts", sum(c.role == 1 and chosen(c) for c in calls), "eligible", len(result), dict(counts))
    return result


def exchange(rows, mode="main"):
    local = defaultdict(list)
    for r in rows:
        c = r.cue
        if mode == "single" and not r.single:
            continue
        if mode == "omit" and c.rec == "sw061b00":
            continue
        local[c.day, c.tag, c.rec, c.bout, c.role].append(r)
    donors = defaultdict(list)
    for group in local.values():
        for a, b in combinations(group, 2):
            if abs(a.cue.start-b.cue.start) > 120*NS:
                continue
            if a.cue.duration > b.room or b.cue.duration > a.room:
                continue
            if mode == "age" and abs(a.age()-b.age()) > NS:
                continue
            if mode == "clicks" and len(a.cue.gaps) != len(b.cue.gaps):
                continue
            donors[a].append(b)
            donors[b].append(a)
    return donors


def matrices(donors):
    groups = defaultdict(list)
    for r in donors:
        c = r.cue
        groups[c.day, c.tag, c.rec, c.bout, c.role].append(r)
    for rows in groups.values():
        legal = np.array([[a == b or b in donors[a] for b in rows] for a in rows])
        score = np.array([[a.score(b.cue.duration) for b in rows] for a in rows])
        yield rows, legal, score


def extrema(donors):
    # Optimize each quantity separately, with one copy of each observed length.
    totals = np.zeros(4, dtype=int)
    for rows, legal, score in matrices(donors):
        change = abs(score - score.diagonal()[:, None])
        for k, cost in enumerate((score, -score, -(change > 0).astype(int), -(change == 2).astype(int))):
            i, j = linear_sum_assignment(np.where(legal, cost, np.inf))
            totals[k] += cost[i, j].sum() * (1 if k == 0 else -1)
    return tuple(map(int, totals))


def bounds(donors):
    # Hold the menus fixed. Replacing a row's choice returns its old duration to its alternatives.
    n = Counter(r.cue.day for r in donors)
    totals = np.zeros(4)
    for rows, legal, score in matrices(donors):
        size = legal.sum(axis=1, keepdims=True)
        other = ((score * legal).sum(axis=1, keepdims=True) - score) / (size - 1)
        gain = score - other
        weight = 1 / (len(n) * n[rows[0].cue.day])
        for k, cost in enumerate((score, -score, -gain)):
            i, j = linear_sum_assignment(np.where(legal, cost, np.inf))
            totals[k] += weight * cost[i, j].sum() * (1 if k == 0 else -1)
        totals[3] += weight * np.where(legal, gain, -np.inf).max(axis=1).sum()
    return totals


def average(gains):
    days = defaultdict(list)
    for r, gain in gains.items():
        days[r.cue.day].append(gain)
    return mean(mean(v) for v in days.values())


def sign_count(gains):
    tail = sum(sum(g*s for g, s in zip(gains, signs)) >= sum(gains)-1e-12
               for signs in product([-1, 1], repeat=len(gains)))
    return tail, 2**len(gains)


def spread(donors):
    # Even if both sides choose independently, no score difference exceeds this row's range.
    result = {}
    for a, ds in donors.items():
        scores = [a.score(b.cue.duration) for b in [a, *ds]]
        result[a] = max(scores) - min(scores)
    return result


def followup(rows, source, names):
    donors = exchange(rows)
    gains = {a: a.score(a.cue.duration) - mean(a.score(b.cue.duration) for b in ds)
             for a, ds in donors.items()}
    widths = spread(donors)
    for day in sorted({a.cue.day for a in donors}):
        n = Counter(w for a, w in widths.items() if a.cue.day == day)
        print("width", day, n[0], n[1], n[2])
    print("any contrast at most", average(widths))
    print("return before cue end", sum(r.target.start < r.cue.start+r.cue.duration for r in donors))
    same = exchange(rows, "clicks")
    print("score range, best gain with and without reuse", *bounds(donors))
    print("unrestricted on equal-count rows", len(same), average({a: gains[a] for a in same}))
    if source == "S19A":
        # One tag per day. Preserve the date weights when two dates share a name.
        days = defaultdict(list)
        for a, gain in gains.items():
            days[a.cue.tag].append(gain)
        blocks = defaultdict(float)
        for tag, values in days.items():
            blocks[names[tag]] += mean(values)
        print("wearer signs", *sign_count(list(blocks.values())))
    else:
        for rec in sorted({a.cue.rec for a in donors}):
            print("omit sheet", rec, average({a: g for a, g in gains.items() if a.cue.rec != rec}))
    for r, ds in donors.items():
        actual = r.score(r.cue.duration)
        flips = [b.cue.row for b in ds if actual and r.score(b.cue.duration) == -actual]
        if flips:
            print("cross", r.cue.rec, r.cue.row, actual, sorted(flips))


def analyze(rows, mode="main", details=False):
    donors = exchange(rows, mode)
    if not donors:
        print(mode, "no comparisons")
        return
    dates = defaultdict(list)
    for r, others in donors.items():
        c = r.cue
        actual = r.score(c.duration)
        alt = Counter(r.score(other.cue.duration) for other in others)
        early, late = alt[-1]/len(others), alt[1]/len(others)
        gain = actual - (late - early)
        dates[c.day].append([int(actual == -1), int(actual == 1), early, late, gain, r.score(NS),
                             int(alt[actual] != len(others)), int(actual != 0 and alt[-actual] > 0)])
        if details and mode == "main":
            print("case", c.day, c.rec, r.before.row, c.row, r.target.row, c.duration/NS,
                  (r.target.start-c.start)/NS, len(others), actual, early, late, gain)
    gains = []
    for day, entries in sorted(dates.items()):
        sums = np.sum(entries, axis=0)
        gains.append(float(sums[4]/len(entries)))
        if mode == "main":
            print("date", day, len(entries), *sums[:4], gains[-1], int(sums[5]), *map(int, sums[6:]))
    print(mode, "rows", len(donors), "dates", len(dates), "gain", mean(gains))
    if mode != "main":
        return
    print("recordings", len({r.cue.rec for r in donors}), "groups", len({(r.cue.rec, r.cue.bout) for r in donors}),
          "links", sum(map(len, donors.values()))//2, "same length",
          sum(r.cue.duration == b.cue.duration for r, others in donors.items() for b in others)//2)
    print("totals", *np.sum([e for entries in dates.values() for e in entries], axis=0))
    print("date means", *np.mean([np.mean(e, axis=0) for e in dates.values()], axis=0))
    print("assignment", *extrema(donors))
    print("signs", *sign_count(gains))
    if len(gains) > 1:
        for i, d in enumerate(sorted(dates)):
            print("omit date", d, mean(gains[:i]+gains[i+1:]))


def main(root, details):
    for source in ("S19A", "S04"):
        print("source", source)
        names = {}
        rows = gaps(list(read(root, source, names)))
        for mode in ("main", "age", "clicks", "single", "omit"):
            analyze(rows, mode, details)
        followup(rows, source, names)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.root, args.details)
