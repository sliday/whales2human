"""T02. Conditional next opening, in ms. See next-gap-plan.md."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from random import Random
from statistics import mean

import xlrd

PRIMARY = "106a 114b 119b 061b 078a 085a 090b".split()
OTHER = "106b 114b 119a 061b 078c 085a 090a".split()
DATES = dict(zip("106 114 119 061 078 085 090".split(),
                 "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
FILES = {path: sha for sha, path in (line.split() for line in
         Path(__file__).with_name("inputs.sha256").read_text().splitlines())}


def checked(root, path):
    file = root / path
    if hashlib.sha256(file.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Check release of {path}")
    return file


@dataclass
class Call:
    row: int
    wearer: bool
    clicks: list

    @property
    def start(self):
        return self.clicks[0]

    @property
    def gap(self):
        return self.clicks[1] - self.start if len(self.clicks) > 1 else 0


def development(root, details):
    """Audit the original, unthinned tables. Do not realign clocks by the outcome."""
    recs, credits = defaultdict(list), defaultdict(list)
    flagged = set()
    pairs = Counter()
    with checked(root, "S01/sperm-whale-dialogues.csv").open(newline="") as file:
        for n, r in enumerate(csv.DictReader(file), 2):
            name = r["REC"]
            day, tag = name[2:5], name[2:6]
            if day not in DATES:
                continue
            gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
            ts = list(accumulate(map(float, gaps), initial=float(r["TsTo"])))
            call = Call(n, r["Whale"] == "1", ts)
            recs[name].append(call)
            if call.wearer and gaps:
                group = credits[day, len(gaps)]
                for other, row, prev in group:
                    if tag == other:
                        continue
                    worst = max(abs(x-y) for x, y in zip(gaps, prev))
                    if worst <= Decimal("0.002"):
                        flagged.update((n, row))
                        pairs[day] += 1
                        if details:
                            print("pair", day, other, row, tag, n, "max_ms", worst*1000)
                group.append((tag, n, gaps))
    print("double credits", dict(pairs), "unique rows", len(flagged))
    return recs, flagged


def records(root, tags, disputed, recs):
    if tags:
        for name, calls in sorted(recs.items()):
            if name[2:6] in tags:
                yield DATES[name[2:5]], name, calls
    else:
        for path in sorted(FILES):
            if not path.startswith("S04/"):
                continue
            name = Path(path).stem
            sheet = xlrd.open_workbook(str(checked(root, path))).sheet_by_index(0)
            calls = []
            for n in range(1, sheet.nrows):
                r = sheet.row_values(n)
                ts = [float(t) for t in r[4:] if t != ""]
                calls.append(Call(n+1, r[1] == 1, ts))
            if not set(sheet.col_values(1)[1:]) <= {0, 1}:
                print("unassigned", name, len(calls))
            elif not disputed and name == "sw140b_Coda_27":
                print("disputed", name, len(calls))
            else:
                yield "20180523" if name.startswith("sw143") else "20180520", name, calls


@dataclass
class Forecast:
    day: str
    record: str
    rows: tuple
    last: float
    own: float
    context: float
    cue: float
    lag: float
    target: float
    bounded: bool
    isolated: bool

    def errors(self):
        update = (2*self.own + self.cue)/3
        return [abs(v-self.target) for v in (self.last, self.own, self.context, update)]


def predict(day, rec, calls, counts, details, flagged):
    calls.sort(key=lambda c: (c.start, c.row))
    marks = sorted((t, c.row) for c in calls for t in c.clicks)
    counts.update(calls=len(calls), clicks=len(marks), wearer=sum(c.wearer for c in calls))
    b = [c for c in calls if c.wearer]
    starts = [c.start for c in b]
    used = set()

    def disputed(c, until):
        for t in c.clicks[:2]:
            left = bisect_left(marks, (t-.002000001,))
            right = bisect_right(marks, (min(until, t+.002000001), float("inf")))
            if any(row != c.row for _, row in marks[left:right]):
                return True
        return False

    candidates = []
    prev = None
    for a in calls:
        if a.wearer:
            continue
        if a.gap <= 0:
            counts["incomplete"] += 1
        else:
            candidates.append((a.clicks[1], a.row, a, prev))
        prev = a
    for now, _, a, prior in sorted(candidates):
        j = bisect_left(starts, a.start)
        if j < 2 or not prior or any(
                c.gap <= 0 or c.start < now-16 or c.clicks[1] >= a.start
                for c in (b[j-2], b[j-1], prior)):
            counts["history"] += 1
        elif j < len(b) and starts[j] <= now:
            counts["already_started"] += 1
        elif disputed(a, now):
            counts["cue_conflict"] += 1
        elif j in used:
            counts["pending"] += 1
        else:
            used.add(j)
            own = (b[j-1].gap+b[j-2].gap)/2
            context = (2*own+prior.gap)/3
            if b[j-2].row in flagged or b[j-1].row in flagged:
                reason = "disputed_history"
            elif j == len(b) or starts[j] > now+5:
                reason = "unobserved"
            elif j+1 < len(b) and starts[j] == starts[j+1]:
                reason = "tied"
            elif b[j].gap <= 0:
                reason = "incomplete_return"
            elif disputed(b[j], float("inf")):
                reason = "target_conflict"
            elif b[j].row in flagged:
                reason = "disputed_return"
            else:
                reason = "scored"
                rows = (b[j-2].row, b[j-1].row, prior.row, a.row, b[j].row)
                values = (b[j-1].gap, own, context, a.gap, starts[j]-now, b[j].gap)
                bounded = all(.015-1e-9 <= c.gap <= .5+1e-9
                              for c in (b[j-2], b[j-1], prior, a, b[j]))
                isolated = rec != "sw143a_Coda_8" and not any(
                    c.start <= t <= c.clicks[1] and row != c.row
                    for c in (a, b[j]) for t, row in marks)
                yield Forecast(day, rec, rows, *(v*1000 for v in values), bounded, isolated)
            counts[reason] += 1
            if details and reason != "scored":
                print("unscored", day, rec, a.row, reason)


def report(rows, details=False, rotations=True):
    if not rows:
        print("No outcomes")
        return
    by_day, by_rec = defaultdict(list), defaultdict(list)
    if details:
        print("case date recording B_old B_last A_prior A_now B_next lead cue target "
              "error_last error_own error_context error_updated")
    for r in rows:
        by_day[r.day].append(r)
        by_rec[r.record].append(r)
        if details:
            print("case", r.day, r.record, *r.rows,
                  *(f"{v:.5f}" for v in [r.lag, r.cue, r.target, *r.errors()]))
    losses = []
    for day, group in sorted(by_day.items()):
        avg = list(map(mean, zip(*(r.errors() for r in group))))
        losses.append(avg)
        print(day, len(group), "last own context updated", *(f"{v:.4f}" for v in avg))
    avg = list(map(mean, zip(*losses)))
    gain = avg[2]-avg[3]
    print("total", len(rows), *(f"{v:.4f}" for v in avg), f"gain {gain:+.4f}")
    if not rotations:
        return
    if len(losses) > 1:
        for day in sorted(by_day):
            print("omit", day, f"{mean(c-u for d, (_, _, c, u) in zip(sorted(by_day), losses) if d != day):+.4f}")
    rng = Random(42)
    movable = sum(len(g) for g in by_rec.values() if len({r.cue for r in g}) > 1)
    null = []
    for _ in range(999):
        error = 0
        for group in by_rec.values():
            k = rng.randrange(len(group))
            scale = len(by_day[group[0].day])*len(by_day)
            for r, shifted in zip(group, group[k:]+group[:k]):
                error += abs((2*r.own+shifted.cue)/3-r.target)/scale
        null.append(avg[2]-error)
    print("movable", movable, f"null gain {mean(null):+.4f}",
          "tail", (1+sum(v >= gain-1e-8 for v in null))/1000)
    print("updated beats last / context (ties excluded from wins)",
          *(sum(r.errors()[3] < r.errors()[i]-1e-8 for r in rows) for i in (0, 2)))
    print("post hoc: five gaps 15 to 500 ms")
    report([r for r in rows if r.bounded], rotations=False)
    print("post hoc: isolated, omit 143a_8")
    report([r for r in rows if r.isolated], rotations=False)
    print("lead >100 ms")
    report([r for r in rows if r.lag > 100+1e-8], rotations=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    recs, flagged = development(args.root, args.details)
    for name, tags, disputed, omit in (
            ("S01", PRIMARY, False, set()), ("alternate", OTHER, False, set()),
            ("S01-audited", PRIMARY, False, flagged),
            ("alternate-audited", OTHER, False, flagged),
            ("May", None, False, set()), ("May+27", None, True, set())):
        print("==", name)
        counts = defaultdict(Counter)
        events = []
        for day, rec, calls in records(args.root, tags, disputed, recs):
            events.extend(predict(day, rec, calls, counts[day], args.details, omit))
        for day, c in sorted(counts.items()):
            print(day, dict(c))
        print("all", dict(sum(counts.values(), Counter())))
        report(events, args.details)
