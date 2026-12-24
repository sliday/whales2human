"""Independently recount the two predecessor comparisons from the pinned tables."""
import csv
from collections import Counter
from datetime import date
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys

PINS = (
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4",
)
MISSING = ("", "NA", "#N/A")


def source(path, is_pacific):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[0 if is_pacific else 1]:
        raise SystemExit("Input checksum failed")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        header, *records = csv.reader(stream)
    ordered, all_ids = {}, Counter()
    for fields in records:
        row = dict(zip(header, map(str.strip, fields)))
        annotated = row["date"]
        try:
            if is_pacific:
                day = date.fromisoformat(annotated)
                if annotated != day.isoformat():
                    continue
            else:
                month, number, year = map(int, annotated.split("/"))
                day = date(year, month, number)
            if day.year != int(row["year"]):
                continue
        except ValueError:
            continue
        key = day.isoformat(), row["coda_number" if is_pacific else "codanum"]
        if not key[1]:
            continue
        all_ids[key] += 1
        count = int(row["nclicks"])
        place, group = row["loc" if is_pacific else "recloc"], row["grpvar"]
        if not 5 <= count <= 9 or place in MISSING or group in MISSING:
            continue
        try:
            gaps = [Fraction(row[f"ICI{index}"]) for index in range(1, count)]
        except ValueError:
            continue
        if min(gaps) > 0:
            ordered[key] = place, group, gaps
    return {key: value for key, value in ordered.items() if all_ids[key] == 1}, all_ids


def recount(a, b, b_ids, tol):
    shared_bucket = {}
    b_groups = {}
    for key in a.keys() & b.keys():
        site_a, group_a, ga = a[key]
        site_b, group_b, gb = b[key]
        if site_a != site_b or len(ga) != len(gb) or max(map(abs, (x - y for x, y in zip(ga, gb)))) > tol:
            continue
        parent = key[0], site_a, group_a
        shared_bucket[key] = *parent, group_b
        b_groups.setdefault(parent, set()).add(group_b)
    support = Counter(shared_bucket.values())
    accepted = {key for key, block in shared_bucket.items() if support[block] >= 10}

    prev_a, recent_full = {}, {}
    for key, (site, group, _) in a.items():
        parent = key[0], site, group
        prev_a[key] = recent_full.get(parent)
        recent_full[parent] = key
    prev_b, recent_shared = {}, {}
    for key in b:
        if key in accepted:
            block = shared_bucket[key]
            prev_b[key] = recent_shared.get(block)
            recent_shared[block] = key

    by_date, places, last = {}, {}, {}
    for key in a:
        if key not in accepted:
            continue
        block = shared_bucket[key]
        previous = last.get(block)
        last[block] = key
        if previous is None:
            continue
        row = by_date.setdefault(key[0], Counter())
        places.setdefault(key[0], set()).add(block[1])
        row["anchors"] += 1
        row["order_changes"] += previous != prev_b[key]
        if len(b_groups[block[:3]]) == 1:
            row["omission_anchors"] += 1
            row["order_changes_on_omission_anchors"] += previous != prev_b[key]
            if previous != prev_a[key]:
                row["omission_changes"] += 1
                row["omission_rejected" if prev_a[key] in b_ids else "omission_unmatched"] += 1
                row["both_changes"] += previous != prev_b[key]
                row["offsetting_changes"] += prev_a[key] == prev_b[key]
    return by_date, places, len(accepted), sum(size >= 10 for size in support.values())


def main():
    s02, s19 = map(Path, sys.argv[1:])
    a, _ = source(s02, True)
    b, b_ids = source(s19, False)
    executable = Path(__file__).with_name("run.py")
    run = json.loads(subprocess.check_output([sys.executable, "-I", "-X", "utf8", str(executable), *sys.argv[1:]]))
    checked = (
        "anchors", "order_changes", "omission_anchors", "order_changes_on_omission_anchors",
        "omission_changes", "omission_rejected", "omission_unmatched", "both_changes", "offsetting_changes",
    )
    for name, tolerance in (("primary", "0.00101"), ("sensitivity", "0.00050")):
        dates, places, pairs, blocks = recount(a, b, b_ids, Fraction(tolerance))
        output = run[name]
        assert pairs == output["pairs"] and blocks == output["blocks"]
        assert set(dates) == set(output["by_date"])
        for field in checked:
            assert all(dates[day][field] == row[field] for day, row in output["by_date"].items())
            assert sum(day[field] for day in dates.values()) == output["totals"][field]
        date_rates = [Fraction(day["order_changes"], day["anchors"]) for day in dates.values()]
        assert float(statistics.mean(date_rates)) == output["summary"]["date_mean"]
        # Here every date is a zero, so all resampling and date-omission means are exactly zero.
        assert all(rate == 0 for rate in date_rates)
        assert output["summary"]["bootstrap_95"] == output["summary"]["omit_one_range"] == [0, 0]
        assert all(sorted(places[day]) == row["places"] for day, row in output["by_date"].items())
        non_gal = sum("GAL" not in sites for sites in places.values())
        assert non_gal == output["summary"]["dates_outside_gal"]
        assert len(dates) >= 20 and non_gal >= 5
        assert output["summary"]["without_gal"] == 0
        assert output["summary"]["verdict"] == "bounded below 5%"
        print(f"{name}: independently matched {pairs} rows in {blocks} blocks on {len(dates)} dates, "
              f"{output['totals']['order_changes']} order changes and "
              f"{output['totals']['omission_changes']} omission changes "
              f"on {output['totals']['anchors']} anchors")
    print("Both thresholds reproduce every date count and the bounded-below-5% verdict.")


if __name__ == "__main__":
    main()
