"""Independently rebuild the S243C primary windows and decision."""
from collections import Counter, defaultdict
import hashlib
from io import BytesIO
import math
import os
from pathlib import Path
from statistics import mean
import sys
import zipfile

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np
from scipy.io import loadmat

EXPECTED = [
    "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
    "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
]


def marks(filename, fingerprint):
    data = Path(filename).read_bytes()
    if hashlib.sha256(data).hexdigest() != fingerprint:
        raise SystemExit(f"Bad digest for {filename}")
    with zipfile.ZipFile(BytesIO(data)) as archive:
        for name in archive.namelist():
            with archive.open(name) as member:
                arrays = loadmat(BytesIO(member.read()))
            tag = name.removeprefix("C_table_").removesuffix(".mat")
            vectors = [arrays[name].ravel().tolist() for name in ("sfromtot", "clipped", "ppeak", "sel90")]
            yield tag, list(zip(*vectors, strict=True))


def score_half(gaps, phase):
    logs = [math.log(value) for value in gaps]
    center = mean(logs)
    slope = sum((i-7.5)*value for i, value in enumerate(logs)) / 340
    residuals = [value-center-slope*(i-7.5) for i, value in enumerate(logs)]
    change = (sum(residuals[::2]) - sum(residuals[1::2])) * phase / 8
    sign = 0 if abs(change) <= .005 else (1 if change > 0 else -1)
    variance = mean(value*value for value in residuals)
    lag_score = 0
    if variance > 1e-20:
        for lag, multiplier in enumerate((1,-4,6,-4,1), start=2):
            lag_score += multiplier * mean(x*y for x,y in zip(residuals, residuals[lag:])) / (16*variance)
    return sign, lag_score


def windows(rows):
    starts = [0]
    for i, (prior, current) in enumerate(zip(rows, rows[1:]), start=1):
        if not 0 < current[0]-prior[0] <= .200:
            starts.append(i)
    for start, stop in zip(starts, starts[1:]+[len(rows)]):
        if stop-start < 73 or rows[stop-1][0]-rows[start][0] < 3:
            continue
        left, right = rows[start][0]+.500, rows[stop-1][0]-.500
        remainder = [row for row in rows[start:stop] if left <= row[0] < right]
        for offset in range(0, len(remainder)-33, 34):
            window = remainder[offset:offset+34]
            if any(clipped or not math.isfinite(peak) or not math.isfinite(energy)
                   for time, clipped, peak, energy in window):
                continue
            gaps = [b[0]-a[0] for a,b in zip(window, window[1:])]
            if not all(.012 <= gap <= .100 for gap in gaps):
                continue
            s1, l1 = score_half(gaps[:16], 1)
            s2, l2 = score_half(gaps[17:], -1)
            yield start, s1*s2, (l1+l2)/2


def average(items):
    return tuple(map(mean, zip(*items)))


def main(args):
    if len(args) != 2:
        raise SystemExit("Supply sheets 2 and 3")
    table = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for filename, expected in zip(args, EXPECTED):
        for tag, rows in marks(filename, expected):
            for start, phase, lag in windows(rows):
                table[tag[:-1]][tag][start].append((phase, lag))
    outcomes, counts = [], Counter()
    for day, tags in sorted(table.items()):
        counts_here = Counter(phase for runs in tags.values() for batch in runs.values() for phase, lag in batch)
        nruns = sum(len(runs) for runs in tags.values())
        if counts_here.total() < 20 or nruns < 10:
            continue
        counts.update(counts_here)
        by_tag = [average([average(batch) for batch in runs.values()]) for runs in tags.values()]
        outcomes.append((day, *average(by_tag)))
        print(f"{day} n={counts_here.total()} runs={nruns} signs={tuple(counts_here[i] for i in (-1,0,1))} "
              f"first={outcomes[-1][1]:+.12f} second={outcomes[-1][2]:+.12f}")
    years = sorted({row[0][:4] for row in outcomes})
    if len(years) < 4 or len(outcomes) < 8:
        raise SystemExit("Insufficient support")
    point, lag = average([(first,second) for day,first,second in outcomes])
    year_values = [[first for day,first,second in outcomes if day[:4] == year] for year in years]
    rng = np.random.default_rng(20261224)
    selected = rng.integers(len(years), size=(10_000, len(years)))
    resampled = [mean(value for index in draw for value in year_values[index]) for draw in selected]
    arr = sorted(resampled)
    lower, upper = (arr[int(pos)] + (pos % 1)*(arr[int(pos)+1]-arr[int(pos)]) for pos in (249.975, 9749.025))
    print(f"RECOUNT n={counts.total()} days={len(outcomes)} years={len(years)} "
          f"signs={tuple(counts[i] for i in (-1,0,1))} first={point:+.12f} second={lag:+.12f} "
          f"ci=[{lower:+.12f},{upper:+.12f}]")


if __name__ == "__main__":
    main(sys.argv[1:])
