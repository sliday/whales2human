"""Retrospective comparison of completed Hawaiian coda detections."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

SHA = "df9bb3ad9c0a4fda1c6528d88d6a89baadc62f6a77d3046cb6ea66c2b540ac7e"
DAYS = ("2017-07-16", "2017-07-31", "2017-09-18", "2017-10-28")


@dataclass(frozen=True)
class Call:
    line: int
    t: D
    delay: D
    marks: tuple

    def shape(self):
        a, b, c = self.marks[:3]
        return abs((b-a) - (c-b)) / (c-a)


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Unexpected near-join table")
    days = {day: [] for day in DAYS}
    with path.open(newline="", encoding="utf-8") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            gaps = [D(g) for g in row["gaps_ms"].split()]
            if len(gaps) < 2 or len(gaps)+1 != int(row["clicks"]) or min(gaps) <= 0:
                raise ValueError(line)
            marks = [1000*D(row["start"])]
            for gap in gaps:
                marks.append(marks[-1]+gap)
            days[row["encounter"]].append(Call(line, marks[0], D(row["delay_ms"]), tuple(marks)))
    return {day: sorted(rows, key=lambda c: (c.t, c.line)) for day, rows in days.items()}


def echo(old, new):
    if abs(old.delay-new.delay) < 1:
        return False
    offsets = [[b-a for a in old.marks] for b in new.marks]
    for row in offsets:
        for delta in row:
            hit = sum(any(abs(d-delta) <= D("1.5") for d in v) for v in offsets)
            if hit >= 3 and 4*hit >= 3*min(len(new.marks), len(old.marks)):
                return True
    return False


def screen(calls):
    result, widest = [], 0
    for i, call in enumerate(calls):
        before = [x for x in calls[:i] if call.t-x.t <= 8000]
        widest = max(widest, len(before))
        if not any(echo(x, call) for x in before):
            result.append(call)
    return result, widest


def find(candidates, times, b0, b1, a, shift):
    for target in candidates:
        d = target.delay + shift
        distances = abs(d-b0.delay), abs(d-b1.delay)
        if min(distances) >= 1:
            continue
        if times[target.t] != 1:
            return None, "tie"
        if max(distances) > D("0.15"):
            return None, "intermediate"
        if abs(d-a.delay) < 1:
            return None, "close to A"
        return target, "scored"
    return None, "absent"


def compare(day, calls, stats, primary):
    times = Counter(c.t for c in calls)
    entries = []
    for i in range(2, len(calls)):
        b0, b1, a = calls[i-2:i+1]
        stats["triples"] += 1
        if any(times[x.t] != 1 for x in (b0, b1, a)) or max(b1.t-b0.t, a.t-b1.t) > 10000:
            stats["lag or tie"] += 1
            continue
        cut = a.marks[2]
        if (b0.marks[2] >= b1.t or b1.marks[2] >= a.t or
                (i+1 < len(calls) and calls[i+1].t <= cut)):
            stats["overlap"] += 1
            continue
        if abs(b0.delay-b1.delay) > D("0.15"):
            stats["B histories apart"] += 1
            continue
        if min(abs(a.delay-b.delay) for b in (b0, b1)) < 1:
            stats["A unresolved"] += 1
            continue
        stats["issued"] += 1
        pending = [x for x in calls[i+1:] if cut < x.t <= cut+5000]
        target, status = find(pending, times, b0, b1, a, D(0))
        stats[status] += 1
        stable = target is not None
        if primary:
            for shift in (D("-0.12"), D("0.12")):
                moved, _ = find(pending, times, b0, b1, a, shift)
                if target:
                    result = "same" if moved == target else "lost" if not moved else "substitute"
                else:
                    result = "introduced" if moved else "still censored"
                stats[f"{shift} {result}"] += 1
                stable = stable and moved == target
        if "--cases" in sys.argv:
            print("issue", day, b0.line, b1.line, a.line, status, target.line if target else "-")
        if not target:
            continue
        history = (b0.shape()+b1.shape())/2
        estimates = history, (3*history+a.shape())/4, (3*history+b1.shape())/4
        h, u, r = [abs(x-target.shape()) for x in estimates]
        entries.append((day, stable, (h, u, r, h-u, r-u), (b0, b1, a, target)))
        if "--cases" in sys.argv:
            print("errors", target.line, float(h), float(u), float(r), "stable", stable if primary else "-")
    return entries


def summary(label, cases):
    print(label, "cases", len(cases))
    calls = {c for _, _, _, rows in cases for c in rows}
    print("unique rows", len(calls), "prefix clicks", len(calls)*3)
    daily = []
    for day in DAYS:
        group = [s for d, _, s, _ in cases if d == day]
        if not group:
            print(day, 0, "undefined")
        else:
            daily.append(tuple(map(mean, zip(*group))))
            print(day, len(group), *(round(float(x), 9) for x in daily[-1]))
    if not daily:
        return None
    result = tuple(map(mean, zip(*daily)))
    print("history update recent gainH gainR", *(round(float(x), 9) for x in result))
    for idx in [3, 4]:
        print("loss tie win", *(sum(((s[idx] > 0)-(s[idx] < 0)) == v for d, _, s, _ in cases)
                                for v in (-1, 0, 1)))
        if len(daily) > 1:
            omitted = [mean(t[idx] for j, t in enumerate(daily) if j != k) for k in range(len(daily))]
            print("omit range", float(min(omitted)), float(max(omitted)))
    return result


def enough(cases):
    return len({x[0] for x in cases}) == 4


days = load(Path(sys.argv[1]))
full, raw = [], []
for primary in (True, False):
    print("Filtered" if primary else "Unfiltered")
    counts = Counter()
    for day, calls in days.items():
        kept, widest = screen(calls) if primary else (calls, 0)
        stats = Counter(rows=len(calls), clicks=sum(len(c.marks) for c in calls),
                        kept=len(kept), removed=len(calls)-len(kept))
        output = compare(day, kept, stats, primary)
        (full if primary else raw).extend(output)
        print(day, "max previous in 8 s", widest if primary else "-", stats)
        counts.update(stats)
    print("Totals", counts)
stable = [x for x in full if x[1]]
main = summary("Main", full)
guard = summary("Stable", stable)
uncut = summary("Unfiltered", raw)
if len(full) < 30 or not enough(full) or not min(main[0], main[2]) or 2*len(stable) < len(full) or not enough(stable):
    print("Insufficient trackable support")
elif any(main[1] > D(".95") * main[i] for i in (0, 2)):
    print("Failed")
else:
    # Require positive primary gains for every omission.
    means = [tuple(map(mean, zip(*(s for d, _, s, _ in full if d == day)))) for day in DAYS]
    holds = all(sum(x[i] for j, x in enumerate(means) if j != k) > 0
                for k in range(4) for i in (3, 4))
    print("Candidate" if holds and enough(raw) and min(guard[3:] + uncut[3:]) > 0 else "Unresolved")
