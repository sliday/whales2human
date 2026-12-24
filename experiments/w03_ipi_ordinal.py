"""One-entry IPI median sensitivity for the fixed W03 roster.

Usage: python -I experiments/w03_ipi_ordinal.py S01.csv S19A.csv report.json
The report contains derived classes and row locators, never source IPI values.
"""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ROSTER = Path(__file__).with_name("paired-starts.csv")


def check_sha(path, expected):
    actual = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if actual != expected:
        raise SystemExit(f"Unexpected SHA-256 for {path}: {actual}")


def read_rows(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def median(values):
    ordered = sorted(values)
    n = len(ordered)
    if n == 0:
        return None
    if n % 2:
        return ordered[n // 2]
    return (ordered[n // 2 - 1] + ordered[n // 2]) / 2


def voice_class(a, b):
    delta = abs(a - b)
    if delta > Fraction(1, 10):
        return "distinct"
    if delta <= Fraction(1, 20):
        return "same"
    return "ambiguous"


def coda_ipis(row):
    values = {}
    for ordinal in range(1, 41):
        raw = row.get(f"IPI{ordinal}", "").strip()
        if not raw:
            continue
        value = Decimal(raw)
        if value == 0 or value == Decimal(65535):
            continue
        # W03's pinned S19A IPIs are rounded exports of 120 samples per ms.
        scaled = value * 120
        ticks = round(scaled)
        half_written_unit = Decimal("0.5").scaleb(value.as_tuple().exponent)
        if abs(scaled - ticks) > half_written_unit * 120:
            raise ValueError("W03 IPI is outside the rounding tolerance of the 120 kHz grid")
        values[ordinal] = Fraction(ticks, 120)
    return values


def max_gap_difference_ms(a, b):
    count = min(int(a["nClicks"]) - 1, int(b["nClicks"]) - 1)
    if count < 1:
        return None
    return max(
        abs(Decimal(a[f"ICI{i}"]) - Decimal(b[f"ICI{i}"])) * Decimal(1000)
        for i in range(1, count + 1)
    )


def build_report(s01_path, s19_path):
    check_sha(s01_path, S01_SHA)
    check_sha(s19_path, S19A_SHA)
    s01_by_line = {line: row for line, row in enumerate(read_rows(s01_path), start=2)}

    s19_index = defaultdict(list)
    for row in read_rows(s19_path):
        s19_index[(row["REC"], round(float(row["TsTo"]), 3))].append(row)

    def joined(line):
        src = s01_by_line[line]
        candidates = s19_index.get((src["REC"], round(float(src["TsTo"]), 3)), [])
        return src, candidates[0] if len(candidates) == 1 else None

    report = []
    for index, opportunity in enumerate(read_rows(ROSTER), start=1):
        item = {
            "opportunity": index,
            "date": opportunity["date"],
            "recording": opportunity["recording"],
            "earlier": opportunity["earlier"],
            "later": opportunity["later"],
        }
        if not (opportunity["earlier"].isdigit() and opportunity["later"].isdigit()):
            item.update(status="abstain", reason="S04 IPI source absent")
            report.append(item)
            continue

        a_src, a_row = joined(int(opportunity["earlier"]))
        b_src, b_row = joined(int(opportunity["later"]))
        if a_row is None or b_row is None:
            missing = []
            if a_row is None:
                missing.append("earlier")
            if b_row is None:
                missing.append("later")
            item.update(status="abstain", reason="non-unique or missing S19A join: " + ",".join(missing))
            report.append(item)
            continue

        a = coda_ipis(a_row)
        b = coda_ipis(b_row)
        click_count_matches = {
            "earlier": int(a_src["nClicks"]) == int(a_row["nClicks"]),
            "later": int(b_src["nClicks"]) == int(b_row["nClicks"]),
        }
        if not a or not b:
            missing = ",".join(side for side, values in (("earlier", a), ("later", b)) if not values)
            item.update(status="abstain", reason="no valid IPI: " + missing)
            report.append(item)
            continue

        a_med, b_med = median(list(a.values())), median(list(b.values()))
        base = voice_class(a_med, b_med)
        gap_ms = max_gap_difference_ms(a_src, b_src)
        base_echo = base == "same" and gap_ms is not None and gap_ms < Decimal(2)
        sides = {}
        changes = []
        untestable_sides = []
        for side, values in (("earlier", a), ("later", b)):
            eligible = len(values) >= 4
            deletion_rows = []
            if eligible:
                for ordinal in sorted(values):
                    reduced = dict(values)
                    del reduced[ordinal]
                    after = voice_class(median(list(reduced.values())), b_med) if side == "earlier" else voice_class(a_med, median(list(reduced.values())))
                    echo_after = after == "same" and gap_ms is not None and gap_ms < Decimal(2)
                    deletion_rows.append({"ordinal": ordinal, "class": after, "changed": after != base, "echo_like": echo_after})
                    if after != base:
                        changes.append({"side": side, "ordinal": ordinal, "class": after})
            else:
                untestable_sides.append(side)
            sides[side] = {
                "valid_n": len(values),
                "eligible_deletions": len(deletion_rows),
                "untestable_deletions": 0 if eligible else len(values),
                "deletions": deletion_rows,
            }

        paired = []
        if len(a) >= 4 and len(b) >= 4:
            for ordinal in sorted(set(a) & set(b)):
                aa = dict(a)
                bb = dict(b)
                del aa[ordinal]
                del bb[ordinal]
                paired.append({
                    "ordinal": ordinal,
                    "earlier_class": voice_class(median(list(aa.values())), b_med),
                    "later_class": voice_class(a_med, median(list(bb.values()))),
                })

        sensitivity = "sensitive" if changes else ("untestable" if untestable_sides else "stable_one_deletion")
        item.update(
            status="scored",
            posthoc_nclick_match=click_count_matches,
            posthoc_nclick_retained=all(click_count_matches.values()),
            baseline_class=base,
            baseline_echo_like=base_echo,
            sides=sides,
            paired_ordinal_control=paired,
            transitions=changes,
            breakpoint=1 if changes else "not_reached_by_one_deletion",
            sensitivity=sensitivity,
        )
        report.append(item)
    return report


def main(argv):
    if len(argv) != 4:
        raise SystemExit("usage: w03_ipi_ordinal.py S01.csv S19A.csv report.json")
    report = build_report(argv[1], argv[2])
    Path(argv[3]).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    scored = sum(x["status"] == "scored" for x in report)
    abstained = len(report) - scored
    sensitive = sum(x.get("sensitivity") == "sensitive" for x in report)
    stable = sum(x.get("sensitivity") == "stable_one_deletion" for x in report)
    untestable = sum(x.get("sensitivity") == "untestable" for x in report)
    print(f"opportunities={len(report)} scored={scored} abstained={abstained} sensitive={sensitive} stable={stable} untestable={untestable}")
    for item in report:
        if item["status"] == "scored":
            print(f"{item['opportunity']:02d} rows={item['earlier']}/{item['later']} baseline={item['baseline_class']} sensitivity={item['sensitivity']} eligible={sum(s['eligible_deletions'] for s in item['sides'].values())} transitions={len(item['transitions'])}")
        else:
            print(f"{item['opportunity']:02d} rows={item['earlier']}/{item['later']} abstain={item['reason']}")
    decisive = [x for x in report if (x["earlier"], x["later"]) in (("1784", "1785"), ("1917", "1918"))]
    if any(x.get("status") != "scored" for x in decisive):
        gate = "NOT_MET_MISSING_OR_UNTESTABLE"
    elif any(x.get("baseline_class") != "distinct" for x in decisive):
        gate = "NOT_MET_BASELINE_NOT_BOTH_DISTINCT"
    elif any(x.get("sensitivity") != "stable_one_deletion" for x in decisive):
        gate = "NOT_MET_ORDINAL_CHANGE"
    else:
        gate = "PASS_ONE_DELETION"
    print("planned_two_distinct_gate=" + gate)
    scored_rows = [x for x in report if x["status"] == "scored"]
    retained = [x for x in scored_rows if x["posthoc_nclick_retained"]]
    excluded = [x for x in scored_rows if not x["posthoc_nclick_retained"]]
    classes = {label: sum(x["baseline_class"] == label for x in retained) for label in ("distinct", "same", "ambiguous")}
    print(f"posthoc_nclick_match all_rows={len(report)} original_abstentions={len(report)-len(scored_rows)} retained={len(retained)} excluded={len(excluded)} classes={classes}")
    for item in excluded:
        print(f"posthoc_nclick_excluded rows={item['earlier']}/{item['later']} class={item['baseline_class']} matches={item['posthoc_nclick_match']}")
    posthoc_transitions = sum(len(x["transitions"]) for x in retained)
    retained_deletions = sum(sum(side["eligible_deletions"] for side in x["sides"].values()) for x in retained)
    print(f"posthoc_nclick_retained_eligible_deletions={retained_deletions}")
    print(f"posthoc_nclick_retained_transitions={posthoc_transitions}")
    for item in decisive:
        print(f"posthoc_decisive rows={item['earlier']}/{item['later']} retained={item.get('posthoc_nclick_retained')} baseline={item.get('baseline_class')} transitions={len(item.get('transitions', []))}")


if __name__ == "__main__":
    main(sys.argv)
