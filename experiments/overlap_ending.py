"""T-42. Compare coda endings after another role enters with matched controls.

The frozen rules are in overlap-ending-plan.md. Only Python's standard library
is required. Source CSVs remain outside the checkout and are checked by SHA-256.
"""
import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from itertools import product
from pathlib import Path

HASHES = {
    "dominica": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "birth": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}
PRIMARY_TAGS = {
    "2014-04-16": "sw106a",
    "2014-04-24": "sw114a",
    "2014-04-29": "sw119a",
    "2015-03-02": "sw061b",
    "2015-03-19": "sw078a",
    "2015-03-26": "sw085a",
    "2015-03-31": "sw090a",
}
DATE_BY_TAG = {tag: date for date, tag in PRIMARY_TAGS.items()}
HERE = Path(__file__).resolve().parent
MAY_ROLE_EXCLUSIONS = {"sw140b_Coda_27", "sw143a_Coda_8"}


@dataclass(frozen=True)
class Call:
    row: int
    date: str
    recording: str
    role: str
    onset: Decimal
    gaps: tuple[Decimal, ...]
    times: tuple[Decimal, ...]

    @property
    def clicks(self):
        return len(self.times)


@dataclass(frozen=True)
class Opportunity:
    call: Call
    k: int
    elapsed: Decimal
    pace: Decimal
    duration: Decimal
    entry: Call | None

    @property
    def start(self):
        return self.call.times[self.k - 1]

    @property
    def end(self):
        return self.call.times[self.k]

    @property
    def outcome(self):
        return int(self.call.clicks - self.k <= 2)

    @property
    def cue_offset(self):
        if self.entry is None:
            raise ValueError("A control has no exposed cue offset")
        return self.entry.onset - self.start


@dataclass(frozen=True)
class Match:
    exposed: Opportunity
    controls: tuple[Opportunity, ...]

    @property
    def expected(self):
        return Fraction(sum(control.outcome for control in self.controls), len(self.controls))


def midpoint_median(values):
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def load_calls(source, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[source]:
        raise ValueError(f"{path.name} differs from the release in SOURCES.md")
    counts = Counter()
    calls = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), start=2):
            if source == "dominica":
                recording = row["REC"]
                tag = recording[:6]
                if tag not in DATE_BY_TAG:
                    continue
                counts["primary_rows"] += 1
                date = DATE_BY_TAG[tag]
                role = row["Whale"].strip()
                onset = Decimal(row["TsTo"])
                declared = int(row["nClicks"])
                raw = [row[f"ICI{i}"] for i in range(1, declared)]
            else:
                recording = row["Recording"].strip()
                date = "2023-07-08"
                role = row["SegmentWhale"].strip()
                onset = Decimal(row["TfS"])
                counts["primary_rows"] += 1
                raw = [row[f"ICI{i}"] for i in range(1, 40)]
                while raw and (not raw[-1].strip() or Decimal(raw[-1]) == 0):
                    raw.pop()
            if not role or not recording:
                counts["missing_role_or_recording"] += 1
                continue
            try:
                gaps = tuple(Decimal(value) for value in raw)
            except Exception as error:
                raise ValueError(f"Invalid ICI at source row {number}") from error
            if len(gaps) < 2:
                counts["fewer_than_three_clicks"] += 1
                continue
            if any(gap <= 0 for gap in gaps):
                counts["nonpositive_internal_gap"] += 1
                continue
            times = [onset]
            for gap in gaps:
                times.append(times[-1] + gap)
            calls.append(Call(number, date, recording, role, onset, gaps, tuple(times)))
            counts["usable_calls"] += 1
    return calls, counts


def load_may(folder):
    import xlrd

    counts = Counter()
    calls = []
    manifest = HERE / "inputs.sha256"
    entries = []
    for line in manifest.read_text().splitlines():
        checksum, name = line.split(maxsplit=1)
        if name.startswith("S04/") and name.endswith(".xls"):
            entries.append((checksum, name))
    for checksum, name in sorted(entries):
        path = folder / Path(name).name
        if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
            raise ValueError(f"{path.name} differs from the release in SOURCES.md")
        counts["launch_sheets"] += 1
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        roles = sheet.col_values(1)[1:]
        if path.stem in MAY_ROLE_EXCLUSIONS or not set(roles) <= {0, 1}:
            counts["excluded_role_screen_sheets"] += 1
            counts["excluded_sheet_rows"] += sheet.nrows - 1
            continue
        counts["usable_sheets"] += 1
        date = "2018-05-23" if path.stem.startswith("sw143") else "2018-05-20"
        for index in range(1, sheet.nrows):
            row = sheet.row_values(index)
            counts["primary_rows"] += 1
            times = tuple(Decimal(str(value)) for value in row[4:] if value != "")
            if len(times) < 3:
                counts["fewer_than_three_clicks"] += 1
                continue
            gaps = tuple(later - earlier for earlier, later in zip(times, times[1:]))
            if any(gap <= 0 for gap in gaps):
                counts["nonpositive_internal_gap"] += 1
                continue
            calls.append(Call(
                row=index + 1,
                date=date,
                recording=path.stem,
                role=str(int(row[1])),
                onset=times[0],
                gaps=gaps,
                times=times,
            ))
            counts["usable_calls"] += 1
    return calls, counts


def opportunities(calls, counts, tie_resolution=Decimal(0)):
    by_recording = defaultdict(list)
    for call in calls:
        by_recording[call.recording].append(call)
    exposed = []
    controls = []
    for recording, group in by_recording.items():
        group.sort(key=lambda call: (call.onset, call.row))
        onsets = [call.onset for call in group]
        for call in group:
            if call.clicks < 4:
                continue
            counts["focal_calls"] += 1
            candidates = []
            for k in range(3, call.clicks):
                start, end = call.times[k - 1], call.times[k]
                index = bisect_right(onsets, start)
                entry = None
                while index < len(group) and group[index].onset < end:
                    other = group[index]
                    if other.role != call.role and other.clicks >= 3:
                        if (other.onset - start <= tie_resolution
                                or end - other.onset <= tie_resolution):
                            counts["timing_tie_candidates"] += 1
                            index += 1
                            continue
                        entry = other
                        break
                    index += 1
                candidates.append(Opportunity(
                    call=call,
                    k=k,
                    elapsed=start - call.onset,
                    pace=midpoint_median(call.gaps[:k - 1]),
                    duration=end - start,
                    entry=entry,
                ))
            first_exposed = next((gap for gap in candidates if gap.entry is not None), None)
            if first_exposed is not None:
                exposed.append(first_exposed)
                controls.extend(gap for gap in candidates if gap.k < first_exposed.k)
            else:
                controls.extend(candidates)
    counts["exposed_before_matching"] = len(exposed)
    counts["unmatched_control_gaps"] = len(controls)
    return exposed, controls


def match(exposed, controls, counts):
    index = defaultdict(list)
    for control in controls:
        key = (control.call.recording, control.call.role, control.k)
        index[key].append(control)
    matches = []
    abstained = []
    for event in exposed:
        key = (event.call.recording, event.call.role, event.k)
        candidates = [
            control for control in index[key]
            if abs(control.elapsed - event.elapsed) <= Decimal("0.1")
            and abs(control.pace - event.pace) <= Decimal("0.01")
            and control.duration >= event.cue_offset
        ]
        candidates.sort(key=lambda control: (
            abs(control.elapsed - event.elapsed)
            + 4 * abs(control.pace - event.pace),
            control.call.row,
        ))
        if candidates:
            matches.append(Match(event, tuple(candidates[:3])))
        else:
            abstained.append(event)
    counts["matched_exposed"] = len(matches)
    counts["abstained_no_control"] = len(abstained)
    return matches, abstained


def summarize(matches, source):
    total = len(matches)
    hits = sum(match.exposed.outcome for match in matches)
    expected = sum((match.expected for match in matches), Fraction(0))
    difference = Fraction(hits) - expected
    by_date = defaultdict(list)
    for item in matches:
        by_date[item.exposed.call.date].append(item)
    dates = {}
    for date, group in sorted(by_date.items()):
        date_hits = sum(item.exposed.outcome for item in group)
        date_expected = sum((item.expected for item in group), Fraction(0))
        dates[date] = {
            "n": len(group),
            "hits": date_hits,
            "expected": date_expected,
            "difference": Fraction(date_hits) - date_expected,
        }
    leave_one_out = {}
    for date, group in dates.items():
        remaining = total - group["n"]
        leave_one_out[date] = (
            (difference - group["difference"]) / remaining if remaining else None
        )
    date_differences = [group["difference"] for group in dates.values()]
    favorable = 0
    for signs in product((-1, 1), repeat=len(date_differences)):
        if sum((sign * value for sign, value in zip(signs, date_differences)), Fraction(0)) >= difference:
            favorable += 1
    sign_flip_p = Fraction(favorable, 1 << len(date_differences)) if date_differences else Fraction(1)
    advantage = difference / total if total else Fraction(0)
    candidate = (
        total >= 30
        and len(dates) >= 3
        and advantage >= Fraction(1, 10)
        and all(value is not None and value > 0 for value in leave_one_out.values())
        and sign_flip_p < Fraction(1, 20)
    )
    if source == "may":
        if advantage <= 0:
            verdict = "failed_transfer"
        elif total >= 10 and all(group["difference"] > 0 for group in dates.values()):
            verdict = "directionally_consistent"
        else:
            verdict = "inconclusive"
    else:
        verdict = "candidate" if candidate else ("failed" if advantage <= 0 else "inconclusive")
    return {
        "n": total,
        "hits": hits,
        "expected": expected,
        "advantage": advantage,
        "dates": dates,
        "leave_one_out": leave_one_out,
        "sign_flip_p": sign_flip_p,
        "verdict": verdict,
    }


def print_report(source, counts, exposed, controls, matches, abstained, details):
    result = summarize(matches, source)
    print(f"Source: {source}; usable calls: {counts['usable_calls']}; focal calls: {counts['focal_calls']}")
    print(f"Exposed: {len(exposed)}; matched: {result['n']}; abstained: {len(abstained)}")
    print("Exclusions: " + ", ".join(f"{key}={value}" for key, value in sorted(counts.items())))
    exposed_hits = sum(event.outcome for event in exposed)
    control_hits = sum(control.outcome for control in controls)
    unmatched_exposed = Fraction(exposed_hits, len(exposed)) if exposed else Fraction(0)
    unmatched_control = Fraction(control_hits, len(controls)) if controls else Fraction(0)
    print(
        f"Unmatched secondary: {exposed_hits}/{len(exposed)} ({float(unmatched_exposed):.4f}) "
        f"vs {control_hits}/{len(controls)} ({float(unmatched_control):.4f})"
    )
    print(
        f"Matched primary: {result['hits']}/{result['n']} vs {float(result['expected']):.4f} expected; "
        f"advantage={float(result['advantage']):+.6f}; sign-flip p={float(result['sign_flip_p']):.6f}; "
        f"verdict={result['verdict']}"
    )
    for date, group in result["dates"].items():
        fraction = group["difference"] / group["n"]
        loo = result["leave_one_out"][date]
        loo_text = "NA" if loo is None else f"{float(loo):+.6f}"
        print(
            f"  {date}: {group['hits']}/{group['n']} vs {float(group['expected']):.4f}; "
            f"advantage={float(fraction):+.6f}; leave-out={loo_text}"
        )
    if details:
        print("Matched exposed rows (HIT/MISS; focal; entering; k; outcome; expected; controls):")
        for item in matches:
            event = item.exposed
            control_text = ",".join(
                f"{control.call.row}:{control.outcome}" for control in item.controls
            )
            label = "HIT" if event.outcome else "MISS"
            print(
                f"  {label} {event.call.row}; {event.entry.row}; {event.k}; {event.outcome}; "
                f"{float(item.expected):.6f}; {control_text}"
            )
        print("Abstained exposed rows (focal; entering; k):")
        for event in abstained:
            print(f"  {event.call.row}; {event.entry.row}; {event.k}")


def write_matches(path, source, matches):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow([
            "source", "date", "recording", "focal_row", "entering_row", "k",
            "early_ending", "expected_numerator", "expected_denominator",
            "control_rows", "control_outcomes",
        ])
        for item in matches:
            event = item.exposed
            writer.writerow([
                source,
                event.call.date,
                event.call.recording,
                event.call.row,
                event.entry.row,
                event.k,
                event.outcome,
                item.expected.numerator,
                item.expected.denominator,
                ";".join(str(control.call.row) for control in item.controls),
                ";".join(str(control.outcome) for control in item.controls),
            ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--dominica", type=Path)
    inputs.add_argument("--birth", type=Path)
    inputs.add_argument("--may", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--csv", type=Path, help="Write every matched row and its controls")
    parser.add_argument("--tie-resolution-ms", type=Decimal, default=Decimal(0),
                        help="Treat entries this close to either gap edge as timing ties")
    args = parser.parse_args()
    if args.tie_resolution_ms < 0:
        parser.error("--tie-resolution-ms must be nonnegative")
    source = "dominica" if args.dominica else ("birth" if args.birth else "may")
    path = args.dominica or args.birth or args.may
    calls, counts = load_may(path) if source == "may" else load_calls(source, path)
    if args.tie_resolution_ms:
        print(f"Timing-tie sensitivity: {args.tie_resolution_ms} ms from either gap edge")
    exposed, controls = opportunities(
        calls, counts, args.tie_resolution_ms / Decimal(1000))
    matches, abstained = match(exposed, controls, counts)
    print_report(source, counts, exposed, controls, matches, abstained, args.details)
    if args.csv:
        write_matches(args.csv, source, matches)


if __name__ == "__main__":
    main()
