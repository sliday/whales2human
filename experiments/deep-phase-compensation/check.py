"""Independently reconstruct nominal matches and the deep-phase coefficient."""
import csv
import hashlib
import io
import itertools
import math
import os
import sys
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

TAGS = ("4400837", "4405841", "4405843", "4405963")
HOURS = 6 * 3600


def seconds(s):
    return int(round(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp() * 1000)) / 1000


def read(directory):
    pins = {"accessory.csv.zip": "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c", "gps.csv": "93ee6299297c776ac23ef01387987d533bf3ec8a4d11cb5d6f213a1d0dd57599"}
    for name, pin in pins.items():
        with (directory / name).open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == pin, name
    gps = {tag: defaultdict(set) for tag in TAGS}
    with (directory / "gps.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            tag = r["individual-local-identifier"]
            if tag not in gps or r["manually-marked-outlier"].lower() == "true" or float(r["gps:satellite-count"] or 0) < 5:
                continue
            if r["location-lat"] and r["location-long"]:
                lon, lat = float(r["location-long"]), float(r["location-lat"])
                if math.isfinite(lat) and math.isfinite(lon):
                    phi, lam = math.radians(lat), math.radians(lon)
                    gps[tag][seconds(r["timestamp"])].add((math.cos(phi) * math.cos(lam), math.cos(phi) * math.sin(lam), math.sin(phi)))
    all_samples = {tag: {} for tag in TAGS}
    with zipfile.ZipFile(directory / "accessory.csv.zip") as z:
        target, = [n for n in z.namelist() if not n.startswith("__MACOSX/") and n.endswith("-accessory.csv")]
        with z.open(target) as raw:
            for r in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")):
                tag, ts = r["individual-local-identifier"], r["timestamp"]
                if tag not in all_samples or not "2007-03-27 19:00:00.000" <= ts < "2007-03-30 00:00:00.000":
                    continue
                depth = -float(r["bar:barometric-depth"]) if r["bar:barometric-depth"] else float("nan")
                timestamp = seconds(ts)
                old = all_samples[tag].get(timestamp, depth)
                all_samples[tag][timestamp] = depth if old == depth and math.isfinite(depth) else None
    return all_samples, gps


def scan(samples):
    record = {}
    history = []
    start = first100 = first200 = last100 = last200 = previous = None
    previous_water = None
    for clock, depth in sorted(samples.items()):
        contiguous = previous is not None and clock == previous + 1 and previous_water is not None and depth is not None
        if not contiguous:
            start = first100 = first200 = last100 = last200 = None
        elif depth > 10:
            if previous_water <= 10:
                start = clock
            if start is not None and depth > 100:
                if first100 is None:
                    first100 = clock
                    record[first100] = (start, None, None)
                last100 = clock
                if depth > 200:
                    if first200 is None:
                        first200 = clock
                    last200 = clock
        elif start is not None:
            if first200 is not None and clock - first100 <= 5400:
                deep = last200 + 1 - first200
                descent = first200 - first100
                ascent = last100 - last200
                assert descent + deep + ascent == last100 + 1 - first100
                record[first100] = (start, clock, deep)
                history.append((start, clock, deep))
            start = first100 = first200 = last100 = last200 = None
        previous, previous_water = clock, depth
    return record, history


def eligible_gps(tracks, a, b, clock):
    latest = []
    for tag in (a, b):
        possible = [t for t, vectors in tracks[tag].items() if len(vectors) == 1 and 0 <= clock - t <= 3600]
        if not possible:
            return False
        latest.append(next(iter(tracks[tag][max(possible)])))
    return math.dist(*latest) <= 2 * math.sin(3 / (2 * 6371))


def reconstruct(records, histories, gps):
    floors, groups = {}, {}
    for a, b in itertools.combinations(TAGS, 2):
        order = sorted((t, tag) for tag in (a, b) for t in records[tag])
        available = set()
        matched = []
        rows = []
        for clock, tag in order:
            other = b if tag == a else a
            candidates = [time for time, who in available if who == other and clock - time <= 480]
            if not candidates or not eligible_gps(gps, a, b, clock):
                available.add((clock, tag))
                continue
            mate = max(candidates)
            available.remove((mate, other))
            left, right = (clock, mate) if tag == a else (mate, clock)
            recent = [tb - ta for ta, tb in matched if 0 < clock - max(ta, tb) <= HOURS][-3:]
            matched.append((left, right))
            if len(recent) != 3:
                continue
            offsets, controls = [], []
            for who, time in ((a, left), (b, right)):
                start, end, deep = records[who][time]
                own = [r for r in histories[who] if r[1] <= time and r[0] >= time - HOURS][-4:]
                if deep is None or len(own) != 4:
                    break
                baseline = median(r[2] for r in own[:3])
                offsets.append(deep - baseline)
                controls.append((own[-1][2] - baseline, start - own[-1][1], time - start))
            if len(offsets) != 2:
                continue
            x = right - left - median(recent)
            rows.append((x, offsets[1] - offsets[0], *(v - u for u, v in zip(*controls))))
        floors[a, b] = len(matched), len(rows)
        if len(rows) >= 4 and min(r[0] for r in rows) < 0 < max(r[0] for r in rows):
            groups[a, b] = rows
    return floors, groups


def coefficients(groups):
    # Remove dyad intercepts by demeaning, then residualize on the three controls.
    # Division by sqrt(n) gives each dyad a total case weight of one.
    blocks = [np.asarray(rows, dtype=float) for rows in groups.values()]
    if not blocks:
        return 0, None, []
    matrix = np.concatenate([(m - m.mean(axis=0)) / math.sqrt(len(m)) for m in blocks])
    c = matrix[:, 2:]
    if np.linalg.matrix_rank(c) != 3:
        return 0, None, []
    q, _ = np.linalg.qr(c)
    y = matrix[:, 1]
    ry = y - q @ (q.T @ y)
    slopes = []
    for shift in (0, -3, -2, 2, 3):
        x = np.concatenate([np.roll(m[:, 0] - m[:, 0].mean(), shift) / math.sqrt(len(m)) for m in blocks])
        rx = x - q @ (q.T @ x)
        slopes.append(float(rx @ ry / (rx @ rx)))
    return len(matrix), slopes[0], slopes[1:]


def main():
    samples, gps = read(Path(sys.argv[1]))
    records, history = {}, {}
    for tag in TAGS:
        records[tag], history[tag] = scan(samples[tag])
    counts, groups = reconstruct(records, history, gps)
    for dyad, (matches, complete) in counts.items():
        print(f"{dyad[0]}-{dyad[1]}: {matches} matched, {complete} complete")
    n, slope, shifts = coefficients(groups)
    print(f"Primary: {n} rows in {len(groups)} dyads")
    if slope is not None:
        print(f"Slope {slope:+.6f}, decoys", *(f"{s:+.6f}" for s in shifts))


if __name__ == "__main__":
    main()
