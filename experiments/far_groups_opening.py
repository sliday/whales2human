"""Compare first gaps of close far-group codas against a same-group predecessor."""
import csv
import hashlib
import importlib.util
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from statistics import mean, median

import numpy as np

HERE = Path(__file__).resolve().parent
INPUTS = {
    "far-groups-codas.csv": "826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60",
    "far-groups-ship.csv": "627dfbb7cc9331e2b87bbe829695e22eb243692e3d337b3a516f1442ec523fb7",
    "far_groups.py": "0d03fc39eac51a765f0d8fbc7b2c80d10a700771d897c7e487402ae39f7e3b6d",
}


@dataclass(frozen=True)
class Call:
    line: int
    start: int  # 0.1 ms ticks
    gaps: tuple[int, ...]
    heading: float
    angle: float
    leg: str
    group: str


def ticks(value, scale):
    return int(Decimal(value) * scale)


def calls(geometry, audit):
    ship = np.loadtxt(HERE / "far-groups-ship.csv", delimiter=",", skiprows=1).T
    array = geometry.Array(ship)
    path = HERE / "far-groups-codas.csv"
    c = geometry.read_calls(path, array)
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(enumerate(csv.DictReader(f), 2))
    reach = max(abs(float(r["delay_ms"])) for _, r in rows)
    kept = [(i, r) for i, r in rows if r["kind"] in ("coda", "three") and int(r["stray"]) <= 8
            and abs(float(r["delay_ms"])) < reach - 0.4]
    audit["detector rows"] = len(rows)
    audit["kind/stray/endfire exclusions"] = len(rows) - len(kept)
    members = [(leg, group, geometry.members(c, group, leg)) for leg in geometry.LEGS for group in geometry.GROUPS]
    selected = []
    for k, (line, row) in enumerate(kept):
        location = [(leg, group) for leg, group, mask in members if mask[k]]
        if len(location) != 1 or not c.steady[k]:
            audit["not one straight-leg group"] += 1
            continue
        try:
            n = int(row["clicks"])
            gaps = tuple(ticks(g, 10) for g in row["gaps_ms"].split())
        except (ValueError, ArithmeticError):
            audit["invalid marks"] += 1
            continue
        if n < 3 or len(gaps) != n - 1 or min(gaps) <= 0:
            audit["invalid marks"] += 1
            continue
        leg, group = location[0]
        selected.append(Call(line, ticks(row["start"], 10000), gaps, c.heading[k], c.angle[k], leg, group))
    return sorted(selected, key=lambda call: (call.start, call.line))


def looks_copied(first, second):
    return all(abs(a - b) <= 20 for a, b in zip(first.gaps[:2], second.gaps[:2], strict=True))


def contrast(rows, audit):
    by_track = defaultdict(list)
    matched = []
    for y in rows:
        for x in rows:
            lag = y.start - x.start
            if lag < 1500:
                break
            if lag >= 10000 or x.leg != y.leg or x.group == y.group:
                continue
            if abs(x.angle - y.angle) < 15 or abs((x.heading - y.heading + 180) % 360 - 180) >= 10:
                continue
            audit["directional near pairs"] += 1
            if y.group == "A" and (x.group == "D" or (x.group == "C" and y.leg in ("5a", "5b"))):
                audit["travel order exclusions"] += 1
                continue
            audit["parent-screen pairs"] += 1
            if lag + y.gaps[0] >= 9500:
                audit["second click too late"] += 1
                continue
            earlier = [z for z in by_track[x.leg, x.group] if z.start + z.gaps[0] < x.start]
            if not earlier:
                audit["missing predecessor"] += 1
                continue
            z = max(earlier, key=lambda call: (call.start, -call.line))
            real_error = abs(x.gaps[0] - y.gaps[0])
            decoy_error = abs(z.gaps[0] - y.gaps[0])
            matched.append((x, y, z, real_error, decoy_error, looks_copied(x, y) or looks_copied(z, y)))
        by_track[y.leg, y.group].append(y)
    return matched


def gain(row):
    return row[4] - row[3]


def describe(name, rows):
    gains = [gain(row) for row in rows]
    legs = {y.leg for _, y, *_ in rows}
    wins = sum(g > 0 for g in gains)
    ties = gains.count(0)
    print(name, f"rows={len(rows)} legs={len(legs)} win/tie/loss={wins}/{ties}/{len(rows) - wins - ties}",
          f"mean={mean(gains) / 10:+.3f} median={median(gains) / 10:+.3f} ms" if gains else "")
    return len(rows) >= 10 and len(legs) >= 3


def report(rows, legs):
    primary = [row for row in rows if not row[-1]]
    short = [row for row in primary if row[0].start - row[2].start <= 600000]
    supported = [describe(name, sample) for name, sample in (
        ("primary", primary), ("include copy flags", rows), ("predecessor <=60 s", short)
    )]
    if rows:
        print("matched CSV lines before copy exclusions: X Y Z, real and decoy errors in ms, flag")
        for x, y, z, real, decoy, flag in rows:
            print(x.line, y.line, z.line, y.leg, x.group + ">" + y.group, real / 10, decoy / 10, int(flag))
    if primary:
        print("unique X Y Z:", *(len({row[k].line for row in primary}) for k in range(3)))
        print("mean real / decoy error (ms):", *(f"{mean(row[k] for row in primary) / 10:.3f}" for k in (3, 4)))
    occupied = [leg for leg in legs if any(row[1].leg == leg for row in primary)]
    deleted = []
    for leg in occupied:
        inside = [row for row in primary if row[1].leg == leg]
        outside = [row for row in primary if row[1].leg != leg]
        describe("on leg " + leg, inside)
        if outside:
            deleted.append(mean(map(gain, outside)))
            describe("omit leg " + leg, outside)
    for order in sorted({(x.group, y.group) for x, y, *_ in primary}):
        describe("order " + ">".join(order), [row for row in primary if (row[0].group, row[1].group) == order])
    stable = all(supported) and min(deleted) > 0 and all(mean(map(gain, r)) > 0 for r in (primary, rows, short))
    if stable:
        print("stable within-encounter excess")
    elif all(supported) and mean(map(gain, primary)) <= 0:
        print("no improvement on this comparison")
    else:
        print("insufficient support or instability")


def main():
    for name, expected in INPUTS.items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != expected:
            raise SystemExit(f"input digest differs: {name}")
    spec = importlib.util.spec_from_file_location("far_groups", HERE / "far_groups.py")
    geometry = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(geometry)
    audit = Counter()
    eligible = calls(geometry, audit)
    triples = contrast(eligible, audit)
    audit["eligible assigned codas"] = len(eligible)
    audit["copy-like primary exclusions"] = sum(row[-1] for row in triples)
    for key in ("detector rows", "kind/stray/endfire exclusions", "not one straight-leg group", "invalid marks",
                "eligible assigned codas", "directional near pairs", "travel order exclusions", "parent-screen pairs",
                "second click too late", "missing predecessor", "copy-like primary exclusions"):
        print(f"{key}: {audit[key]}")
    report(triples, geometry.LEGS)


if __name__ == "__main__":
    main()
