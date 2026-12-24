"""Independently check the bottom-track selection and range comparison."""
import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy.io import loadmat


def load(root, suffix, key, digest):
    source = root / f"sw17_196a_{suffix}.mat"
    if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
        raise ValueError(source.name)
    records = loadmat(source)[key].flatten()
    if len(records) != 27:
        raise ValueError(key)
    return records


def sample(grid, trace, when):
    index = bisect_left(grid, when)
    if index == len(grid):
        return math.nan
    if grid[index] == when:
        return float(trace[index])
    if index == 0:
        return math.nan
    fraction = (when - grid[index - 1]) / (grid[index] - grid[index - 1])
    return float(trace[index - 1] + fraction * (trace[index] - trace[index - 1]))


def ranges(root):
    annotated = load(root, "echo", "echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf")
    reference = load(root, "data", "whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004")
    motion = load(root, "dive", "diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6")
    for number, (echo, whale, sensor) in enumerate(zip(annotated, reference, motion), 1):
        t_original = [float(t) for t in echo["CLclean"].flat]
        t_reference = [float(t) for t in whale["CLclean"].flat]
        if (int(echo["dive_no"].item()) != number or int(whale["dive_no"].item()) != number
                or sensor["name"].item() != "sw17_196a"
                or len(t_original) != len(t_reference)
                or any(a != b and not (math.isnan(a) and math.isnan(b))
                       for a, b in zip(t_original, t_reference))):
            raise ValueError(number)
        cells = echo["bottom"]
        if cells.dtype.kind != "O":
            if cells.size and not np.isnan(cells).all():
                raise ValueError(number)
            continue
        z = sensor["depth_data"].flatten()
        p = sensor["pitch_data"].flatten()
        start = float(sensor["dive_start"].item())
        end = float(sensor["dive_end"].item())
        if (sensor["depth_fs"].item() != 25 or len(z) != len(p)
                or abs(len(z) - 25 * (end - start)) > 1.00001):
            continue
        grid = [start + n / 25 for n in range(len(z))]
        clicks = sorted(t for t in t_reference if math.isfinite(t))
        eligible = []
        for ordinal, cell in enumerate(cells.flat, 1):
            if len(cell.shape) != 2 or cell.shape[0] < 2 or cell.shape[1] != 3:
                continue
            t1, lag1 = map(float, cell[0, :2])
            t2, lag2 = map(float, cell[-1, :2])
            if not all(map(math.isfinite, (t1, t2, lag1, lag2))) or min(lag1, lag2) <= 0:
                continue
            if not 0.5 <= t2 - t1 <= 8 or t1 + lag1 >= t2 + lag2:
                continue
            first = bisect_left(clicks, t1 - 0.001)
            second = bisect_left(clicks, t2 - 0.001)
            if (first + 1 != bisect_right(clicks, t1 + 0.001)
                    or second + 1 != bisect_right(clicks, t2 + 0.001) or first >= second):
                continue
            conditions = {}
            for shift in (-2, -0.04, 0, 0.04, 2):
                p1, p2 = (sample(grid, p, t + shift) for t in (t1, t2))
                z1, z2 = (sample(grid, z, t + shift) for t in (t1, t2))
                if (not all(map(math.isfinite, (p1, p2, z1, z2)))
                        or not (-85 <= p1 <= -12 and -85 <= p2 <= -12)
                        or abs(p2 - p1) < 4):
                    break
                s1, s2 = math.sin(math.radians(-p1)), math.sin(math.radians(-p2))
                for speed in (1480, 1500, 1530):
                    r1, actual = lag1 * speed / 2, lag2 * speed / 2
                    flat = z1 + r1 - z2
                    slant = z1 + r1 * s1 - z2
                    if min(flat, slant) <= 0:
                        continue
                    predictions = (slant / s2, flat, r1, (slant / s1) * (s2 / s1))
                    conditions[speed, shift] = tuple(abs(r - actual) for r in predictions)
            if len(conditions) == 15:
                eligible.append((t2 + lag2, t1, ordinal, conditions))
        kept = []
        boundary = -math.inf
        for end, start, ordinal, errors in sorted(eligible):
            if start - 0.002 > boundary:
                kept.append((ordinal, errors))
                boundary = end
        if len(kept) >= 2:
            yield number, kept


def mean(values):
    return math.fsum(values) / len(values)


def verify(root, expected):
    by_setting = defaultdict(list)
    locators = []
    for dive, rows in ranges(root):
        locators.extend(f"{dive}:{ordinal}" for ordinal, _ in rows)
        for setting in rows[0][1]:
            scores = [score[setting] for _, score in rows]
            errors = [mean(column) for column in zip(*scores)]
            by_setting[setting].append(errors)
        errors = by_setting[1500, 0][-1]
        gains = [error - errors[0] for error in errors[1:]]
        assert len(rows) == expected["by_dive"][str(dive)]["n"]
        np.testing.assert_allclose(gains, expected["by_dive"][str(dive)]["gains"], atol=1e-9, rtol=0)
    n = len(locators)
    fingerprint = hashlib.sha256("\n".join(locators).encode()).hexdigest()
    assert n == expected["tracks"] and fingerprint == expected["selection_sha256"]
    primary = by_setting[1500, 0]
    assert len(primary) == expected["dives"]
    primary_errors = [mean(column) for column in zip(*primary)]
    np.testing.assert_allclose(primary_errors, expected["primary_mae"], atol=1e-9, rtol=0)

    def gains(rows):
        return [mean([row[j] - row[0] for row in rows]) for j in (1, 2, 3)]

    sensitivity = [[gains(by_setting[speed, shift]) for shift in (-2, -0.04, 0, 0.04, 2)]
                   for speed in (1480, 1500, 1530)]
    np.testing.assert_allclose(sensitivity, expected["sensitivity"], atol=1e-9, rtol=0)
    omitted = [gains(primary[:i] + primary[i + 1:]) for i in range(len(primary))]
    np.testing.assert_allclose([(min(x), max(x)) for x in zip(*omitted)], expected["omit_ranges"], atol=1e-9, rtol=0)
    generator = np.random.Generator(np.random.PCG64(1793))
    bootstrap = [[], [], [], []]
    for _ in range(1999):
        sample_ids = generator.integers(0, len(primary), size=len(primary))
        result = gains([primary[i] for i in sample_ids])
        for column, value in zip(bootstrap, result + [min(result)]):
            column.append(value)
    bounds = [np.percentile(column, [2.5, 97.5], method="linear") for column in bootstrap]
    np.testing.assert_allclose(bounds, expected["intervals"], atol=1e-9, rtol=0)
    verdict = "unresolved"
    stable = [g for speed in sensitivity for g in speed] + omitted
    if n >= 60 and len(primary) >= 6:
        if min(gains(primary)) >= 3 and bounds[3][0] > 0 and min(map(min, stable)) > 0:
            verdict = "beam"
        if bounds[0][1] < 0 and max(row[0] for row in stable) < 0:
            verdict = "vertical"
    assert verdict == expected["verdict"]
    print(f"Independent check: {n} tracks, {len(primary)} dives, {verdict}; "
          "selection, errors, clock/speed, dive deletions and bootstrap agree.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--summary", type=Path, default=Path(__file__).with_name("summary.json"))
    args = parser.parse_args()
    verify(args.inputs, json.loads(args.summary.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
