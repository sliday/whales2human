"""Independently enumerate the frozen click-time contrasts from S148M."""

import argparse
from hashlib import sha256
from math import fsum, isfinite
import os
from pathlib import Path
import random
import subprocess
import sys
import warnings

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import rdata

TAGS = (
    "sw16_130a", "sw16_134b", "sw16_135a", "sw16_136a", "sw17_180a", "sw17_182b",
    "sw17_184a", "sw17_186b", "sw17_188a", "sw17_191a",
)


def average(items):
    values = list(items)
    return fsum(values) / len(values)


def segment_delta(rows, time):
    means = []
    for start, stop in ((time - 600, time - 180), (time + 120, time + 540)):
        fits = [(tick, clicks) for tick, clicks in rows if start <= tick <= stop]
        clocks = {tick for tick, _ in fits}
        if len(clocks) != len(fits):
            return None
        usable = sorted((tick, value) for tick, value in fits if 0 <= value <= 60)
        if len(usable) < 7 or any(
            right[0] - left[0] != 60 for left, right in zip(usable, usable[1:])
        ):
            return None
        means.append(average(value for _, value in usable))
    return means[1] - means[0]


def compare_pass(schedule, rows, run):
    start, end, _, _ = run
    if end - start < 2340 or end - start > 2460:
        return None
    for other in schedule:
        s, e, label, _ = other
        if other == run or label == "Baseline" or not (isfinite(s) and isfinite(e) and s < e):
            continue
        if s < end + 600 and e > end - 1800:
            return None
    d_end = segment_delta(rows, end)
    d_inside = segment_delta(rows, end - 1200)
    return None if None in (d_end, d_inside) else (d_end, d_inside)


def recount(table):
    schedules = {tag: set() for tag in TAGS}
    histories = {tag: [] for tag in TAGS}
    for row in table["etab"].itertuples(index=False):
        if row.Tag_ID in schedules:
            schedules[row.Tag_ID].add((row.Start_UTC, row.End_UTC, row.Session, row.Focal))
    for row in table["mtab"].itertuples(index=False):
        if row.Tag_ID in histories:
            histories[row.Tag_ID].append((row.Start_UTC, row.RC_prop))
    results = {}
    pass_count = [0, 0, 0]
    for tag in TAGS:
        schedule = schedules[tag]
        rows = histories[tag]
        active = sorted(run for run in schedule if run[3] and run[2] in ("CAS", "CAS2", "HPAS", "MPAS"))
        no_sonar = [run for run in schedule if run[3] and run[2] == "NS"]
        runs = active + no_sonar
        if (not active or len({run[0] for run in runs}) != len(runs)
                or any(not (isfinite(s) and isfinite(e) and s < e) for s, e, _, _ in runs)):
            continue
        candidates = [run for run in no_sonar if run[1] <= active[0][0]]
        if not candidates:
            continue
        control = max(candidates, key=lambda run: (run[1], run[0]))
        comparison = [compare_pass(schedule, rows, run) for run in (control, *active)]
        ns, first, *other = comparison
        repeats = [value for value in other if value is not None]
        pass_count[0] += int(ns is not None)
        pass_count[1] += int(first is not None)
        pass_count[2] += len(repeats)
        if ns is not None and first is not None and repeats:
            rep = tuple(average(axis) for axis in zip(*repeats))
            results[tag] = (first, rep, ns)
    return results, pass_count


def rounded(numbers):
    return tuple(round(number, 6) for number in numbers)


def printed_values(line):
    return tuple(float(value) for value in line.split())


def confirm(results, pass_count, scorer_output):
    lines = scorer_output.splitlines()
    counts = next(line for line in lines if line.startswith("Eligible / considered:"))
    assert [int(value.split("/")[0]) for value in counts.split(": ")[1].split()[1::2]] == pass_count
    assert f"Complete encounter dates: {len(results)}/{len(TAGS)}" in lines
    if len(results) < 8:
        assert "Decision: insufficient coverage" in lines
        print(counts)
        print("Independently confirmed insufficient coverage.")
        return

    report = list(results.items())
    paired = []
    for tag, (first, rep, ns) in report:
        first_q = (first[0] - first[1]) - (ns[0] - ns[1])
        repeat_q = (rep[0] - rep[1]) - (ns[0] - ns[1])
        row = next(line for line in lines if line.startswith(tag + " ") and "| paired" in line)
        components, contrasts = row.split("| paired ")
        assert printed_values(contrasts) == rounded((first_q, repeat_q))
        parts = components[len(tag):].strip().rstrip("|").split("|")
        assert tuple(map(printed_values, parts)) == tuple(map(rounded, (first, rep, ns)))
        paired.append((first_q, repeat_q))
    point = tuple(average(column) for column in zip(*paired))
    actual_mean = next(line for line in lines if line.startswith("Paired mean:")).split(":")[1]
    assert printed_values(actual_mean) == rounded(point)
    for index, (tag, _) in enumerate(report):
        reduced = paired[:index] + paired[index + 1:]
        omit = next(line for line in lines if line.startswith(f"Omit {tag} ")).split(maxsplit=2)[2]
        assert printed_values(omit) == rounded(average(column) for column in zip(*reduced))

    generator = random.Random(0)
    simulations = [[], []]
    n = len(paired)
    for _ in range(10_000):
        chosen = [int(generator.random() * n) for _ in range(n)]
        for axis in range(2):
            simulations[axis].append(average(paired[index][axis] for index in chosen))
    bounds = []
    for distribution in simulations:
        distribution.sort()
        bounds.append((distribution[249], distribution[9749]))
    line = next(item for item in lines if item.startswith("95% intervals:")).split(":")[1]
    assert tuple(map(printed_values, line.split("|"))) == tuple(map(rounded, bounds))
    print(counts)
    print(f"Independently confirmed all {n} paired contrasts, their means {rounded(point)},")
    print(f"bootstrap intervals {list(map(rounded, bounds))}, and each date omission.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    path = parser.parse_args().input
    assert sha256(path.read_bytes()).hexdigest() == "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message='Missing constructor for R class "POSIX')
        groups, counts = recount(rdata.read_rda(path))
    command = [sys.executable, "-I", "-X", "utf8", str(Path(__file__).with_name("score.py")),
               "--input", str(path)]
    confirm(groups, counts, subprocess.check_output(command, text=True, encoding="utf-8"))


if __name__ == "__main__":
    main()
