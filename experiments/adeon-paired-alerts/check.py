"""Independently count each ADEON alignment and verify the scorer output."""

import argparse
import csv
import hashlib
import json
import math
import random
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEPLOYMENTS = ("ADEON3_2018-11", "ADEON4_2019-10")
HEADER_PHASES = {"BLE": (56, 57), "SAV": (52, 53)}
COUNT_KEYS = ("flags", "joint", "phase_sum", "inside_flags", "inside_joint", "neighbor_sum")


def records(inputs):
    pins = {}
    for line in (HERE.parent / "adeon-listener.sha256").read_text(encoding="utf-8").splitlines():
        if "  metadata/" in line:
            digest, filename = line.split("  metadata/")
            pins[filename] = digest
    sheets, source = {}, {}
    coverage = Counter()
    for deployment_index, deployment in enumerate(DEPLOYMENTS):
        for site, phases in HEADER_PHASES.items():
            filename = f"{deployment}_{site}.csv"
            path = inputs / filename
            if hashlib.sha256(path.read_bytes()).hexdigest() != pins[filename]:
                raise ValueError(f"Hash mismatch: {filename}")
            with path.open(encoding="utf-8-sig", newline="") as stream:
                lines = csv.reader(stream)
                header = next(lines)
                time_column = header.index("Time(UTC)")
                (alert_column,) = [i for i, name in enumerate(header) if name.startswith("AutomatedSpermWhale(")]
                table = {}
                for fields in lines:
                    day_text, clock = fields[time_column].split()
                    hours, minutes = map(int, clock.split(":"))
                    key = (date.fromisoformat(day_text), hours)
                    if minutes != phases[deployment_index] or hours not in range(24) or key in table:
                        raise ValueError(f"Unexpected clock or duplicate hour: {filename}")
                    table[key] = fields[alert_column]
                    coverage[site, key] += 1
            sheets[deployment, site] = table
            source[filename] = dict(rows=len(table), nonbinary=sum(v not in {"0", "1"} for v in table.values()))
    duplicates = Counter(site for (site, key), count in coverage.items() if count == 2)
    for (deployment, site), table in sheets.items():
        sheets[deployment, site] = {key: flag for key, flag in table.items() if coverage[site, key] == 1}
    return sheets, source, {site: duplicates[site] for site in HEADER_PHASES}


def six_phase_counts(ble, sav):
    active_ble = {index for index, flag in enumerate(ble) if flag == "1"}
    active_sav = {index for index, flag in enumerate(sav) if flag == "1"}
    phase_hits = [len(active_ble & {(index + shift) % 6 for index in active_sav}) for shift in range(6)]
    inside = set(range(1, 5))
    inside_joint = len(active_ble & active_sav & inside)
    neighbors = sum(
        (i - 1 in active_sav) + (i + 1 in active_sav) for i in active_ble & inside
    ) + sum(
        (i - 1 in active_ble) + (i + 1 in active_ble) for i in active_sav & inside
    )
    inside_flags = len(active_ble & inside) + len(active_sav & inside)
    counts = (len(active_ble) + len(active_sav), phase_hits[0], sum(phase_hits), inside_flags, inside_joint, neighbors)
    informative = bool(active_ble and active_sav and len(active_ble) < 6 and len(active_sav) < 6)
    return dict(zip(COUNT_KEYS, counts)), informative


def summarize_counts(rows):
    return Counter({key: sum(row[key] for row in rows) for key in COUNT_KEYS})


def rate(numerator, denominator):
    return Fraction(100 * numerator, denominator) if denominator else None


def measurements(counts):
    n = counts["flags"]
    observed = rate(counts["joint"], n)
    expected = rate(counts["phase_sum"], 6 * n)
    adjacent = rate(4 * counts["inside_joint"] - counts["neighbor_sum"], 4 * counts["inside_flags"])
    return dict(observed=observed, expected=expected, excess=observed - expected if n else None, adjacent=adjacent)


def reconstruct(sheets):
    panels, informative_blocks, blocks = {}, set(), defaultdict(lambda: defaultdict(list))
    for deployment in DEPLOYMENTS:
        ble, sav = (sheets[deployment, site] for site in ("BLE", "SAV"))
        paired = set(ble).intersection(sav)
        groups = sorted({(day, (hour // 6) * 6) for day, hour in paired})
        audit = dict(ble_without_sav=len(set(ble) - paired), sav_without_ble=len(set(sav) - paired),
                     paired_hours=len(paired), incomplete_cells=0, nonbinary_cells=0, excluded_paired_hours=0)
        group_counts, dates, signs = [], set(), Counter()
        support = 0
        for day, start in groups:
            keys = [(day, hour) for hour in range(start, start + 6)]
            missing = sum(key not in paired for key in keys)
            if missing:
                audit["incomplete_cells"] += 1
                audit["excluded_paired_hours"] += 6 - missing
                continue
            xy = [[table[key] for key in keys] for table in (ble, sav)]
            if set(xy[0] + xy[1]) - {"0", "1"}:
                audit["nonbinary_cells"] += 1
                audit["excluded_paired_hours"] += 6
                continue
            counts, informative = six_phase_counts(*xy)
            block = (day - date(2018, 11, 5)).days // 28
            blocks[block][deployment].append(counts)
            group_counts.append(counts)
            dates.add(day)
            if informative:
                support += 1
                informative_blocks.add(block)
            balance = counts["joint"] * 6 - counts["phase_sum"]
            signs["negative" if balance < 0 else "positive" if balance > 0 else "tied"] += 1
        total = summarize_counts(group_counts)
        panels[deployment] = dict(
            audit=audit, cells=len(group_counts), dates=len(dates), informative_cells=support,
            counts=dict(total), cell_excess_signs={key: signs[key] for key in ("negative", "tied", "positive")},
            rates=measurements(total),
        )
    return panels, informative_blocks, blocks


def mean(values):
    return sum(values) / len(values) if all(value is not None for value in values) else None


def block_difference(block_weights, reduced):
    by_campaign = []
    for deployment in DEPLOYMENTS:
        def weighted(key):
            return sum(reduced[block][deployment][key] * weight for block, weight in block_weights.items())

        by_campaign.append(rate(6 * weighted("joint") - weighted("phase_sum"), 6 * weighted("flags")))
    return mean(by_campaign)


def independent_summary(sheets, source, duplicates):
    panels, informative_blocks, block_rows = reconstruct(sheets)
    reduced = {block: {deployment: summarize_counts(rows[deployment]) for deployment in DEPLOYMENTS}
               for block, rows in block_rows.items()}
    block_ids = sorted(reduced)
    deletions = {str(omitted): block_difference({block: 1 for block in block_ids if block != omitted}, reduced)
                 for omitted in block_ids}
    rng = random.Random(115275)
    valid = []
    for _ in range(2200):
        distribution = Counter(block_ids[rng.randrange(len(block_ids))] for _ in block_ids)
        estimate = block_difference(distribution, reduced)
        if estimate is not None:
            valid.append(estimate)
        if len(valid) == 2000:
            break
    interval = None
    if len(valid) == 2000:
        ordered = sorted(valid)
        interval = [ordered[49], ordered[1949]]
    strengths = [panel["informative_cells"] for panel in panels.values()]
    supported = sum(strengths) >= 20 and min(strengths) >= 4 and len(informative_blocks) >= 8
    means = {key: mean([p["rates"][key] for p in panels.values()])
             for key in ("observed", "expected", "excess", "adjacent")}
    outcome = "inconclusive"
    if supported and interval:
        if interval[1] < 2:
            outcome = "material_excess_ruled_out"
        elif means["excess"] >= 2 and interval[0] > 0 and (means["adjacent"] or 0) > 0:
            robustness = [p["rates"]["excess"] for p in panels.values()] + list(deletions.values())
            if all(value is not None and value > 0 for value in robustness):
                outcome = "material_excess_supported"
    return dict(source=source, duplicate_keys=duplicates, panels=panels, mean_rates=means,
                informative_blocks=len(informative_blocks), blocks=len(block_ids), support_passed=supported,
                interval=interval, delete_block=deletions, verdict=outcome)


def compare(independent, reported, key="summary"):
    if isinstance(independent, dict):
        if independent.keys() != reported.keys():
            raise ValueError(f"Different keys at {key}")
        return sum(compare(value, reported[name], f"{key}.{name}") for name, value in independent.items())
    if isinstance(independent, list):
        if len(independent) != len(reported):
            raise ValueError(f"Different lengths at {key}")
        return sum(compare(value, other, f"{key}[{i}]") for i, (value, other) in enumerate(zip(independent, reported)))
    if isinstance(independent, Fraction):
        matches = isinstance(reported, (int, float)) and math.isclose(independent, reported, rel_tol=0, abs_tol=1e-12)
    else:
        matches = independent == reported
    if not matches:
        raise ValueError(f"Mismatch at {key}: {independent} != {reported}")
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--summary", type=Path, help="Check a saved scorer JSON instead of rerunning it")
    args = parser.parse_args()
    expected = independent_summary(*records(args.inputs))
    if args.summary:
        reported = json.loads(args.summary.read_text(encoding="utf-8-sig"))
    else:
        output = subprocess.check_output([sys.executable, "-I", "-X", "utf8", str(HERE / "run.py"),
                                          "--inputs", str(args.inputs)], encoding="utf-8")
        reported = json.loads(output)
    checks = compare(expected, reported)
    print(f"Verified {checks} values, including {expected['blocks']} block deletions and the {expected['verdict']} verdict.")


if __name__ == "__main__":
    main()
