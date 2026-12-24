"""Independently reconstruct opportunities and primary comparisons."""

import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
from hashlib import sha256
import json
import math
import os
from pathlib import Path

for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
from scipy.io import loadmat


def source(directory, kind, key, expected):
    path = directory / f"sw17_196a_{kind}.mat"
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected data revision: {kind}")
    records = loadmat(path, simplify_cells=True)[key]
    if len(records) != 27:
        raise ValueError(f"Unexpected record count: {kind}")
    return records


def find(values, t):
    lo, hi = bisect_left(values, t - .001), bisect_right(values, t + .001)
    return lo if hi == lo + 1 else -1


def lookup(values, start, time):
    # Interpolate by sample index rather than using the scorer's vector grid lookup.
    pos = (time - start) * 25
    lo = math.floor(pos)
    fraction = pos - lo
    if not 0 <= lo < len(values) or (fraction and lo + 1 >= len(values)):
        return math.nan
    if fraction == 0:
        return values[lo]
    return (1 - fraction) * values[lo] + fraction * values[lo + 1]


def opportunities(directory):
    whales = source(directory, "data", "whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004")
    echoes = source(directory, "echo", "echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf")
    sensors = source(directory, "dive", "diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6")
    for index, (w, e, s) in enumerate(zip(whales, echoes, sensors), 1):
        a, b = (np.atleast_1d(thing["CLclean"]) for thing in (w, e))
        if not (e["dive_no"] == w["dive_no"] == index and np.array_equal(e["dive_oldno"], w["dive_oldno"])
                and s["name"] == "sw17_196a" and np.array_equal(a, b, equal_nan=True)):
            raise ValueError(f"Unexpected identity in dive {index}")
        clicks = [float(t) for t in a if math.isfinite(t)]
        reg = sorted(float(t) for t in np.atleast_1d(w["CLreg"]) if math.isfinite(t))
        start, end = s["dive_start"], s["dive_end"]
        depth, pitch = np.atleast_1d(s["depth_data"]), np.atleast_1d(s["pitch_data"])
        if (s["depth_fs"] != 25 or len(depth) != len(pitch) or abs(len(depth) - 25 * (end - start)) > 1.00001
                or any(now <= last for last, now in zip(clicks, clicks[1:]))):
            continue
        prey = np.atleast_1d(e["prey"])
        if prey.ndim == 2:
            prey = [prey]
        times = defaultdict(dict)
        for ordinal, track in enumerate(prey):
            if not isinstance(track, np.ndarray) or track.ndim != 2 or min(track.shape) < 2:
                continue
            t1, d1 = map(float, track[0, :2])
            t2, d2 = map(float, track[1, :2])
            if not (0 < d1 <= .2 and 0 < d2 <= .2 and .2 <= t2 - t1 <= 10 and t1 + d1 < t2 + d2):
                continue
            a, b = find(clicks, t1), find(clicks, t2)
            r1, r2 = find(reg, t1), find(reg, t2)
            if (min(a, b, r1, r2) >= 0 and a < b and abs(clicks[a] - reg[r1]) <= .001
                    and abs(clicks[b] - reg[r2]) <= .001):
                times[b].setdefault((d2, t2, t1, d1), ordinal)
        starts = np.atleast_1d(w["buzz_start"])
        held_until = -math.inf
        for b, options in sorted(times.items()):
            q = clicks[b] + .23
            if b < 6 or (b + 1 < len(clicks) and clicks[b + 1] <= q):
                continue
            gaps = [clicks[i] - clicks[i - 1] for i in range(b - 5, b + 1)]
            if not all(.15 <= gap <= 2.50 for gap in gaps):
                continue
            d2, t2, t1, d1 = min(options, key=lambda values: (*values[:2], options[values]))
            span = t2 - t1
            if q < start + 30 or q + 15 > min(end - 30, clicks[-1]) or q < held_until:
                continue
            movement = []
            for offset in (-2, -.04, 0, .04, 2):
                u = q - 2.04 + offset
                sample = [lookup(series, start, u - lag) for series in (depth, pitch) for lag in (0, 2, 6, span)]
                if sample[0] <= 100 or not all(map(math.isfinite, sample)):
                    break
                movement.append([sample[0], *(sample[0] - sample[i] for i in (1, 2, 3)),
                                 sample[4], *(sample[4] - sample[i] for i in (5, 6, 7))])
            if len(movement) != 5:
                continue
            held_until = q + 15
            x = [math.log(len(options)), d2 * 750, span, gaps[-1], math.fsum(gaps) / 6,
                 (math.fsum(gaps[3:]) - math.fsum(gaps[:3])) / 3, (q - start) / (end - start)]
            closure = max(-20., min(20., 750 * (d1 - d2) / span))
            yield index, x + movement[2], closure, int(any(q < t <= q + 15 for t in starts))


def error(train, test, add):
    weights = np.asarray([1 / len(rows) / len(train) for rows in train for _ in rows])
    x, y = matrix([row for rows in train for row in rows], add)
    xx, yy = matrix(test, add)
    center = np.average(x, axis=0, weights=weights)
    scale = np.sqrt(np.average((x - center) ** 2, axis=0, weights=weights))
    keep = scale > 1e-12
    design = np.column_stack((np.ones(len(x)), (x[:, keep] - center[keep]) / scale[keep]))
    penalty = np.sqrt(.05) * np.eye(design.shape[1])[1:]
    design = np.vstack((design * np.sqrt(weights[:, None]), penalty))
    target = np.r_[y * np.sqrt(weights), np.zeros(len(penalty))]
    coefficient = np.linalg.lstsq(design, target, rcond=None)[0]
    test_design = np.column_stack((np.ones(len(xx)), (xx[:, keep] - center[keep]) / scale[keep]))
    return float(np.mean((np.clip(test_design @ coefficient, 0, 1) - yy) ** 2))


def matrix(rows, add):
    return np.asarray([x + [rate] if add else x for _, x, rate, _ in rows]), np.asarray([y for _, _, _, y in rows])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    args = parser.parse_args()
    expected = json.loads(Path(__file__).with_name("summary.json").read_text(encoding="utf-8"))
    found = defaultdict(list)
    for row in opportunities(args.input_dir):
        found[row[0]].append(row)
    assert len(found) == expected["dives"]
    assert set(map(str, found)) == set(expected["by_dive"])
    estimates = []
    for held, rows in sorted(found.items()):
        train = [rows for index, rows in found.items() if index != held]
        baseline = error(train, rows, False)
        update = error(train, rows, True)
        reference = expected["by_dive"][str(held)]
        assert len(rows) == reference["rows"], (held, len(rows), reference["rows"])
        assert sum(row[-1] for row in rows) == reference["positives"], held
        assert math.isclose(baseline, reference["baseline"], abs_tol=1e-10), (held, baseline, reference)
        assert math.isclose(update, reference["update"], abs_tol=1e-10), (held, update, reference)
        estimates.append(baseline - update)
    gain = math.fsum(estimates) / len(estimates)
    assert math.isclose(gain, expected["gain"], abs_tol=1e-10)
    for (held, _), estimate in zip(sorted(found.items()), estimates):
        omitted = (math.fsum(estimates) - estimate) / (len(estimates) - 1)
        assert math.isclose(omitted, expected["by_dive"][str(held)]["delta_without"], abs_tol=1e-10)
    print(f"Independently matched {sum(map(len, found.values()))} forecasts in {len(found)} dives, gain {gain:+.9f}")


if __name__ == "__main__":
    main()
