"""Independently enumerate the eligible six-hour alert placements and check the replay."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import isclose
from pathlib import Path
import random
import subprocess
import sys

PINNED = {
    "ADEON3_2018-11_BLE.csv": "ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047",
    "ADEON3_2018-11_SAV.csv": "2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960",
    "ADEON4_2019-10_BLE.csv": "11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b",
    "ADEON4_2019-10_SAV.csv": "716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b",
}
START_DAY = date(2018, 11, 5).toordinal()


def source(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        table = csv.reader(handle)
        fields = next(table)
        time = fields.index("Time(UTC)")
        validated = fields.index("ValidatedSpermWhale")
        automatic, = [i for i, h in enumerate(fields) if h.split("(")[0] == "AutomatedSpermWhale"]
        for row in table:
            day, hour_minute = row[time].split(" ")
            clock = datetime.fromisoformat(f"{day} {hour_minute.zfill(5)}")
            hour_index = clock.date().toordinal() * 24 + clock.hour
            yield hour_index, clock.minute, row[validated], row[automatic]


def census(path, margin):
    values = {(h, minute): (v, a) for h, minute, v, a in source(path)}
    cells = defaultdict(list)
    totals = defaultdict(Counter)
    for (hour, minute), (validation, automatic) in values.items():
        block = (hour // 24 - START_DAY) // 28
        stats = totals[block]
        stats["rows"] += 1
        window = [values.get((hour + step, minute)) for step in range(-margin, margin + 1)]
        if automatic not in ("0", "1"):
            stats["auto_unavailable"] += 1
        elif validation != "0":
            stats["center_validated_nonzero_or_unknown"] += 1
        elif None in window:
            stats["guard_missing"] += 1
        elif any(v != "0" for v, _ in window):
            stats["guard_validated_nonzero_or_unknown"] += 1
        else:
            stats["eligible"] += 1
            cells[hour // 6].append((hour % 6, int(automatic)))

    for cell, rows in cells.items():
        stats = totals[(cell // 4 - START_DAY) // 28]
        positions = [1 << hour for hour, _ in rows]
        eligible_mask = sum(positions)
        actual = sum(1 << hour for hour, flag in rows if flag)
        m = actual.bit_count()
        alternatives = [sum(placement) for placement in combinations(positions, m)]
        merges = [(mask & (mask >> 1)).bit_count() for mask in alternatives]
        edges = (eligible_mask & (eligible_mask >> 1)).bit_count()
        stats["edges"] += edges
        stats["alerts"] += m
        stats["merges"] += (actual & (actual >> 1)).bit_count()
        stats["expected"] += Fraction(sum(merges), len(alternatives))
        stats["informative"] += int(edges > 0 and 2 <= m < len(rows))
    return totals


def combine(blocks, chosen):
    result = Counter()
    for block in chosen:
        result.update(blocks.get(block, {}))
    if result["alerts"]:
        result["expected_rate"] = 100 * result["expected"] / result["alerts"]
        result["observed_rate"] = Fraction(100 * result["merges"], result["alerts"])
    return result


def effect(totals):
    scores = [s["observed_rate"] - s["expected_rate"] for s in totals if s["alerts"]]
    return sum(scores) / len(scores) if scores else None


def require(actual, expected, label):
    if isinstance(expected, (int, float, Fraction)):
        ok = actual is not None and isclose(actual, expected, rel_tol=1e-11, abs_tol=1e-11)
    else:
        ok = actual == expected
    if not ok:
        raise RuntimeError(f"{label}: replay returned {actual}, independent tally {expected}")


def compare_census(primary, independent):
    for key in set(primary) | set(independent):
        require(primary.get(key, 0), independent.get(key, 0), key)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    args = parser.parse_args()
    all_stats = [{}, {}]
    for file, digest in PINNED.items():
        path = args.inputs / file
        require(sha256(path.read_bytes()).hexdigest(), digest, file)
        for margin, target in enumerate(all_stats, 1):
            target[file] = census(path, margin)

    scorer = Path(__file__).resolve().with_name("run.py")
    command = [sys.executable, "-I", "-X", "utf8", str(scorer), "--inputs", str(args.inputs)]
    actual = json.loads(subprocess.check_output(command, encoding="utf-8"))
    for property_name, delta_name, snapshots in zip(
        ("deployments", "second_guard_deployments"),
        ("difference", "second_guard_difference"),
        all_stats,
    ):
        full_totals = {file: combine(blocks, blocks) for file, blocks in snapshots.items()}
        for file, combined in full_totals.items():
            compare_census(actual[property_name][file], combined)
        require(actual[delta_name], effect(full_totals.values()), delta_name)

    primary = all_stats[0]
    keys = sorted(set().union(*(data.keys() for data in primary.values())))
    full = {file: combine(data, keys) for file, data in primary.items()}
    names = [file for file, totals in full.items() if totals["alerts"]]
    info_blocks = sum(any(s.get(key, Counter())["informative"] for s in primary.values())
                      for key in keys)
    info_deployments = sum(t["informative"] > 0 for t in full.values())
    support = (sum(t["alerts"] for t in full.values()) >= 100
               and sum(t["informative"] for t in full.values()) >= 40
               and info_blocks >= 8 and info_deployments >= 2)
    require(actual["informative_blocks"], info_blocks, "informative blocks")
    require(actual["informative_deployments"], info_deployments, "informative deployments")
    require(actual["support"], support, "support")
    for file in names:
        require(actual["deletions_deployment"][file],
                effect(s for key, s in full.items() if key != file), file)
    for key in keys:
        label = date.fromordinal(START_DAY + key * 28).isoformat()
        remaining = [k for k in keys if k != key]
        require(actual["deletions_block"][label],
                effect(combine(data, remaining) for data in primary.values()), label)

    rng = random.Random(23636)
    samples = []
    if names:
        for _ in range(2200):
            indexes = [keys[rng.randrange(len(keys))] for _ in keys]
            selected = [combine(primary[file], indexes) for file in names]
            if all(s["alerts"] for s in selected):
                samples.append(effect(selected))
            if len(samples) == 2000:
                break
    interval = None
    if len(samples) == 2000:
        samples.sort()
        interval = [samples[49], samples[1949]]
        for a, b in zip(actual["interval"], interval, strict=True):
            require(a, b, "bootstrap quantile")
    else:
        require(actual["interval"], None, "bootstrap quantile")
    verdict = "inconclusive"
    if support and interval:
        deleted = [*actual["deletions_deployment"].values(), *actual["deletions_block"].values()]
        if (effect(full.values()) >= 5 and interval[0] > 0
                and all(x > 0 for x in deleted if x is not None)):
            verdict = "practical_excess_supported"
        elif interval[1] < 5:
            verdict = "practical_excess_excluded"
    require(actual["verdict"], verdict, "verdict")
    print(f"Independent enumeration agrees for both guards, {len(keys)} block deletions, "
          f"{len(names)} deployment deletions, uncertainty and verdict ({verdict}).")


if __name__ == "__main__":
    main()
