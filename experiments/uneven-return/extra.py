"""Post hoc replay of @abarsegov's earlier-A control in PR #1887."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

DATES = dict(zip(
    "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
    "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split(),
))
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


class Opening(NamedTuple):
    start: Q
    role: int
    third: Q | None
    u: Q | None


def opening(row):
    t = Q(row["TsTo"])
    role = int(row["Whale"]) if row["Whale"].isdigit() else 0
    if int(row["nClicks"]) >= 3:
        x, y = Q(row["ICI1"]), Q(row["ICI2"])
        if min(x, y) > 0:
            return Opening(t, role, t + x + y, abs(x-y)/(x+y))
    return Opening(t, role, None, None)


def errors(calls, counts):
    calls.sort(key=lambda c: c.start)
    times = Counter(c.start for c in calls)
    for i, (first, last, a) in enumerate(zip(calls, calls[1:], calls[2:]), 2):
        if not (first.role == last.role != a.role and first.role > 0 and a.role > 0):
            continue
        if any(times[c.start] != 1 or c.u is None for c in (first, last, a)):
            continue
        if not (first.third < last.start <= first.start+10 and last.third < a.start <= last.start+10):
            continue
        after = calls[i+1:]
        if after and after[0].start <= a.third:
            continue
        # Earlier A needs a unique start and a completed prefix. No B return required.
        prior = [c.u for c in calls[:i] if c.role == a.role and c.u is not None
                 and times[c.start] == 1 and c.third < a.start]
        counts["decisions"] += 1
        counts["prior"] += bool(prior)
        target = next((c for c in after if c.role == first.role), None)
        if target is None or target.start > a.third+5 or target.u is None or times[target.start] != 1:
            continue
        history = (first.u + last.u)/2
        cues = (a.u, median(prior) if prior else history, prior[-1] if prior else history, history)
        yield bool(prior), tuple(abs((3*history + u)/4 - target.u) for u in cues)


def summarize(label, by_date):
    daily = [tuple(map(mean, zip(*cases))) for cases in by_date.values()]
    estimate = tuple(map(mean, zip(*daily)))
    n = sum(map(len, by_date.values()))
    print(label, len(daily), n, *(f"{float(v):.8f}" for v in estimate))
    return (n, *(f"{float(v):.5f}" for v in estimate))


def main(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Expected the S01 dialogues CSV pinned in plan.md")
    recordings = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["REC"][:6] in DATES:
                recordings[row["REC"]].append(opening(row))
    full, matched = defaultdict(list), defaultdict(list)
    counts = Counter()
    for name, calls in recordings.items():
        day = DATES[name[:6]]
        for available, losses in errors(calls, counts):
            full[day].append(losses)
            if available:
                matched[day].append(losses)
    print("Decisions with earlier A", counts["prior"], "of", counts["decisions"])
    print("sample dates returns current_A median_earlier_A latest_earlier_A B_history")
    for day in sorted(matched):
        summarize(day, {day: matched[day]})
    multiple = {day: cases for day, cases in matched.items() if len(cases) > 1}
    observed = (summarize("Earlier A present", matched),
                summarize("Multiple matched returns", multiple),
                summarize("All with B fallback", full))
    wins = sum(c < m for rows in matched.values() for c, m, *_ in rows)
    ties = sum(c == m for rows in matched.values() for c, m, *_ in rows)
    print("Current A vs earlier median, individual wins and ties", wins, ties)
    margins = [mean(c - m for c, m, *_ in cases) for cases in matched.values()]
    omit = [(sum(margins)-v)/(len(margins)-1) for v in margins]
    print("Omit one matched date, current minus earlier median",
          f"{float(min(omit)):.8f}", f"{float(max(omit)):.8f}")
    assert min(omit) > 0 and (counts["prior"], counts["decisions"]) == (110, 140)
    assert set(full) == set(matched) == set(DATES.values())
    assert set(matched) - set(multiple) == {"2014-04-16", "2014-04-24", "2014-04-29"}
    assert wins == 47 and observed == (
        (75, "0.02579", "0.02082", "0.02109", "0.02608"),
        (72, "0.02673", "0.02770", "0.02614", "0.03083"),
        (90, "0.02558", "0.02233", "0.02279", "0.02723"),
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
