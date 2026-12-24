"""Score signed returns against their opposite-delay mirror on fixed S08 rows."""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from pathlib import Path

SHA = "df9bb3ad9c0a4fda1c6528d88d6a89baadc62f6a77d3046cb6ea66c2b540ac7e"
DAYS = ("2017-07-16", "2017-07-31", "2017-09-18", "2017-10-28")


@dataclass(frozen=True)
class Call:
    line: int
    t: D
    delay: D
    marks: tuple


def load(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise SystemExit("Unexpected near-join table SHA-256")
    days = {day: [] for day in DAYS}
    with path.open(newline="", encoding="utf-8") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            gaps = tuple(D(x) for x in row["gaps_ms"].split())
            if len(gaps) < 2 or min(gaps) <= 0 or len(gaps) + 1 != int(row["clicks"]):
                raise ValueError(f"invalid call at CSV line {line}")
            marks = [D(row["start"])]
            for gap in gaps:
                marks.append(marks[-1] + gap / 1000)
            if row["encounter"] not in days:
                raise ValueError(f"unexpected encounter at CSV line {line}")
            days[row["encounter"]].append(Call(line, marks[0], D(row["delay_ms"]), tuple(marks)))
    return {day: sorted(rows, key=lambda c: (c.t, c.line)) for day, rows in days.items()}


def is_echo(old, new):
    if abs(old.delay - new.delay) < 1:
        return False
    offsets = {b - a for b in new.marks for a in old.marks}
    for delta in offsets:
        hit = sum(any(abs(mark - (earlier + delta)) <= D("0.0015") for earlier in old.marks)
                  for mark in new.marks)
        if hit >= 3 and 4 * hit >= 3 * min(len(new.marks), len(old.marks)):
            return True
    return False


def echo_screen(calls):
    flagged = set()
    widest = 0
    for i, new in enumerate(calls):
        prior = [old for old in calls[:i] if new.t - old.t <= 8]
        widest = max(widest, len(prior))
        if any(is_echo(old, new) for old in prior):
            flagged.add(new.line)
    return [c for c in calls if c.line not in flagged], flagged, widest


def candidate(rows, starts, t, a_delay, x, y):
    for row in rows:
        if not t < row.t <= t + 5:
            continue
        dx, dy = abs(row.delay - x), abs(row.delay - y)
        if min(dx, dy) >= 1:
            continue
        if starts[row.t] != 1 or max(dx, dy) > D("0.15") or abs(row.delay - a_delay) < 1:
            return "ambiguous", row.line
        return "valid", row.line
    return "absent", None


def analyze(rows):
    starts = Counter(c.t for c in rows)
    result = []
    for i in range(2, len(rows)):
        b0, b1, a = rows[i - 2:i + 1]
        if any(starts[c.t] != 1 for c in (b0, b1, a)):
            continue
        if not (0 < b1.t - b0.t <= 10 and 0 < a.t - b1.t <= 10):
            continue
        if b0.marks[2] >= b1.t or b1.marks[2] >= a.t:
            continue
        if i + 1 < len(rows) and rows[i + 1].t <= a.marks[2]:
            continue
        if abs(b0.delay - b1.delay) > D("0.15"):
            continue
        if any(abs(a.delay - b.delay) < 1 for b in (b0, b1)):
            continue
        observed, obs_line = candidate(rows[i + 1:], starts, a.marks[2], a.delay, b0.delay, b1.delay)
        mirror, mir_line = candidate(rows[i + 1:], starts, a.marks[2], a.delay, -b0.delay, -b1.delay)
        overlaps = any(abs(bi.delay + bj.delay) < 2 for bi in (b0, b1) for bj in (b0, b1))
        result.append({"b0": b0.line, "b1": b1.line, "a": a.line, "observed": observed,
                       "mirror": mirror, "observed_line": obs_line, "mirror_line": mir_line,
                       "overlap": overlaps})
    return result


def summarize(days, echo_enabled):
    by_day = {}
    all_cases = []
    maxima = {}
    echo_flags = {}
    for day in DAYS:
        original = days[day]
        if echo_enabled:
            rows, flagged, widest = echo_screen(original)
        else:
            rows, flagged, widest = original, set(), 0
        cases = analyze(rows)
        all_cases.extend((day, c) for c in cases)
        eligible = [c for c in cases if not c["overlap"]]
        paired = Counter((c["observed"], c["mirror"]) for c in eligible)
        obs_only = paired[("valid", "absent")] + paired[("valid", "ambiguous")]
        mir_only = paired[("absent", "valid")] + paired[("ambiguous", "valid")]
        by_day[day] = {
            "rows": len(original), "echo_flags": len(flagged), "max_prior_rows_8s": widest,
            "prefixes": len(cases), "overlap_excluded": len(cases) - len(eligible),
            "eligible": len(eligible),
            "observed": dict(Counter(c["observed"] for c in eligible)),
            "mirror": dict(Counter(c["mirror"] for c in eligible)),
            "paired": {f"{a}/{b}": n for (a, b), n in sorted(paired.items())},
            "observed_only": obs_only, "mirror_only": mir_only,
            "observed_rate": sum(c["observed"] == "valid" for c in eligible) / len(eligible) if eligible else None,
            "mirror_rate": sum(c["mirror"] == "valid" for c in eligible) / len(eligible) if eligible else None,
        }
        maxima[day] = widest
        echo_flags[day] = len(flagged)
    active = [d for d in DAYS if by_day[d]["eligible"]]
    diffs = [by_day[d]["observed_rate"] - by_day[d]["mirror_rate"] for d in active]
    equal = sum(diffs) / len(diffs) if diffs else None
    loo = [sum(x for j, x in enumerate(diffs) if j != i) / (len(diffs) - 1)
           for i in range(len(diffs)) if len(diffs) > 1]
    total_paired = Counter()
    for day, c in all_cases:
        if not c["overlap"]:
            total_paired[(c["observed"], c["mirror"])] += 1
    observed_only = total_paired[("valid", "absent")] + total_paired[("valid", "ambiguous")]
    mirror_only = total_paired[("absent", "valid")] + total_paired[("ambiguous", "valid")]
    eligible_n = sum(by_day[d]["eligible"] for d in DAYS)
    net_excess = observed_only - mirror_only
    largest_share = (max((by_day[d]["observed_only"] - by_day[d]["mirror_only"] for d in DAYS), default=0)
                     / net_excess if net_excess > 0 else None)
    support = eligible_n >= 10 and len(active) >= 3
    positive_dates = sum(x > 0 for x in diffs)
    pattern = bool(echo_enabled and support and equal > 0 and observed_only > mirror_only and positive_dates >= 3)
    verdict = ("exploratory pattern present" if pattern else
               "sensitivity only" if not echo_enabled else
               "inconclusive" if not support else "specificity pattern not supported")
    return {
        "screen": "echo-filtered" if echo_enabled else "no-echo-filter",
        "dates": by_day, "eligible_dates": len(active), "eligible_total": eligible_n,
        "date_equal_observed_minus_mirror": equal,
        "date_differences": dict(zip(active, diffs)),
        "leave_one_date_out_range": [min(loo), max(loo)] if loo else None,
        "observed_only": observed_only, "mirror_only": mirror_only,
        "largest_date_share_of_net_excess": largest_share,
        "positive_dates": positive_dates, "pattern_gate": pattern, "verdict": verdict,
    }, all_cases


def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit("usage: run.py near-join-calls.csv [--cases]")
    days = load(Path(sys.argv[1]))
    outputs = []
    cases_out = []
    for echo_enabled in (True, False):
        output, cases = summarize(days, echo_enabled)
        outputs.append(output)
        if len(sys.argv) == 3:
            cases_out.extend({"date": day, **case} for day, case in cases)
    print(json.dumps(outputs, indent=2, sort_keys=True))
    if cases_out:
        print("CASES " + json.dumps(cases_out, sort_keys=True))


if __name__ == "__main__":
    main()
