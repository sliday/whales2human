"""Replay T-2488. All location calculations stay in memory."""
import argparse
import bisect
import csv
import hashlib
import itertools
import math
import os
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import pandas as pd

TAGS = ("4400837", "4405841", "4405843", "4405963")
T0 = "2007-03-27 19:00:00.000"
T1 = "2007-03-30 00:00:00.000"
HOUR = 3_600_000
SECOND = 1_000
IDENTITY = "individual-local-identifier"
TIME = "timestamp"
DEPTH = "bar:barometric-depth"
DIGESTS = {
    "accessory.csv.zip": "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c",
    "gps.csv": "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599",
}


def stamp(value):
    return (datetime.fromisoformat(value) - datetime(1970, 1, 1)) // timedelta(milliseconds=1)


START, END = stamp(T0), stamp(T1)


@dataclass(frozen=True)
class Excursion:
    start: int
    mark: int
    end: int | None
    segments: tuple | None
    state: str


@dataclass(frozen=True)
class Case:
    clock: int
    marks: tuple
    x: float
    controls: tuple
    raw: np.ndarray
    adjusted: np.ndarray


def verify(directory):
    for name, digest in DIGESTS.items():
        with (directory / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(f"Input checksum differs: {name}")


def read_pressure(directory):
    frames = defaultdict(list)
    with zipfile.ZipFile(directory / "accessory.csv.zip") as archive:
        member, = (name for name in archive.namelist() if name.endswith("-accessory.csv") and not name.startswith("__MACOSX/"))
        with archive.open(member) as stream:
            for frame in pd.read_csv(stream, usecols=[IDENTITY, TIME, DEPTH], dtype={IDENTITY: str}, chunksize=500_000):
                current = frame[frame[IDENTITY].isin(TAGS) & frame[TIME].between("2007-03-27 18:57", "2007-03-30 00:03", inclusive="left")]
                for tag, group in current.groupby(IDENTITY):
                    frames[tag].append(group[[TIME, DEPTH]])
    data = {}
    for tag in TAGS:
        frame = pd.concat(frames[tag], ignore_index=True).drop_duplicates().sort_values(TIME)
        frame.loc[frame[TIME].duplicated(keep=False), DEPTH] = np.nan
        frame = frame.drop_duplicates(subset=TIME)
        times = pd.to_datetime(frame[TIME], format="%Y-%m-%d %H:%M:%S.%f").to_numpy(dtype="datetime64[ms]").astype(np.int64)
        data[tag] = times, -frame[DEPTH].to_numpy(float)
    return data


def read_gps(directory):
    by_tag = defaultdict(lambda: defaultdict(set))
    with (directory / "gps.csv").open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            tag = row[IDENTITY]
            if tag not in TAGS or row["manually-marked-outlier"].lower() == "true":
                continue
            if float(row["gps:satellite-count"] or 0) < 5:
                continue
            if not row["location-lat"] or not row["location-long"]:
                continue
            fix = tuple(float(row[key]) for key in ("location-lat", "location-long"))
            if all(map(math.isfinite, fix)):
                by_tag[tag][stamp(row[TIME])].add(fix)
    return {tag: sorted((time, *next(iter(fixes))) for time, fixes in by_tag[tag].items() if len(fixes) == 1) for tag in TAGS}


def excursions(times, depth, shift=0):
    times = times + shift * SECOND
    inside = (START <= times) & (times < END)
    times, depth = times[inside], depth[inside]
    cuts = np.flatnonzero((np.diff(times) != SECOND) | ~np.isfinite(depth[:-1]) | ~np.isfinite(depth[1:])) + 1
    result = []
    for ts, zs in zip(np.split(times, cuts), np.split(depth, cuts)):
        under = zs > 10
        edges = np.flatnonzero(np.diff(np.r_[False, under, False]))
        for left, right in zip(edges[::2], edges[1::2]):
            if left == 0:
                continue
            hundred = np.flatnonzero(zs[left:right] > 100)
            if not len(hundred):
                continue
            start, mark = int(ts[left]), int(ts[left + hundred[0]])
            if right == len(ts):
                result.append(Excursion(start, mark, None, None, "unknown"))
                continue
            end = int(ts[right])
            deep = np.flatnonzero(zs[left:right] > 200)
            if end - mark > 90 * 60 * SECOND:
                result.append(Excursion(start, mark, end, None, "incomplete"))
            elif not len(deep):
                result.append(Excursion(start, mark, end, None, "shallow"))
            else:
                first, last = int(ts[left + deep[0]]), int(ts[left + deep[-1] + 1])
                final = int(ts[left + hundred[-1] + 1])
                segments = (first - mark, last - first, final - last)
                assert sum(segments) == final - mark and min(segments) >= 0
                result.append(Excursion(start, mark, end, segments, "complete"))
    return result


def close_at(first, second, clock):
    fixes = []
    for track in (first, second):
        index = bisect.bisect_right(track, (clock, math.inf, math.inf)) - 1
        if index < 0 or clock - track[index][0] > HOUR:
            return False
        fixes.append(track[index][1:])
    (lat_a, lon_a), (lat_b, lon_b) = (tuple(map(math.radians, fix)) for fix in fixes)
    q = math.sin((lat_b - lat_a) / 2) ** 2 + math.cos(lat_a) * math.cos(lat_b) * math.sin((lon_b - lon_a) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(min(1, q))) <= 3


def match(dyad, records, fixes):
    matched = []
    waiting = [[], []]
    events = sorted((event.mark, side, event) for side, tag in enumerate(dyad) for event in records[tag])
    for clock, side, event in events:
        other = waiting[1 - side]
        if other and clock - other[-1].mark <= 480 * SECOND and close_at(*(fixes[tag] for tag in dyad), clock):
            mate = other.pop()
            matched.append((mate, event) if side else (event, mate))
        else:
            waiting[side].append(event)
    return matched


def case_rows(dyad, matched, histories):
    rows = []
    exclusions = Counter()
    features = []
    for index, pair in enumerate(matched):
        marks = tuple(event.mark for event in pair)
        clock = max(marks)
        previous = [b.mark - a.mark for a, b in matched[:index] if clock - 6 * HOUR <= max(a.mark, b.mark) < clock]
        if len(previous) < 3:
            exclusions["pair history"] += 1
            continue
        x = (marks[1] - marks[0] - np.median(previous[-3:])) / 60_000
        own = [
            [old for old in histories[tag] if old.start >= mark - 6 * HOUR and old.end <= mark][-4:]
            for tag, mark in zip(dyad, marks)
        ]
        if min(map(len, own)) < 4:
            exclusions["own history"] += 1
            continue
        baseline = np.array([np.median([e.segments for e in prior[:3]], axis=0) for prior in own])
        controls = tuple(np.diff([
            [prior[3].segments[1] - base[1], event.start - prior[3].end, event.mark - event.start]
            for event, prior, base in zip(pair, own, baseline)
        ], axis=0)[0] / 60_000)
        features.append((marks, x, controls))
        states = tuple(event.state for event in pair)
        if states != ("complete", "complete"):
            exclusions[("negative" if x < 0 else "positive" if x > 0 else "zero", *states)] += 1
            continue
        raw = np.array([event.segments for event in pair])
        rows.append(Case(clock, marks, x, controls, raw / 60_000, (raw - baseline) / 60_000))
    return rows, exclusions, features


def prepare(pressure, gps, scenario=None, cutoff=None):
    shifts = {tag: (scenario[1] if scenario and scenario[0] == tag else 0) for tag in TAGS}
    records = {}
    for tag, (times, depth) in pressure.items():
        if cutoff is not None:
            keep = times + shifts[tag] * SECOND <= cutoff
            times, depth = times[keep], depth[keep]
        records[tag] = excursions(times, depth, shifts[tag])
    fixes = {tag: [(time + shifts[tag] * SECOND, *position) for time, *position in gps[tag] if cutoff is None or time + shifts[tag] * SECOND <= cutoff] for tag in TAGS}
    history = {tag: [e for e in records[tag] if e.state == "complete"] for tag in TAGS}
    matched = {dyad: match(dyad, records, fixes) for dyad in itertools.combinations(TAGS, 2)}
    entries = {dyad: case_rows(dyad, pairs, history) for dyad, pairs in matched.items()}
    return records, matched, entries


def fit(groups, rotation=0):
    groups = {dyad: rows for dyad, rows in groups.items() if rows}
    design, outcome, weights = [], [], []
    for index, rows in enumerate(groups.values()):
        one_hot = [float(i == index) for i in range(len(groups))]
        xs = np.roll([r.x for r in rows], rotation)
        for x, row in zip(xs, rows):
            design.append([x, *one_hot, *row.controls])
            outcome.append([*row.adjusted.ravel(), *row.raw.ravel()])
            weights.append(len(rows) ** -0.5)
    if not design:
        return 0, 0, 0, None
    weight = np.array(weights)[:, None]
    model = np.array(design) * weight
    target = np.array(outcome) * weight
    beta, _, rank, _ = np.linalg.lstsq(model, target, rcond=None)
    return len(design), rank, model.shape[1], beta[0].reshape(4, 3) if rank == model.shape[1] else None


def signed_slope(beta):
    return beta[1, 1] - beta[0, 1]


def both_signs(rows):
    values = [r.x for r in rows]
    return bool(values) and min(values) < 0 < max(values)


def retain(entries):
    return {dyad: v[0] for dyad, v in entries.items() if len(v[0]) >= 4 and both_signs(v[0])}


def sensitivity(name, groups):
    n, rank, columns, beta = fit(groups)
    if n < 8 or beta is None or not both_signs([r for rows in groups.values() for r in rows]):
        print(f"{name}: {n} rows, rank {rank}/{columns}, unsupported")
        return None
    slope = signed_slope(beta)
    print(f"{name}: {n} rows, slope {slope:+.6f}")
    return slope < 0


def cutoff_check(pressure, gps, matched, entries):
    clocks = sorted({max(e.mark for e in pair) for pairs in matched.values() for pair in pairs})
    for cutoff in clocks:
        _, trimmed_matches, trimmed_entries = prepare(pressure, gps, cutoff=cutoff)
        for dyad in matched:
            prefix = [tuple(e.mark for e in p) for p in matched[dyad] if max(e.mark for e in p) <= cutoff]
            assert prefix == [tuple(e.mark for e in p) for p in trimmed_matches[dyad]]
            assert [v for v in entries[dyad][2] if max(v[0]) <= cutoff] == trimmed_entries[dyad][2]
    print(f"Prefix-invariance check passed at all {len(clocks)} distinct matching clocks")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_directory", type=Path)
    args = parser.parse_args()
    verify(args.input_directory)
    pressure, gps = read_pressure(args.input_directory), read_gps(args.input_directory)
    records, matched, entries = prepare(pressure, gps)
    for tag, dives in records.items():
        print(tag, len(dives), "100m crossings", sum(e.state == "complete" for e in dives), "eligible deep")
    for dyad, pairs in matched.items():
        rows, excluded, _ = entries[dyad]
        print(dyad, len(pairs), "matched", len(rows), "complete", "exclusions", dict(excluded))
    groups = retain(entries)
    n, rank, columns, beta = fit(groups)
    print(f"Primary: {n} rows, {len(groups)} dyads, rank {rank}/{columns}")
    cutoff_check(pressure, gps, matched, entries)
    if n < 24 or len(groups) < 3 or beta is None or n - rank < 10:
        print("Verdict: inconclusive (unsupported primary)")
        return
    slope = signed_slope(beta)
    unique = {(tag, mark) for dyad, rows in groups.items() for row in rows for tag, mark in zip(dyad, row.marks)}
    print(f"Primary slope: {slope:+.6f} min/min over {len(unique)} distinct tag excursions")
    for label, contribution in zip(("adjusted negative A", "adjusted B", "raw negative A", "raw B"), beta * np.array([[-1], [1], [-1], [1]])):
        print(label, *(f"{v:+.6f}" for v in contribution))
    decoys = []
    for offset in (-3, -2, 2, 3):
        _, _, _, alt = fit(groups, rotation=offset)
        decoys.append(None if alt is None else signed_slope(alt))
        print(f"Decoy {offset:+}: {decoys[-1]}")
    checks = [sensitivity(f"Drop {tag}", {d: rs for d, rs in groups.items() if tag not in d}) for tag in TAGS]
    checks.append(sensitivity("Drop early", {d: [r for r in rs if r.clock >= START + 6 * HOUR] for d, rs in groups.items()}))
    for tag, shift in itertools.product(TAGS, (-120, -60, 60, 120)):
        _, _, shifted = prepare(pressure, gps, (tag, shift))
        checks.append(sensitivity(f"Clock {tag} {shift:+}", {d: shifted[d][0] for d in groups}))
    supported = all(v is not None for v in (*decoys, *checks))
    passed = supported and all(checks) and slope <= -.25 and slope < min(decoys)
    print("Verdict:", "passes" if passed else "retires forecast" if supported else "inconclusive (unsupported required comparison)")
    for dyad, rows in groups.items():
        for index, row in enumerate(rows, 1):
            difference = row.adjusted[1, 1] - row.adjusted[0, 1]
            if row.x * difference >= 0:
                print(f"Directional exception {dyad[0]}-{dyad[1]} #{index}: lag {row.x:+.3f}, deep residual {difference:+.3f}")


if __name__ == "__main__":
    main()
