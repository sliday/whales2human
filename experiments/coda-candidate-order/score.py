"""Replay the frozen T-1090 competing-candidate audit."""

import argparse
import bisect
from collections import Counter
import hashlib
import importlib.util
import json
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

EXPERIMENTS = Path(__file__).resolve().parents[1]
INPUTS = {
    "far-groups-codas.csv": "17ff4f44cd8c8b35b8658518b303a68088a6cb06",
    "far-groups-ship.csv": "4c4f791254a95010fef3ad84296abe133c69b0db",
    "far_groups.py": "146ac7d6cc905bb41beb6661221122e0005fc44e",
}
FITS = ((3.0, 0.7), (5.0, 1.2))
MARGINS = (0.25, 0.50)
LEGS = ("1", "2", "4", "5a")


def load():
    for name, expected in INPUTS.items():
        data = (EXPERIMENTS / name).read_bytes().replace(b"\r\n", b"\n")
        actual = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        if actual != expected:
            raise ValueError(f"Input changed: {name} {actual}")
    spec = importlib.util.spec_from_file_location("far_groups", EXPERIMENTS / "far_groups.py")
    parent = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parent)
    ship = np.loadtxt(EXPERIMENTS / "far-groups-ship.csv", delimiter=",", skiprows=1).T
    array = parent.Array(ship)
    calls = parent.read_calls(EXPERIMENTS / "far-groups-codas.csv", array)
    return parent, array, calls


def opportunities(parent, calls, leg, before, exclusions):
    names = tuple(parent.GROUPS)
    member = np.stack([parent.members(calls, name, leg) for name in names])
    unique = member.sum(axis=0) == 1
    exclusions["nonstraight marks"] += int(np.sum(unique & ~calls.steady))
    exclusions["multiply assigned marks"] += int(np.sum(member.sum(axis=0) > 1))
    by_group = {
        name: sorted(calls.t[mask & unique & calls.steady].tolist())
        for name, mask in zip(names, member, strict=True)
    }
    lo, hi, _ = parent.LEGS[leg]
    for cue_group, cues in by_group.items():
        for cue in cues:
            direction = -1 if before else 1
            if not 60 * lo <= cue + direction * 10 < 60 * hi:
                exclusions["edge"] += 1
                continue
            candidates = []
            for group, marks in by_group.items():
                if group == cue_group:
                    continue
                index = bisect.bisect_right(marks, cue)
                if before:
                    index = bisect.bisect_left(marks, cue) - 1
                if 0 <= index < len(marks) and abs(marks[index] - cue) <= 10:
                    candidates.append((abs(marks[index] - cue), group, marks[index]))
            if len(candidates) < 2:
                exclusions[f"{len(candidates)} candidate marks"] += 1
                continue
            candidates.sort()
            if candidates[0][0] < 0.15 or candidates[1][0] - candidates[0][0] < 0.15:
                exclusions["timing abstention"] += 1
                continue
            yield cue_group, cue, candidates


def bounds(parent, array, samples, cue_group, cue, candidate_group, mark):
    names = tuple(parent.GROUPS)
    origin = array.at(np.array([50.0]))[0][0]
    cue_array, mark_array = array.at(np.array([cue, mark]) / 60)[0] - origin
    times = []
    for fit in samples:
        groups = fit[:, :6].reshape(-1, 3, 2) + (cue - 78 * 60) * fit[:, 6:].reshape(-1, 3, 2)
        sender = groups[:, names.index(cue_group)]
        candidate = groups[:, names.index(candidate_group)]
        excess = (
            np.linalg.norm(sender - candidate, axis=1)
            + np.linalg.norm(candidate - mark_array, axis=1)
            - np.linalg.norm(sender - cue_array, axis=1)
        )
        times.append(np.percentile(excess / (1000 * parent.SOUND), (2.5, 97.5)).tolist())
    return times


def classification(lag, limits, margin):
    if lag <= min(low for low, _ in limits) - margin:
        return "excluded"
    if lag >= max(high for _, high in limits) + margin:
        return "compatible"
    return "unresolved"


def summarize(rows, margin):
    pairs = Counter()
    for row in rows:
        pairs[tuple(classification(c["lag"], c["bounds"], margin) for c in row["candidates"])] += 1
    return pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print all cue and candidate locators and bounds")
    args = parser.parse_args()
    parent, array, calls = load()
    samples = [parent.positions(calls, array, *fit) for fit in FITS]
    records, exclusions = [], {}
    for before in (False, True):
        for leg in LEGS:
            dropped = Counter()
            exclusions[f"{'before' if before else 'after'} {leg}"] = dropped
            for group, cue, candidates in opportunities(parent, calls, leg, before, dropped):
                records.append(
                    {
                        "before": before,
                        "leg": leg,
                        "cue_group": group,
                        "cue": cue,
                        "candidates": [
                            {
                                "lag": lag, "group": peer, "mark": mark,
                                "bounds": bounds(parent, array, samples, group, cue, peer, mark),
                            }
                            for lag, peer, mark in candidates
                        ],
                    }
                )
    if args.json:
        print(json.dumps({"records": records, "exclusions": exclusions}, indent=2))
        return
    for before in (False, True):
        view = "before" if before else "after"
        rows = [row for row in records if row["before"] == before]
        for leg in LEGS:
            print(view, leg, len([row for row in rows if row["leg"] == leg]),
                  "eligible;", dict(exclusions[f"{view} {leg}"]))
        for margin in MARGINS:
            print(view, margin, len(rows), dict(sorted(summarize(rows, margin).items())))
            if before:
                continue
            for leg in LEGS:
                subset = [row for row in rows if row["leg"] != leg]
                print("  omit", leg, summarize(subset, margin)["excluded", "compatible"], "/", len(subset))
    for row in records:
        if not row["before"] and all(
            classification(c["lag"], c["bounds"], MARGINS[0]) == expected
            for c, expected in zip(row["candidates"], ("excluded", "compatible"), strict=True)
        ):
            print("order counterexample", row)


if __name__ == "__main__":
    main()
