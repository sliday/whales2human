"""Independently recount every confusion matrix and date-weighted comparison."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import runpy

import numpy as np
from scipy.signal import lfilter, lfilter_zi

HERE = Path(__file__).resolve().parent
# Share checksum-verified input loading only.
read_inputs = runpy.run_path(str(HERE / "score.py"))["read_inputs"]
TIME = np.linspace(-62, 15, 771)
GRID = TIME[20:]
DURATIONS = (1, 2, 4)
CONDITIONS = (0, 1, 2)
PLANTS = [(dwell, condition) for dwell in DURATIONS for condition in CONDITIONS]
K = np.tan(np.pi * 0.08 / 10)
NORM = 1 + np.sqrt(2) * K + K * K
B = K * K / NORM * np.array([1, 2, 1])
A = np.array([1, 2 * (K * K - 1) / NORM, (1 - np.sqrt(2) * K + K * K) / NORM])
STATE = lfilter_zi(B, A)


def amplitude(vector):
    return np.sqrt(np.einsum("...i,...i->...", vector, vector))


def components(acceleration, magnetic):
    gravity = acceleration / amplitude(acceleration)[..., None]
    east = np.cross(gravity, magnetic)
    east /= amplitude(east)[..., None]
    north = np.cross(east, gravity)
    return np.stack((north, east, gravity), axis=-2)


def angles(frame):
    return np.unwrap(np.stack((
        np.arctan2(frame[..., 1, 0], frame[..., 0, 0]),
        -np.arcsin(np.clip(frame[..., 2, 0], -1, 1)),
        np.arctan2(frame[..., 2, 1], frame[..., 2, 2]),
    )), axis=-1)


def eligible(directories):
    for tag, on, off, accelerometer, compass, pressure in read_inputs(directories):
        field = amplitude(compass)
        buffered = field[10 * on : 10 * off + 1]
        median = np.median(buffered[np.isfinite(buffered) & (buffered > 0)])
        for anchor in range(120, off + 1, 120):
            start = (anchor - 62) * 10
            end = (anchor + 15) * 10 + 1
            if start < on * 10 or end > off * 10 + 1 or end > len(pressure):
                continue
            a, m, p = accelerometer[start:end], compass[start:end], pressure[start:end]
            a_size, m_size = amplitude(a), field[start:end]
            dip_sine = amplitude(np.cross(a, m)) / (a_size * m_size)
            if not ((p >= 20).all() and (np.abs(p[1:] - p[:-1]) <= 1).all()
                    and ((0.8 <= a_size) & (a_size <= 1.2)).all()
                    and ((0.9 * median <= m_size) & (m_size <= 1.1 * median)).all()
                    and (dip_sine >= 0.2).all()
                    and (np.abs(a[:, 0] / a_size) <= np.sqrt(0.5)).all()):
                continue
            yield tag, a, m


def pulse_map():
    # Sample the piecewise-linear velocity, then integrate trapezoids.
    output = []
    for sign in (-1, 1):
        for dwell, state in PLANTS:
            speed = np.ones_like(TIME, dtype=float)
            if state:
                outgoing = 1 if state == 1 else -1
                speed = 1 - np.clip(2 * (TIME - 0.5), 0, 1)
                speed += outgoing * np.clip(2 * (TIME - 1 - dwell), 0, 1)
            angle = np.r_[0, np.cumsum((speed[:-1] + speed[1:]) * 0.05)]
            output.append(6 * sign * (angle - angle[620]))
    return np.array(output)


WAVEFORM = pulse_map()
PLANT_SIGN = np.repeat([-1, 1], len(PLANTS))
PLANT_DURATION = np.tile([d for d, _ in PLANTS], 2)
DELAY = (B[1] + 2 * B[2]) / B.sum() - (A[1] + 2 * A[2]) / A.sum()
DELAY /= 10


def response(stream):
    return lfilter(B, A, stream, axis=-1, zi=stream[:, :1] * STATE)[0]


def forward_backward(stream):
    padding = 9
    start = 2 * stream[:, :1] - stream[:, padding:0:-1]
    end = 2 * stream[:, -1:] - stream[:, -2:-padding-2:-1]
    forward = response(np.concatenate((start, stream, end), axis=1))
    return response(forward[:, ::-1])[:, ::-1][:, padding:-padding]


def sector(stream, offset):
    edges = np.column_stack((
        np.full(18, -2.), np.full(18, -1.), np.full(18, 1.25),
        0.75 + PLANT_DURATION, 1.75 + PLANT_DURATION, 2.5 + PLANT_DURATION,
    )) + offset
    samples = []
    for row, positions in zip(stream, edges):
        samples.append(np.interp(positions, GRID, row))
    radians = np.array(samples)
    rates = PLANT_SIGN[:, None] * np.rad2deg(radians[:, 1::2] - radians[:, ::2])
    rates /= edges[:, 1::2] - edges[:, ::2]
    before, middle, after = rates.T
    out = np.full(len(PLANT_SIGN), 3, dtype=int)
    okay = before >= 3
    stopped = okay & (abs(middle) <= 1.5)
    out[stopped & (after >= 3)] = 1
    out[stopped & (after <= -3)] = 2
    out[okay & (middle >= 3) & (after >= 3)] = 0
    return out


def explicit_rotation(yaw, pitch, roll):
    c, s = np.cos, np.sin
    z = np.array([[c(yaw), -s(yaw), 0], [s(yaw), c(yaw), 0], [0, 0, 1]])
    y = np.array([[c(pitch), 0, s(pitch)], [0, 1, 0], [-s(pitch), 0, c(pitch)]])
    x = np.array([[1, 0, 0], [0, c(roll), -s(roll)], [0, s(roll), c(roll)]])
    return z @ y @ x


def verify_vectors(a, m, original, euler, source, axis):
    for plant, tick in ((0, 615), (1, 631), (5, 660), (17, 705)):
        target = euler[:, tick].copy()
        target[axis] = source[plant, tick]
        rigid = explicit_rotation(*target).T @ original[tick]
        aw, mw = rigid @ a[tick], rigid @ m[tick]
        np.testing.assert_allclose([aw @ aw, mw @ mw, aw @ mw],
                                   [a[tick] @ a[tick], m[tick] @ m[tick], a[tick] @ m[tick]])
        recovered = components(aw, mw)
        np.testing.assert_allclose(recovered, explicit_rotation(*target), atol=1e-12)


def tally(directories):
    totals = defaultdict(lambda: np.zeros((2, 8, 3, 3, 4), dtype=int))
    counts = Counter()
    for tag, a, m in eligible(directories):
        original = components(a, m)
        euler = angles(original)
        for k, axis in enumerate((0, 2)):
            component = euler[axis]
            residual = component - np.convolve(np.pad(component, (19, 0), mode="edge"),
                                                np.ones(20) / 20, mode="valid")
            imposed = component[620] + residual - residual[620] + np.deg2rad(WAVEFORM)
            if counts[tag] == 0:
                verify_vectors(a, m, original, euler, imposed, axis)
            # The frame check above validates use of the known imposed orientation.
            stream = imposed[:, 20:]
            short = np.array([np.convolve(np.pad(row, (4, 0), mode="edge"),
                                          np.ones(5) / 5, mode="valid") for row in stream])
            low = response(stream)
            outcomes = [sector(trace, shift) for shift in (0, -0.2, 0.2) for trace in (short, low)]
            outcomes.extend([sector(forward_backward(stream), 0), sector(low, DELAY)])
            for readout, found in enumerate(outcomes):
                for i, (dwell, state) in enumerate(PLANTS * 2):
                    totals[tag][k, readout, DURATIONS.index(dwell), state, found[i]] += 1
        counts[tag] += 1
    return totals, counts


def compare(totals, counts, expected):
    if not totals:
        assert expected["dates"] == 0
        print("Independent check found no eligible windows")
        return
    date_counts = Counter()
    date_tags = defaultdict(list)
    for tag, confusion in totals.items():
        date = tag[:8]
        date_counts[date] += counts[tag]
        date_tags[date].append(confusion / (2 * counts[tag]))
    assert sum(counts.values()) == expected["backgrounds"]
    assert len(date_tags) == expected["dates"]
    assert len(counts) == expected["tags"]
    assert sum(n >= 10 for n in date_counts.values()) == expected["supported_dates"]
    assert dict(date_counts) == {date: n for date, n in expected["backgrounds_per_date"].items() if n}
    np.testing.assert_array_equal(sum(totals.values()), expected["counts"])
    matrices = np.stack([np.mean(date_tags[date], axis=0) for date in sorted(date_tags)])
    matrix = matrices.mean(axis=0)
    np.testing.assert_allclose(matrix, expected["weighted_confusion"], atol=1e-12, rtol=0)

    daily = (matrices[:, 0, :, 1, 1, 1] + matrices[:, 0, :, 1, 2, 2]) / 2
    differences = daily[:, 0] - daily[:, 1]
    index = np.random.Generator(np.random.PCG64(26122463)).integers(
        0, len(differences), size=(9999, len(differences))
    )
    interval = np.quantile(differences[index].mean(axis=1), [0.025, 0.975])
    minimum = ((differences.sum() - differences) / (len(differences) - 1)).min() if len(differences) > 1 else 0
    np.testing.assert_allclose(differences.mean(), expected["gain"], atol=1e-12, rtol=0)
    np.testing.assert_allclose(differences, [expected["gain_by_date"][d] for d in sorted(date_tags)], atol=1e-12, rtol=0)
    np.testing.assert_allclose(interval, expected["bootstrap"], atol=1e-12, rtol=0)
    np.testing.assert_allclose(minimum, expected["minimum_date_deletion"], atol=1e-12, rtol=0)
    shifts = (daily[:, [2, 4]] - daily[:, [3, 5]]).mean(axis=0)
    np.testing.assert_allclose(shifts, expected["clock_shift_gains"], atol=1e-12, rtol=0)
    np.testing.assert_allclose((daily[:, 0] - daily[:, 7]).mean(), expected["delay_aligned_gain"],
                               atol=1e-12, rtol=0)
    np.testing.assert_allclose(DELAY, expected["lowpass_delay_s"], atol=1e-10, rtol=0)
    print(f"Independent matrices and date estimates agree on {sum(counts.values())} windows "
          f"across {len(date_tags)} dates, yaw gain {differences.mean():+.6f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--reference", type=Path, default=HERE / "expected.json")
    args = parser.parse_args()
    compare(*tally(args.directories), json.loads(args.reference.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
