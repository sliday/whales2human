"""Audit alternate surface paths at native echo knots. See plan.md."""
import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
from math import ceil
import os
from pathlib import Path
from statistics import mean

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
from scipy.io import loadmat


DIGESTS = {
    "data": ("whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
    "dive": ("diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
    "echo": ("echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"),
}
DIVES = (1, 2, 19, 20)
CLASSES = ("surface", "prey", "bottom")
SCREENS = ("shape", "arrival", "index", "travel", "pressure")
FLAGS = ("credited", "independent", "ordered", "coherent")
SETTINGS = ((1500, 0), (1450, 0), (1550, 0), (1500, -.04), (1500, .04))


@dataclass
class Track:
    cell: int
    arrivals: np.ndarray
    indices: np.ndarray
    candidates: tuple


@dataclass
class Dive:
    clicks: np.ndarray
    grid: np.ndarray
    depth: np.ndarray
    tracks: dict
    exclusions: dict


def get_tables(root):
    tables = {}
    for suffix, (key, digest) in DIGESTS.items():
        path = root / f"sw17_196a_{suffix}.mat"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong release: {path.name}")
        tables[suffix] = loadmat(path, variable_names=[key])[key].ravel(order="F")
        if len(tables[suffix]) != 27:
            raise ValueError(f"Wrong number of dives in {path.name}")
    return tables


def screen(cell, locator, dive, invalid_prefix):
    if cell.ndim != 2 or cell.shape[0] < 2 or cell.shape[1] != 3:
        return "shape"
    t, delay = cell[:, :2].T
    arrivals = t + delay
    if not (np.isfinite(cell[:, :2]).all() and np.isfinite(arrivals).all()
            and (delay > 0).all() and (np.diff(arrivals) > 0).all()):
        return "arrival"
    clicks = dive.clicks
    choices = []
    for time in t:
        pivot = clicks.searchsorted(time)
        neighbors = range(max(0, pivot - 2), min(len(clicks), pivot + 2))
        matches = [index for index in neighbors if abs(clicks[index] - time) <= .001]
        # Two matches already exclude the cell, even for a denser neighborhood.
        if len(matches) != 1:
            return "index"
        choices.append(matches[0])
    indices = np.array(choices)
    if (np.diff(indices) <= 0).any():
        return "index"
    left = arrivals - 3
    if ((clicks[indices] < left) | (clicks[indices] >= arrivals)).any():
        return "travel"
    first, last = left - .04, arrivals + .04
    grid = dive.grid
    if first.min() < grid[0] or last.max() > grid[-1]:
        return "pressure"
    first = grid.searchsorted(first, side="right") - 1
    last = grid.searchsorted(last, side="left")
    if (invalid_prefix[last + 1] != invalid_prefix[first]).any():
        return "pressure"
    candidates = tuple(
        np.arange(start, stop)
        for start, stop in zip(clicks.searchsorted(left), clicks.searchsorted(arrivals))
    )
    return Track(locator, arrivals, indices, candidates)


def read(root):
    tables = get_tables(root)
    dives = {}
    for number, (whale, pressure, echo) in enumerate(
        zip(tables["data"], tables["dive"], tables["echo"]), 1
    ):
        clicks = echo["CLclean"].ravel()
        if (echo["dive_no"].item() != number or whale["dive_no"].item() != number
                or pressure["name"].item() != "sw17_196a"
                or not np.array_equal(clicks, whale["CLclean"].ravel())):
            raise ValueError(f"Clock or identity mismatch on dive {number}")
        if number not in DIVES:
            continue
        start, end = (pressure[key].item() for key in ("dive_start", "dive_end"))
        depth = pressure["depth_data"].ravel()
        if not (len(clicks) and np.isfinite(clicks).all() and (np.diff(clicks) > 0).all()
                and pressure["depth_fs"].item() == 25 and np.isfinite([start, end]).all()
                and end > start and abs(len(depth) - 1 - 25 * (end - start)) <= 1):
            raise ValueError(f"Bad cleaned click or sample clock on dive {number}")
        grid = start + np.arange(len(depth)) / 25
        invalid_prefix = np.r_[0, np.cumsum(~np.isfinite(depth) | (depth < 0))]
        dive = Dive(clicks, grid, depth, {}, {})
        for kind in CLASSES:
            tracks = []
            counts = Counter()
            cells = echo[kind]
            if cells.dtype.kind != "O":
                raise ValueError(f"Bad {kind} cell array on selected dive {number}")
            for locator, cell in enumerate(cells.ravel(order="F"), 1):
                found = screen(cell, locator, dive, invalid_prefix)
                if isinstance(found, Track):
                    tracks.append(found)
                else:
                    counts[found] += 1
            dive.tracks[kind] = tracks
            dive.exclusions[kind] = {key: counts[key] for key in SCREENS}
        dives[number] = dive
    return dives


def model(dive, track, speed, offset):
    arrival_depths = np.interp(track.arrivals + offset, dive.grid, dive.depth)
    return tuple(
        (speed * (a - dive.clicks[indices])
         - np.interp(dive.clicks[indices] + offset, dive.grid, dive.depth) - z) / 2
        for a, z, indices in zip(track.arrivals, arrival_depths, track.candidates)
    )


def at_credit(track, residuals):
    return np.array([
        values[np.searchsorted(indices, credited)]
        for indices, credited, values in zip(track.candidates, track.indices, residuals)
    ])


def thresholds(tracks):
    center = np.median([np.median(residuals) for residuals in tracks])
    order = ceil(.975 * len(tracks)) - 1
    bound = sorted(np.max(np.abs(r - center)) for r in tracks)[order]
    spread = sorted(np.ptp(r) for r in tracks)[order]
    return center, max(1.0, bound), max(1.0, spread)


def has_ordered_path(rows, spread):
    # Each possible minimum sets a residual band. In that band greedily
    # taking the earliest available index leaves the rest most room.
    for sign in (-1, 1):
        signed = [[(k, r) for k, r, shift in row if shift * sign > 0] for row in rows]
        if not all(signed):
            continue
        for lo in {r for row in signed for _, r in row}:
            previous = -1
            for row in signed:
                pick = next((k for k, r in row if k > previous and 0 <= r - lo <= spread), None)
                if pick is None:
                    break
                previous = pick
            else:
                return True
    return False


def classify(track, residuals, center, bound, spread):
    credited = at_credit(track, residuals)
    radius, width = np.max(np.abs(credited - center)), np.ptp(credited)
    credit = radius <= bound and width <= spread
    rows = [
        [(int(k), float(r), int(k - j)) for k, r in zip(choices, values)
         if k != j and abs(r - center) <= bound]
        for choices, values, j in zip(track.candidates, residuals, track.indices)
    ]
    independent = all(rows)
    offsets = []
    if independent:
        options = [{h: r for _, r, h in row} for row in rows]
        for h in set.intersection(*(set(row) for row in options)):
            values = [row[h] for row in options]
            if max(values) - min(values) <= spread:
                offsets.append(h)
    coherent = bool(offsets)
    ordered = coherent or (independent and has_ordered_path(rows, spread))
    return dict(
        flags=[bool(credit), independent, ordered, coherent],
        radius=float(radius),
        spread=float(width),
        offsets=len(offsets),
        witness=min(offsets, key=lambda h: (abs(h), h), default=None),
    )


def paired_marks(prey, surfaces):
    matches = []
    for surface in surfaces:
        if (len(surface.arrivals) < len(prey.arrivals)
                or surface.arrivals[-1] < prey.arrivals[-1] - .001
                or surface.arrivals[0] > prey.arrivals[0] + .001):
            continue
        after = 0
        for arrival, index in zip(prey.arrivals, prey.indices):
            pick = next(
                (k for k in range(after, len(surface.arrivals))
                 if abs(surface.arrivals[k] - arrival) <= .001 and surface.indices[k] != index),
                None,
            )
            if pick is None:
                break
            after = pick + 1
        else:
            matches.append(surface.cell)
    return matches


def summarize(rows):
    return dict(
        n=len(rows), **{key: sum(row["flags"][i] for row in rows) for i, key in enumerate(FLAGS)}
    )


def score(dives, speed, offset, primary=False):
    residuals = {
        number: {
            kind: [model(dive, track, speed, offset) for track in dive.tracks[kind]]
            for kind in CLASSES
        }
        for number, dive in dives.items()
    }
    calibration = {
        number: [at_credit(track, r) for track, r in zip(
            dive.tracks["surface"], residuals[number]["surface"]
        )]
        for number, dive in dives.items()
    }
    results = {}
    details = {}
    for number, dive in dives.items():
        donors = [rows for index, rows in calibration.items() if index != number]
        if any(len(rows) < 20 for rows in donors):
            results[number] = {"training_floor": False}
            continue
        center, bound, spread = thresholds([r for rows in donors for r in rows])
        by_class = {}
        detail = {}
        for kind in CLASSES:
            rows = []
            cases = {}
            for track, r in zip(dive.tracks[kind], residuals[number][kind]):
                found = classify(track, r, center, bound, spread)
                found["knots"] = len(track.arrivals)
                rows.append(found)
                if primary:
                    if kind == "prey":
                        found["surface_matches"] = paired_marks(track, dive.tracks["surface"])
                    cases[str(track.cell)] = found
            by_class[kind] = summarize(rows)
            if primary:
                by_class[kind]["two"] = summarize([row for row in rows if row["knots"] == 2])
                by_class[kind]["three_plus"] = summarize([row for row in rows if row["knots"] >= 3])
                if kind == "prey":
                    by_class[kind]["paired_marks"] = sum(bool(row["surface_matches"]) for row in rows)
                detail[kind] = cases
        results[number] = {
            "training_floor": True, "thresholds": [float(x) for x in (center, bound, spread)],
            "counts": by_class
        }
        if primary:
            details[number] = detail
    return results, details


def passing(data):
    passing = []
    for number, row in data.items():
        if row["training_floor"]:
            surface = row["counts"]["surface"]
            prey = row["counts"]["prey"]
            if surface["n"] >= 20 and prey["n"] >= 50 and 10 * surface["credited"] >= 9 * surface["n"]:
                passing.append(number)
    return passing


def equal_rates(data, numbers, kind):
    group = [data[n]["counts"][kind] for n in numbers if data[n]["counts"][kind]["n"]]
    if not group:
        return None
    return {
        **{key: mean(row[key] / row["n"] for row in group) for key in FLAGS},
        "reduction": mean((row["independent"] - row["coherent"]) / row["n"] for row in group),
        "pooled": {key: sum(row[key] for row in group) for key in ("n", *FLAGS)},
    }


def run(root):
    dives = read(root)
    scores = {}
    details = {}
    for speed, offset in SETTINGS:
        primary = (speed, offset) == SETTINGS[0]
        scores[f"{speed}/{offset}"], found = score(dives, speed, offset, primary)
        if primary:
            details = found
    baseline = scores["1500/0"]
    selected = passing(baseline)
    panels = {}
    for key, result in scores.items():
        panels[key] = {kind: equal_rates(result, selected, kind) for kind in CLASSES}
    drops = {
        n: {kind: equal_rates(baseline, [i for i in selected if i != n], kind) for kind in CLASSES}
        for n in selected
    }
    independent = [
        baseline[n]["counts"]["prey"]["independent"] for n in selected
    ]
    supported = (len(selected) >= 3 and sum(independent) >= 20
                 and sum(n > 0 for n in independent) >= 3
                 and panels["1500/0"]["prey"]["reduction"] >= .10
                 and all(row["prey"]["reduction"] >= .10 for row in drops.values()))
    aggregate = {
        "eligibility": {
            n: {kind: {"eligible": len(dive.tracks[kind]), **dive.exclusions[kind]} for kind in CLASSES}
            for n, dive in dives.items()
        },
        "scores": scores, "scored_dives": selected, "equal_rates": panels,
        "drop_one": drops, "directional_gate": supported,
    }
    return aggregate, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--details", type=Path, help="Optional private cell-level output.")
    args = parser.parse_args()
    aggregate, details = run(args.input_dir)
    print(json.dumps(aggregate, indent=2, allow_nan=False))
    if args.details:
        args.details.write_bytes((json.dumps(details, indent=2, allow_nan=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
