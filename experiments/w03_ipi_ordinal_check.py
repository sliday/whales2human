"""Independent check of w03_ipi_ordinal.py; does not import that program."""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path

EXPECTED = {
    "s01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "s19": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
ROSTER = Path(__file__).with_name("paired-starts.csv")
THOUSANDTH = Decimal("0.001")


def csv_rows(path):
    f = Path(path).open("r", newline="", encoding="utf-8-sig")
    try:
        return list(csv.DictReader(f))
    finally:
        f.close()


def digest(path):
    sha = hashlib.sha256()
    with Path(path).open("rb") as f:
        while True:
            block = f.read(1024 * 1024)
            if not block:
                break
            sha.update(block)
    return sha.hexdigest()


def key(row):
    stamp = Decimal(row["TsTo"]).quantize(THOUSANDTH, rounding=ROUND_HALF_EVEN)
    return row["REC"], stamp


def valid_ipis(row):
    out = {}
    for name, raw in row.items():
        if not name.startswith("IPI") or not name[3:].isdigit() or not raw.strip():
            continue
        value = Decimal(raw)
        if value not in (Decimal(0), Decimal(65535)):
            scaled = value * 120
            sample = scaled.to_integral_value(rounding=ROUND_HALF_EVEN)
            half_written_unit = Decimal("0.5").scaleb(value.as_tuple().exponent)
            if abs(scaled - sample) > half_written_unit * 120:
                raise ValueError("W03 IPI is outside the rounding tolerance of the 120 kHz grid")
            out[int(name[3:])] = int(sample)
    return out


def middle(values):
    values = sorted(values)
    if not values:
        return None
    left = values[(len(values) - 1) // 2]
    right = values[len(values) // 2]
    # The sum gives the median in half-sample units.
    return left + right


def label(distance):
    if distance > 24:
        return "distinct"
    elif distance <= 12:
        return "same"
    return "ambiguous"


def run(paths):
    s01_path, s19_path, primary_path = paths
    if digest(s01_path) != EXPECTED["s01"] or digest(s19_path) != EXPECTED["s19"]:
        raise SystemExit("pinned input digest mismatch")
    s01 = {i: r for i, r in enumerate(csv_rows(s01_path), start=2)}
    by_key = defaultdict(list)
    for r in csv_rows(s19_path):
        by_key[key(r)].append(r)
    roster = csv_rows(ROSTER)
    expected = []

    for serial, pair in enumerate(roster, 1):
        row = {k: pair[k] for k in ("date", "recording", "earlier", "later")}
        row["opportunity"] = serial
        if not pair["earlier"].isdecimal() or not pair["later"].isdecimal():
            row.update(status="abstain", reason="S04 IPI source absent")
            expected.append(row)
            continue

        source_rows, tag_rows = [], []
        for loc in (int(pair["earlier"]), int(pair["later"])):
            source = s01[loc]
            source_rows.append(source)
            match = by_key.get(key(source), [])
            tag_rows.append(match[0] if len(match) == 1 else None)
        if None in tag_rows:
            sides = ["earlier", "later"]
            absent = [sides[i] for i in range(2) if tag_rows[i] is None]
            row.update(status="abstain", reason="non-unique or missing S19A join: " + ",".join(absent))
            expected.append(row)
            continue

        data = [valid_ipis(x) for x in tag_rows]
        click_count_matches = {
            "earlier": int(source_rows[0]["nClicks"]) == int(tag_rows[0]["nClicks"]),
            "later": int(source_rows[1]["nClicks"]) == int(tag_rows[1]["nClicks"]),
        }
        if any(not x for x in data):
            absent = [("earlier", "later")[i] for i, x in enumerate(data) if not x]
            row.update(status="abstain", reason="no valid IPI: " + ",".join(absent))
            expected.append(row)
            continue

        centers = [middle(list(x.values())) for x in data]
        center_label = label(abs(centers[0] - centers[1]))
        n_gaps = min(int(source_rows[0]["nClicks"]), int(source_rows[1]["nClicks"])) - 1
        gap_ok = n_gaps >= 1
        if gap_ok:
            max_gap = max(abs(Decimal(source_rows[0][f"ICI{k}"]) - Decimal(source_rows[1][f"ICI{k}"])) * 1000 for k in range(1, n_gaps + 1))
            base_echo = center_label == "same" and max_gap < 2
        else:
            base_echo = False

        side_summary, flips, no_room = {}, [], False
        for index, name in enumerate(("earlier", "later")):
            vals = data[index]
            tests = []
            if len(vals) >= 4:
                for ordinal in sorted(vals):
                    altered = dict(vals)
                    altered.pop(ordinal)
                    other_center = centers[1 - index]
                    candidate_center = middle(list(altered.values()))
                    proposed = label(abs(candidate_center - other_center))
                    echo_flag = proposed == "same" and gap_ok and max_gap < 2
                    tests.append({"ordinal": ordinal, "class": proposed, "changed": proposed != center_label, "echo_like": echo_flag})
                    if proposed != center_label:
                        flips.append({"side": name, "ordinal": ordinal, "class": proposed})
            else:
                no_room = True
            side_summary[name] = {
                "valid_n": len(vals),
                "eligible_deletions": len(tests),
                "untestable_deletions": 0 if len(vals) >= 4 else len(vals),
                "deletions": tests,
            }

        same_position = []
        if len(data[0]) >= 4 and len(data[1]) >= 4:
            for ordinal in sorted(set(data[0]).intersection(data[1])):
                first, second = dict(data[0]), dict(data[1])
                del first[ordinal]
                del second[ordinal]
                same_position.append({
                    "ordinal": ordinal,
                    "earlier_class": label(abs(middle(list(first.values())) - centers[1])),
                    "later_class": label(abs(centers[0] - middle(list(second.values())))),
                })

        sensitivity = "sensitive" if flips else ("untestable" if no_room else "stable_one_deletion")
        row.update(
            status="scored",
            posthoc_nclick_match=click_count_matches,
            posthoc_nclick_retained=all(click_count_matches.values()),
            baseline_class=center_label,
            baseline_echo_like=base_echo,
            sides=side_summary,
            paired_ordinal_control=same_position,
            transitions=flips,
            breakpoint=1 if flips else "not_reached_by_one_deletion",
            sensitivity=sensitivity,
        )
        expected.append(row)

    with Path(primary_path).open(encoding="utf-8") as f:
        observed = json.load(f)
    if expected != observed:
        raise SystemExit("independent recount mismatch")
    counts = defaultdict(int)
    for row in expected:
        counts[row["status"]] += 1
        if row["status"] == "scored":
            counts[row["sensitivity"]] += 1
            counts["eligible_deletions"] += sum(v["eligible_deletions"] for v in row["sides"].values())
            counts["transitions"] += len(row["transitions"])
    print("independent recount PASS")
    print(f"opportunities={len(expected)} scored={counts['scored']} abstained={counts['abstain']} sensitive={counts['sensitive']} stable={counts['stable_one_deletion']} untestable={counts['untestable']}")
    print(f"eligible_deletions={counts['eligible_deletions']} transitions={counts['transitions']}")
    scored = [row for row in expected if row["status"] == "scored"]
    retained = [row for row in scored if row["posthoc_nclick_retained"]]
    excluded = [row for row in scored if not row["posthoc_nclick_retained"]]
    classes = {name: sum(row["baseline_class"] == name for row in retained) for name in ("distinct", "same", "ambiguous")}
    retained_transitions = sum(len(row["transitions"]) for row in retained)
    retained_deletions = sum(sum(side["eligible_deletions"] for side in row["sides"].values()) for row in retained)
    print(f"posthoc_nclick_match all_rows={len(expected)} original_abstentions={len(expected)-len(scored)} retained={len(retained)} excluded={len(excluded)} classes={classes}")
    for row in excluded:
        print(f"posthoc_nclick_excluded rows={row['earlier']}/{row['later']} class={row['baseline_class']} matches={row['posthoc_nclick_match']}")
    print(f"posthoc_nclick_retained_eligible_deletions={retained_deletions}")
    print(f"posthoc_nclick_retained_transitions={retained_transitions}")
    for pair in (("1784", "1785"), ("1917", "1918")):
        row = next(row for row in expected if (row["earlier"], row["later"]) == pair)
        print(f"posthoc_decisive rows={pair[0]}/{pair[1]} retained={row['posthoc_nclick_retained']} baseline={row['baseline_class']} transitions={len(row['transitions'])}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: w03_ipi_ordinal_check.py S01.csv S19A.csv report.json")
    run(sys.argv[1:])
