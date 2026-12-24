"""Replay the paired interruption attribution audit in paired-interruption-plan.md."""

import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median


INPUT_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = {
    "2014-04-29": ("sw119a", "sw119b"),
    "2015-03-19": ("sw078a", "sw078c"),
    "2015-03-31": ("sw090a", "sw090b"),
    "2015-04-01": ("sw091a", "sw091b"),
    "2016-05-12": ("sw133a", "sw133b"),
}
EPSILON = 1e-9
MARKS = ("both", "neither", "close only", "clear only")


@dataclass(frozen=True)
class Row:
    line: int
    tag: str
    rec: str
    role: str
    focal: int | None
    start: float
    duration: float | None
    total: int
    gaps: tuple
    times: tuple
    ipi: tuple


def number(raw):
    try:
        value = float(raw)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != INPUT_HASH:
        raise SystemExit("S19A does not match the frozen input pin.")
    allowed = {tag for pair in DATES.values() for tag in pair}
    streams = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, fields in enumerate(csv.DictReader(stream), 2):
            tag = fields["Tag"]
            if tag not in allowed:
                continue
            start = float(fields["TsTo"])
            total = int(fields["nClicks"])
            times, gaps = [start], []
            for k in range(1, min(total, 41)):
                gap = number(fields[f"ICI{k}"])
                if gap is None or gap <= 0:
                    break
                gaps.append(gap)
                times.append(times[-1] + gap)
            ipi = tuple(number(fields[f"IPI{k}"]) for k in range(1, 5))
            streams[tag].append(Row(
                line, tag, fields["REC"], fields["Whale"].strip(),
                {"1.0": 1, "0.0": 0}.get(fields["Focal"]), start,
                number(fields["Duration"]), total, tuple(gaps), tuple(times), ipi,
            ))
    return {tag: sorted(rows, key=lambda r: (r.start, r.line)) for tag, rows in streams.items()}


def similar(a, b, gaps):
    return (min(len(a.gaps), len(b.gaps)) >= gaps
            and all(abs(a.gaps[k] - b.gaps[k]) <= .001 + EPSILON for k in range(gaps)))


def calibration(left, right):
    possible = [(a, b) for a in left for b in right if similar(a, b, 3)]
    votes = Counter(round(b.start - a.start) for a, b in possible)
    if not votes:
        return None, []
    coarse = min(votes, key=lambda k: (-votes[k], k))
    nearby = [(a, b) for a, b in possible if abs(b.start - a.start - coarse) <= 1.5]
    left_degree = Counter(a for a, _ in nearby)
    right_degree = Counter(b for _, b in nearby)
    anchors = [(a, b) for a, b in nearby if left_degree[a] == right_degree[b] == 1]
    return coarse, anchors


def local_clock(row, coarse, anchors):
    earlier = [(a, b) for a, b in anchors
               if a.times[3] < row.start and a.start >= row.start - 600
               and b.start <= row.start + coarse - 2]
    earlier = sorted(earlier, key=lambda pair: (pair[0].start, pair[0].line))[-5:]
    if len(earlier) < 5:
        return None, earlier
    offsets = [b.start - a.start for a, b in earlier]
    return (median(offsets) if max(offsets) - min(offsets) <= .05 else None), earlier


def unique_copy(row, left, right, offset):
    def match(shift):
        hits = [b for b in right if abs(b.start - row.start - shift) <= .05
                and similar(row, b, 2)]
        if len(hits) != 1:
            return None
        b = hits[0]
        contenders = [a for a in left if abs(b.start - a.start - shift) <= .05
                      and similar(a, b, 2)]
        return b if contenders == [row] else None

    copy = match(offset)
    return copy if copy is not None and all(match(offset + d) == copy for d in (-.005, .005)) else None


def prefix_ipi(row):
    measurements = [x for x in row.ipi[:3] if x is not None and 0 < x < 65535]
    return median(measurements) if len(measurements) >= 2 else None


def split_sources(b, a, remote_b, remote_a):
    for wearer, entrant in ((b, a), (remote_b, remote_a)):
        if (wearer.focal is None or entrant.focal != 1 - wearer.focal
                or not wearer.role or not entrant.role or wearer.role == entrant.role):
            return False
        i, j = prefix_ipi(wearer), prefix_ipi(entrant)
        if i is None or j is None or abs(i - j) <= .10 + EPSILON:
            return False
    return True


def earliest_entry(rows, b, end):
    return next((r for r in rows if r != b and b.times[2] < r.start <= end), None)


def near(a, end):
    return a is not None and .005 - EPSILON <= end - a.start <= .025 + EPSILON


def clear(rows, b, end):
    return not any(abs(t - end) <= .03 + EPSILON
                   for r in rows if r != b for t in r.times)


def covered(rows, end, half_width):
    for r in rows:
        if end - 2 <= r.start <= end + half_width and len(r.times) < r.total:
            if r.duration is None or r.start + r.duration >= end - half_width:
                return False
    return any(end < r.start <= end + 30 for r in rows)


def fourth(rows, b, end, half_width):
    if not covered(rows, end, half_width):
        return "unresolved"
    if len(b.times) < 4 or abs(b.times[3] - end) > half_width + EPSILON:
        return "absent"
    if any(abs(t - b.times[3]) <= .002 + EPSILON for r in rows if r != b for t in r.times):
        return "unresolved"
    return "marked"


def qualified_recovery(row):
    p, q = prefix_ipi(row), row.ipi[3]
    return p is not None and q is not None and 0 < q < 65535 and abs(q - p) <= .10 + EPSILON


def prefix_period(row):
    if row.focal != 1 or len(row.gaps) < 2:
        return None
    a, b = row.gaps[:2]
    if min(a, b) < .03 or max(a, b) > .30 or max(a, b) > 1.20 * min(a, b) + EPSILON:
        return None
    return (a + b) / 2


def activity(rows, b):
    return min(2, sum(b.start - 3 <= r.start < b.start and r.role != b.role for r in rows))


def audit(wearer_stream, companion_stream, coarse, anchors, width, counts, notices):
    excerpts = defaultdict(list)
    for row in wearer_stream + companion_stream:
        excerpts[(row.tag, row.rec)].append(row)
    cases, controls = [], []
    for b in wearer_stream:
        period = prefix_period(b)
        if period is None:
            continue
        counts["stable focal prefix"] += 1
        offset, earlier = local_clock(b, coarse, anchors) if coarse is not None else (None, [])
        if offset is None:
            counts["local clock unresolved"] += 1
            continue
        counts["local clock resolved"] += 1
        remote = unique_copy(b, wearer_stream, companion_stream, offset)
        if remote is None or remote.focal != 0:
            counts["prefix link unresolved"] += 1
            continue
        counts["linked focal prefix"] += 1
        views = (b, remote)
        ends = tuple(row.times[2] + period for row in views)
        rows = tuple(excerpts[(r.tag, r.rec)] for r in views)
        entrants = tuple(earliest_entry(r, v, t) for r, v, t in zip(rows, views, ends))
        close = tuple(j for j in (0, 1) if near(entrants[j], ends[j]))
        clarity = tuple(clear(r, v, t) for r, v, t in zip(rows, views, ends))
        if not close and all(clarity):
            marks = tuple(fourth(r, v, t, width) for r, v, t in zip(rows, views, ends))
            if "unresolved" not in marks:
                controls.append((b, period, activity(rows[0], b), marks))
                counts["two-clear controls"] += 1
            else:
                counts["two-clear controls unresolved"] += 1
            continue
        if not close:
            counts["no qualifying near onset"] += 1
            continue
        counts["near onset on at least one view"] += 1
        if len(close) == 2:
            counts["near onset on both views"] += 1
        side = close[0]
        other_side = 1 - side
        cue = entrants[side]
        if side == 0:
            cue_remote = unique_copy(cue, wearer_stream, companion_stream, offset)
        else:
            cue_remote = unique_copy(cue, companion_stream, wearer_stream, -offset)
        witness = "anchors=" + ",".join(f"{a.line}/{c.line}" for a, c in earlier)
        detail = (f"B={b.line}/{remote.line} A={cue.line}/"
                  f"{cue_remote.line if cue_remote else '-'} close={views[side].tag} {witness}")
        if (cue_remote is None or cue_remote.rec != views[other_side].rec
                or (len(close) == 2 and entrants[other_side] != cue_remote)):
            counts["cue link unresolved"] += 1
            notices.append((detail, "cue link unresolved"))
            continue
        if not split_sources(views[side], cue, views[other_side], cue_remote):
            counts["cue source unresolved"] += 1
            notices.append((detail, "cue source unresolved"))
            continue
        counts["linked and source-screened cue"] += 1
        if len(close) == 2 or not clarity[other_side]:
            counts["no opposite clear view"] += 1
            notices.append((detail, "no opposite clear view"))
            continue
        counts["different-clearance source-screened pair"] += 1
        marks = tuple(fourth(r, v, t, width) for r, v, t in zip(rows, views, ends))
        ordered = (marks[side], marks[other_side])
        if ordered == ("absent", "marked") and not qualified_recovery(views[other_side]):
            ordered = ("absent", "unresolved")
        if "unresolved" in ordered:
            counts["fourth mark unresolved"] += 1
            notices.append((detail, "fourth mark unresolved"))
            continue
        label = dict(zip(
            (("marked", "marked"), ("absent", "absent"),
             ("marked", "absent"), ("absent", "marked")), MARKS,
        ))[ordered]
        counts[label] += 1
        notices.append((detail, label))
        cases.append((b, period, activity(rows[0], b), side, ordered))
    return cases, controls


def loss_difference(marks):
    return int(marks[0] == "absent") - int(marks[1] == "absent")


def compare(cases, controls):
    controls = list(controls)
    differences = []
    for row, period, activity_class, close_side, marks in cases:
        matches = [(abs(math.log(q / period)), r.line, i)
                   for i, (r, q, a, _) in enumerate(controls)
                   if r.tag == row.tag and a == activity_class
                   and max(period, q) <= 1.25 * min(period, q) + EPSILON]
        if not matches:
            continue
        _, _, index = min(matches)
        control, _, _, control_marks = controls.pop(index)
        ordered = (control_marks[close_side], control_marks[1 - close_side])
        differences.append((row.line, control.line, loss_difference(marks) - loss_difference(ordered)))
    return differences


def score(streams, width):
    date_scores, groups = {}, {}
    for date, (tag_a, tag_b) in DATES.items():
        counts, notices, matches = Counter(), [], []
        for a, b in ((tag_a, tag_b), (tag_b, tag_a)):
            coarse, anchors = calibration(streams[a], streams[b])
            print(f"{date} {a}/{b}: coarse offset {coarse} s, {len(anchors)} anchors")
            cases, controls = audit(streams[a], streams[b], coarse, anchors, width, counts, notices)
            matches.extend(compare(cases, controls))
        groups[date] = counts
        print(f"{date}: {dict(counts)}")
        for detail, result in notices:
            print(f"  {detail}: {result}")
        if matches:
            date_scores[date] = mean(d for _, _, d in matches)
            print(f"  matched {matches}; date contrast {date_scores[date]:+.6f}")
        else:
            print("  no matched comparisons")
        counts["matched"] = len(matches)
    totals = sum(groups.values(), Counter())
    print(f"Totals: {dict(totals)}")
    if date_scores:
        print("Equal-date contrast", mean(date_scores.values()))
        if len(date_scores) > 1:
            print("Date omissions", {omit: mean(v for d, v in date_scores.items() if d != omit)
                                     for omit in date_scores})
    if totals["matched"] < 10 or len(date_scores) < 3:
        print("Below the support floor; directional comparison inconclusive.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retagged_csv", type=Path)
    args = parser.parse_args()
    streams = read(args.retagged_csv)
    for width_ms in (5, 3, 7):
        print(f"Fourth window ±{width_ms} ms")
        score(streams, width_ms / 1000)


if __name__ == "__main__":
    main()
