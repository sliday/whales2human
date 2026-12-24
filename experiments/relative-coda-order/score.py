"""Replay the T-1443 relative-order test on the pinned S19A table."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
import hashlib
import math
from pathlib import Path
import random
from statistics import mean

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
VIEWS = dict(zip(
    "sw106a sw114b sw119b sw061b sw078a sw085a sw090b sw091b sw097a sw100b sw103a sw115b sw134a".split(),
    ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26",
     "2015-03-31", "2015-04-01", "2015-04-07", "2015-04-10", "2016-04-12", "2016-04-24", "2016-05-13"),
))
FORMS = ("1+1+3", "5R1", "4R2", "10i", "5R2", "Other")
TILTS = (0, .25, .5, 1, 2)


@dataclass(frozen=True)
class Mark:
    row: int
    tag: str
    date: str
    start: float
    end: float
    gaps: tuple
    form: str
    focal: str


@dataclass(frozen=True)
class Case:
    target: Mark
    previous: Mark
    older: Mark
    latest: Mark
    pause: float
    activity: int
    wearers: Counter
    others: Counter

    @property
    def pair(self):
        return tuple(sorted((self.older.form, self.latest.form)))


def parse(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise SystemExit("S19A checksum mismatch")
    streams, by_wearer = defaultdict(list), defaultdict(set)
    all_marks = []
    for row, x in enumerate(csv.DictReader(raw.decode("utf-8").splitlines()), 2):
        tag, rec, start = x["Tag"], x["REC"], float(x["TsTo"])
        date = x["Date"].replace("מרץ", "03").replace("מאי", "05")
        date = datetime.strptime(date, "%d-%m-%Y").date().isoformat()
        if tag in VIEWS and VIEWS[tag] != date:
            raise ValueError(f"Unexpected date for {tag}: {date}")
        focal = x["Focal"]
        if focal == "1.0" and x["IDN"].strip():
            by_wearer[x["IDN"].strip()].add(date)
        n = int(x["nClicks"])
        gaps = tuple(float(x[f"ICI{k}"] or 0) for k in range(1, min(41, n)))
        end = start + sum(gaps) if n >= 2 and len(gaps) == n - 1 and min(gaps) > 0 else None
        form = x["guy_coda_type"].strip()
        form = None if not form or "NOISE" in form.upper() else form if form in FORMS else "Other"
        mark = Mark(row, tag, date, start, end, gaps, form, focal)
        all_marks.append(mark)
        if tag in VIEWS and (tag != "sw106a" or start < 30655):
            if rec == "sw061b00":
                rec += "2" if start < 15000 else "3" if start < 24000 else "4"
            streams[tag, rec].append(mark)
    groups = {m.date: m.date for m in all_marks}
    for dates in by_wearer.values():
        linked = {groups[date] for date in dates}
        groups = {date: min(linked) if group in linked else group for date, group in groups.items()}
    return streams, all_marks, groups


def near_copy(a, b):
    return (a.end is not None and b.end is not None and len(a.gaps) == len(b.gaps)
            and all(abs(x - y) <= .002 for x, y in zip(a.gaps, b.gaps)))


def disputed_rows(all_marks):
    focal = defaultdict(list)
    for mark in all_marks:
        if mark.focal == "1.0" and mark.end is not None:
            focal[mark.date, len(mark.gaps)].append(mark)
    return {a.row for marks in focal.values() for a in marks if a.tag in VIEWS
            and any(a.tag != b.tag and near_copy(a, b) for b in marks)}


def uncertain_boundary(marks, anchor):
    for mark in marks:
        if mark.row == anchor.row or mark.start > anchor.start:
            continue
        if mark.start == anchor.start:
            return True
        if mark.end is None and mark.start >= anchor.start - 10:
            return True
        if mark.end is not None and mark.end > anchor.start:
            return True
    return False


def duplicate_at(mark, before):
    return any(abs(other.start - mark.start) <= .5 and near_copy(other, mark)
               and max(other.start, mark.start) < min(other.end, mark.end)
               for other in before if other.row != mark.row)


def select(streams, disputed, margin):
    cases, disposition = [], Counter()
    for marks in streams.values():
        marks = sorted(marks, key=lambda mark: (mark.start, mark.row))
        previous = None
        for index, x in enumerate(marks):
            if x.focal != "1.0":
                continue
            p, previous = previous, x
            if p is None or p.end is None or not p.form or not 1 <= x.start - p.end <= 20:
                disposition["own anchor or pause"] += 1
                continue
            history = marks[:index]
            if uncertain_boundary(history, x) or uncertain_boundary(history, p) or any(
                mark.start == x.start for mark in marks[index + 1:]
            ):
                disposition["boundary"] += 1
                continue
            intervening = [m for m in history if p.end < m.start < x.start]
            if len({m.start for m in intervening}) != len(intervening):
                disposition["tied intervening starts"] += 1
                continue
            if len(intervening) < 2:
                disposition["fewer than two intervening starts"] += 1
                continue
            a, b = intervening[-2:]
            if (a.focal != "0.0" or b.focal != "0.0" or a.end is None or b.end is None
                    or a.end >= b.start or b.end > x.start - margin):
                disposition["cue attribution or timing"] += 1
                continue
            if a.form not in FORMS[:-1] or b.form not in FORMS[:-1] or a.form == b.form:
                disposition["cue forms"] += 1
                continue
            if any(m.row in disputed or duplicate_at(m, history) for m in (p, a, b)):
                disposition["ambiguous prior mark"] += 1
                continue
            disposition["eligible before target quality"] += 1
            if not x.form:
                disposition["target type missing"] += 1
                continue
            if x.row in disputed or duplicate_at(x, history):
                disposition["ambiguous target"] += 1
                continue
            context = [m for m in history if p.start - 60 <= m.start < p.start
                       and m.form and m.end is not None and m.end <= p.start]
            activity = min(sum(m.focal == "0.0" for m in intervening), 4)
            cases.append(Case(x, p, a, b, x.start - p.end, activity,
                              Counter(m.form for m in context if m.focal == "1.0"),
                              Counter(m.form for m in context if m.focal == "0.0")))
    return cases, disposition


def keys(case):
    previous = case.previous.form
    interval = 0 if case.pause <= 5 else 1 if case.pause <= 10 else 2
    return (previous,), (previous, case.pair), (previous, case.pair, interval, case.activity)


def fit_baseline(cases):
    overall, table = Counter(), defaultdict(Counter)
    for case in cases:
        outcome = case.target.form
        overall[outcome] += 1
        for key in keys(case):
            table[key][outcome] += 1
    return overall, table


def baseline(case, fit):
    overall, table = fit
    probs = {form: (overall[form] + 1) / (sum(overall.values()) + len(FORMS)) for form in FORMS}
    for key in keys(case):
        counts = table.get(key, Counter())
        probs = {f: (counts[f] + 12 * probs[f]) / (sum(counts.values()) + 12) for f in FORMS}
    weighted = {f: probs[f] * (1 + case.wearers[f]) * math.sqrt(1 + case.others[f])
                for f in FORMS}
    normalizer = sum(weighted.values())
    return {f: (probs[f] + weighted[f] / normalizer) / 2 for f in FORMS}


def loss(case, probs, tilt):
    older, latest = case.older.form, case.latest.form
    if case.target.form not in (older, latest) or tilt == 0:
        return -math.log2(probs[case.target.form])
    ratio = math.exp(tilt) * probs[latest] / probs[older]
    share = ratio / (1 + ratio) if case.target.form == latest else 1 / (1 + ratio)
    return -math.log2((probs[older] + probs[latest]) * share)


def by_date(pairs):
    dates = defaultdict(list)
    for case, value in pairs:
        dates[case.target.date].append(value)
    return {date: mean(values) for date, values in dates.items()}


def forecast(cases, groups):
    scored = []
    for group in sorted({groups[c.target.date] for c in cases}):
        train = [c for c in cases if groups[c.target.date] != group]
        test = [c for c in cases if groups[c.target.date] == group]
        if not train:
            continue
        fit = fit_baseline(train)
        reference = [(c, baseline(c, fit)) for c in train]
        tilt = min(TILTS, key=lambda t: mean(by_date(
            (c, loss(c, p, t)) for c, p in reference).values()))
        for case in test:
            p = baseline(case, fit)
            scored.append((case, tilt, loss(case, p, 0), loss(case, p, tilt), loss(case, p, -tilt)))
    return scored


def gains(scored, column):
    return by_date((row[0], row[2] - row[column]) for row in scored)


def interval(date_gains, groups):
    blocks = defaultdict(list)
    for date, gain in sorted(date_gains.items()):
        blocks[groups[date]].append(gain)
    group_ids = list(blocks)
    rng = random.Random(20261222)
    samples = sorted(mean(v for g in rng.choices(group_ids, k=len(group_ids)) for v in blocks[g])
                     for _ in range(4000))
    return samples[100], samples[3899]


def summary(scored, cases, groups, disposition):
    if not scored:
        print("No scorable groups.", dict(disposition))
        return
    date_gain, reverse_gain = gains(scored, 3), gains(scored, 4)
    counts = Counter(row[0].target.date for row in scored)
    cells = defaultdict(set)
    for c, *_ in scored:
        cells[c.target.date, c.previous.form, c.pair].add(c.latest.form)
    matched = [c for c, *_ in scored if len(cells[c.target.date, c.previous.form, c.pair]) == 2]
    gain = mean(date_gain.values())
    contrast = mean(reverse_gain.values())
    ci = interval(date_gain, groups)
    largest = min(counts, key=lambda d: (-counts[d], d))
    reduced = gains(forecast([c for c in cases if c.target.date != largest], groups), 3)
    reduced = mean(reduced.values()) if reduced else math.nan
    num_groups = len({groups[date] for date in counts})
    matched_dates = len({c.target.date for c in matched})
    support = len(scored) >= 40 and len(counts) >= 5 and num_groups >= 3 and len(matched) >= 12 and matched_dates >= 3
    verdict = "insufficient contrast"
    if support:
        verdict = ("retire" if gain <= 0 else "candidate" if ci[0] > 0 and gain > contrast
                   and reduced > 0 else "inconclusive")
    print("Dispositions:", dict(disposition))
    print(f"Scored {len(scored)} / {len(cases)} across {len(counts)} dates in {num_groups} groups")
    print(f"Reverse-order cells: {len(matched)} starts across {matched_dates} dates")
    losses = [mean(by_date((r[0], r[i]) for r in scored).values()) for i in (2, 3, 4)]
    print("Losses baseline, order, reversed:", " ".join(f"{x:.6f}" for x in losses))
    print(f"Gain {gain:+.6f} bits, interval [{ci[0]:+.6f}, {ci[1]:+.6f}], reversed {contrast:+.6f}")
    print(f"Without {largest} ({counts[largest]} starts): {reduced:+.6f} bits")
    print("Date         N  older latest neither   gain       reversed   theta   group")
    for date in sorted(counts):
        rows = [r for r in scored if r[0].target.date == date]
        old = sum(c.target.form == c.older.form for c, *_ in rows)
        new = sum(c.target.form == c.latest.form for c, *_ in rows)
        print(f"{date} {len(rows):5} {old:6} {new:6} {len(rows)-old-new:7} "
              f"{date_gain[date]:+10.6f} {reverse_gain[date]:+10.6f} {rows[0][1]:6g}   {groups[date]}")
    print("Verdict:", verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--opportunities", type=Path, help="Optional private row-locator and loss table")
    args = parser.parse_args()
    streams, marks, groups = parse(args.input)
    disputed = disputed_rows(marks)
    for margin in (.5, 1.):
        print(f"End margin {margin:g} s")
        cases, counts = select(streams, disputed, margin)
        scored = forecast(cases, groups)
        summary(scored, cases, groups, counts)
        if margin == .5 and args.opportunities:
            with args.opportunities.open("w", newline="", encoding="utf-8") as handle:
                out = csv.writer(handle)
                out.writerow(("date", "p", "older", "latest", "x", "m0", "m1", "reversed", "miss"))
                for c, _, base, order, reverse in scored:
                    out.writerow((c.target.date, c.previous.row, c.older.row, c.latest.row, c.target.row,
                                  base, order, reverse, int(base <= order)))


if __name__ == "__main__":
    main()
