"""Replay the frozen S06 planted-motion calibration."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import scipy
from scipy import signal
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
FS = 10
TIME = np.arange(-620, 151) / FS
ZERO = 620
CONTINUE, RESUME, REVERSE, ABSTAIN = range(4)
STATES = ("continue", "resume", "reverse", "abstain")
EXCLUDE = {"sw14_106b", "sw14_114b", "sw14_119b", "sw15_078c",
           "sw16_115a", "sw16_133b", "sw16_134a"}
WORLD = np.eye(3)[:, [2, 1, 0]].copy()
WORLD[:, 2] *= -1
SOS = signal.butter(2, 0.08, fs=FS, output="sos")
ZI = signal.sosfilt_zi(SOS)[:, None, :]
DELAY = signal.group_delay(signal.sos2tf(SOS), w=[0])[1][0] / FS
DURATIONS = (1, 2, 4)


def read_inputs(directories):
    """Load one verified file at a time and expose the wear interval in seconds."""
    source = HERE.parent / "behaviour-labels"
    with (source / "deployments.csv").open(newline="", encoding="utf-8") as handle:
        deployments = {row["tag"]: row for row in csv.DictReader(handle)}
    for line in (source / "inputs.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split()
        tag = name[:9]
        if tag in EXCLUDE:
            continue
        paths = [directory / name for directory in directories if (directory / name).is_file()]
        if len(paths) != 1:
            raise ValueError(f"Need exactly one copy of {name}")
        with paths[0].open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != digest:
                raise ValueError(f"Wrong checksum for {name}")
        mat = loadmat(paths[0], variable_names=["Aw", "Mw", "p", "fs"])
        a = mat["Aw"]
        m = mat["Mw"]
        p = mat["p"].ravel()
        if mat["fs"].item() != FS or a.shape != m.shape or a.shape != (p.size, 3):
            raise ValueError(f"Unexpected metadata for {name}")
        row = deployments[tag]
        yield tag, int(row["on_whale_s"]) + 60, int(row["off_whale_s"]) - 60, a, m, p


def frames(a, m):
    gravity = a / np.linalg.norm(a, axis=-1, keepdims=True)
    normal = np.cross(gravity, m / np.linalg.norm(m, axis=-1, keepdims=True))
    separation = np.linalg.norm(normal, axis=-1, keepdims=True)
    normal /= separation
    f = np.stack((gravity, normal, np.cross(gravity, normal)), axis=-1)
    return WORLD @ f.swapaxes(-1, -2), separation[..., 0]


def orientations(r):
    yaw = np.arctan2(r[..., 1, 0], r[..., 0, 0])
    pitch = np.arctan2(-r[..., 2, 0], np.hypot(r[..., 0, 0], r[..., 1, 0]))
    roll = np.arctan2(r[..., 2, 1], r[..., 2, 2])
    return np.stack((yaw, pitch, roll), axis=-1)


def rotation(euler):
    return Rotation.from_euler("ZYX", euler.reshape(-1, 3)).as_matrix().reshape(
        *euler.shape[:-1], 3, 3
    )


def backgrounds(directories, funnel):
    for tag, on, off, a, m, p in read_inputs(directories):
        field_norm = np.linalg.norm(m[on * FS : (off * FS) + 1], axis=1)
        valid = np.isfinite(field_norm) & (field_norm > 0)
        if not valid.any():
            raise ValueError(f"No finite magnetic norm in {tag}")
        median = np.median(field_norm[valid])
        for anchor in range(120, off + 1, 120):
            count = funnel[tag]
            if anchor - 62 < on or anchor + 15 > off or (anchor + 15) * FS >= p.size:
                count["outside_wear"] += 1
                continue
            section = slice((anchor - 62) * FS, (anchor + 15) * FS + 1)
            aw, mw, depth = a[section], m[section], p[section]
            if not (np.isfinite(aw).all() and np.isfinite(mw).all() and np.isfinite(depth).all()):
                count["nonfinite"] += 1
                continue
            if depth.min() < 20 or np.max(np.abs(np.diff(depth))) > 1:
                count["pressure"] += 1
                continue
            acceleration = np.linalg.norm(aw, axis=1)
            field = np.linalg.norm(mw, axis=1)
            if np.any((acceleration < 0.8) | (acceleration > 1.2)) or np.any(
                (field < 0.9 * median) | (field > 1.1 * median)
            ):
                count["norm"] += 1
                continue
            r, separation = frames(aw, mw)
            euler = np.unwrap(orientations(r), axis=0)
            if separation.min() < 0.2 or np.max(np.abs(euler[:, 1])) > np.pi / 4:
                count["geometry"] += 1
                continue
            count["eligible"] += 1
            yield tag, anchor, aw, mw, r, euler


def mean_trailing(values, width):
    prefix = np.take(values, np.zeros(width - 1, dtype=int), axis=-1)
    padded = np.concatenate((prefix, values), axis=-1)
    return np.lib.stride_tricks.sliding_window_view(padded, width, axis=-1).mean(axis=-1)


def trajectory(time, sign, duration, condition, matched):
    displacement = 6 * sign * time
    if condition == CONTINUE:
        return displacement

    def integrated_ramp(start):
        extent = np.maximum(time - start, 0)
        ramp = np.minimum(extent, 0.5)
        return ramp**2 + np.maximum(extent - 0.5, 0)

    exit_sign = 1 if condition == RESUME else -1
    displacement = displacement + 6 * sign * (
        -integrated_ramp(0.5) + exit_sign * integrated_ramp(1 + duration)
    )
    if matched:
        difference = 66 * sign - displacement[np.searchsorted(time, 11)]
        displacement += difference * np.clip((time - 7) / 4, 0, 1)
    return displacement


CASES = tuple(
    (sign, duration, condition, matched)
    for sign in (-1, 1)
    for duration in DURATIONS
    for condition in (CONTINUE, RESUME, REVERSE)
    for matched in ((False,) if condition == CONTINUE else (False, True))
)
PRIMARY = np.array([not case[3] for case in CASES])
DISPLACEMENTS = np.array([trajectory(TIME, *case) for case in CASES])


def planted(a, m, r, euler, axis):
    source = euler[:, axis]
    residual = source - mean_trailing(source, 20)
    injected = np.broadcast_to(euler, (len(CASES), *euler.shape)).copy()
    injected[:, :, axis] = source[ZERO] + residual - residual[ZERO] + np.deg2rad(DISPLACEMENTS)
    transform = rotation(injected).swapaxes(-1, -2) @ r
    new_a = (transform @ a[..., None])[..., 0]
    new_m = (transform @ m[..., None])[..., 0]
    recovered = frames(new_a, new_m)[0]
    return np.rad2deg(np.unwrap(orientations(recovered)[:, :, axis], axis=-1))


# The extra 19 ticks supply the full residual average at -60 s.
FILTER_TIME = TIME[20:]


def filter_series(theta):
    theta = theta[:, 20:]
    return (
        mean_trailing(theta, 5),
        signal.sosfilt(SOS, theta, axis=-1, zi=ZI * theta[None, :, 0, None])[0],
        signal.sosfiltfilt(SOS, theta, axis=-1),
    )


def decisions(filtered, shift, eligible=PRIMARY):
    result = np.full(len(CASES), ABSTAIN, dtype=np.uint8)
    for i, (sign, d, _, _) in enumerate(CASES):
        if not eligible[i]:
            continue
        positions = np.array([-2, -1, 1.25, 0.75 + d, 1.75 + d, 2.5 + d]) + shift
        angles = np.interp(positions, FILTER_TIME, filtered[i])
        pre, dwell, exit_rate = sign * (angles[1::2] - angles[::2]) / np.diff(positions)[::2]
        if pre >= 3:
            if abs(dwell) <= 1.5:
                if exit_rate >= 3:
                    result[i] = RESUME
                if exit_rate <= -3:
                    result[i] = REVERSE
            if dwell >= 3 and exit_rate >= 3:
                result[i] = CONTINUE
    return result


def test_controls(short, low):
    limit = np.searchsorted(FILTER_TIME, 6.7, side="right")
    zero = np.searchsorted(FILTER_TIME, 0, side="right")
    for series in (short, low):
        for sign in (-1, 1):
            rows = [i for i, case in enumerate(CASES) if case[0] == sign]
            np.testing.assert_allclose(series[rows, :zero] - series[rows[0], :zero], 0, atol=1e-9)
        for i, case in enumerate(CASES):
            if case[3]:
                np.testing.assert_allclose(series[i, :limit], series[i - 1, :limit], atol=1e-9, rtol=0)


def arrays(theta):
    short, low, acausal = filter_series(theta)
    test_controls(short, low)
    scores = [
        *(decisions(trace, offset) for offset in (0, -0.2, 0.2) for trace in (short, low)),
        decisions(acausal, 0),
        decisions(low, DELAY),
    ]
    prefix_difference = max(
        float(np.max(np.ptp(acausal[np.array([case[0] == sign for case in CASES]), :601], axis=0)))
        for sign in (-1, 1)
    )
    return np.stack(scores), prefix_difference


READOUTS = ("trailing", "lowpass", "trailing_minus", "lowpass_minus",
            "trailing_plus", "lowpass_plus", "zero_phase", "delay_aligned")
KEYS = [(c[1], c[2]) for c in CASES if not c[3]]
TRUTH = np.array([c[2] for c in CASES], dtype=np.uint8)


def table(scores):
    matrices = np.zeros((len(READOUTS), 3, 3, 4), dtype=np.int64)
    for index, (d, condition) in zip(np.flatnonzero(PRIMARY), KEYS):
        for pipeline, found in enumerate(scores[:, index]):
            matrices[pipeline, DURATIONS.index(d), condition, found] += 1
    return matrices


def groups(counts):
    dates = defaultdict(list)
    for tag, matrix in sorted(counts.items()):
        dates[tag[:8]].append(matrix / matrix.sum(axis=-1, keepdims=True))
    return {date: np.mean(parts, axis=0) for date, parts in sorted(dates.items())}


def statistics(counts, funnel, prefix_difference):
    by_date = groups(counts)
    dates = [matrix for matrix in by_date.values()]
    if not dates:
        return {"verdict": "inconclusive", "dates": 0, "backgrounds": 0}
    outcome = np.mean(dates, axis=0)

    def interruption(matrix, pipeline, d):
        return (matrix[0, pipeline, d, RESUME, RESUME] + matrix[0, pipeline, d, REVERSE, REVERSE]) / 2

    def gain(matrix, pair):
        return interruption(matrix, pair, 1) - interruption(matrix, pair + 1, 1)

    differences = np.array([gain(matrix, 0) for matrix in dates])
    rng = np.random.default_rng(26122463)
    lower, upper = np.percentile(rng.choice(differences, (9999, len(dates)), replace=True).mean(axis=1), [2.5, 97.5])
    min_deleted = min(
        (np.delete(differences, index).mean() for index in range(len(dates))),
        default=0.0,
    ) if len(dates) > 1 else 0.0
    shifts = [gain(outcome, pair) for pair in (2, 4)]
    supported = Counter()
    for tag, dispositions in funnel.items():
        supported[tag[:8]] += dispositions["eligible"]
    supported_dates = sum(count >= 10 for count in supported.values())
    controls = outcome[0, 0, :, CONTINUE, :]
    checks = {
        "primary_gain": bool(gain(outcome, 0) >= 0.15),
        "date_bootstrap": bool(lower > 0),
        "date_deletion": bool(min_deleted > 0),
        "clock_shifts": bool(min(shifts) > 0),
        "long_interruptions": bool(min(outcome[0, 0, 2, RESUME, RESUME],
                                       outcome[0, 0, 2, REVERSE, REVERSE]) >= 0.8),
        "continuation_recall": bool(np.min(controls[1:, CONTINUE]) >= 0.8),
        "false_interruptions": bool(np.max(controls[:, RESUME] + controls[:, REVERSE]) <= 0.05),
    }
    verdict = "inconclusive" if supported_dates < 8 else ("passes" if all(checks.values()) else "fails")
    return {
        "verdict": verdict, "backgrounds": sum(supported.values()), "tags": len(counts),
        "dates": len(dates), "supported_dates": supported_dates, "checks": checks,
        "backgrounds_per_date": dict(sorted(supported.items())),
        "gain": float(gain(outcome, 0)), "gain_by_date": dict(zip(by_date, differences.tolist())),
        "bootstrap": [float(lower), float(upper)], "minimum_date_deletion": float(min_deleted),
        "clock_shift_gains": [float(item) for item in shifts], "lowpass_delay_s": float(DELAY),
        "delay_aligned_gain": float(interruption(outcome, 0, 1) - interruption(outcome, 7, 1)),
        "acausal_max_prefix_difference_deg": prefix_difference,
        "funnel": dict(sum(funnel.values(), Counter())),
        "weighted_confusion": outcome.tolist(),
        "counts": sum(counts.values()).tolist(),
        "axes": ["yaw", "roll"], "pipelines": READOUTS, "durations": DURATIONS, "states": STATES,
        "versions": [sys.version.split()[0], np.__version__, scipy.__version__],
    }


def run(directories, details=None):
    funnel = defaultdict(Counter)
    totals = {}
    largest_prefix_difference = 0.0
    endpoint = np.searchsorted(TIME, 11)
    for index, (sign, _, _, matched) in enumerate(CASES):
        if matched:
            np.testing.assert_allclose(DISPLACEMENTS[index, endpoint], 66 * sign, atol=1e-12)
    ideal_short = filter_series(DISPLACEMENTS)[0]
    np.testing.assert_array_equal(decisions(ideal_short, 0)[PRIMARY], TRUTH[PRIMARY])
    for tag, anchor, a, m, r, euler in backgrounds(directories, funnel):
        counts = totals.setdefault(tag, np.zeros((2, len(READOUTS), 3, 3, 4), dtype=np.int64))
        for index, axis in enumerate((0, 2)):
            theta = planted(a, m, r, euler, axis)
            scores, difference = arrays(theta)
            largest_prefix_difference = max(largest_prefix_difference, difference)
            counts[index] += table(scores)
            if details is not None:
                details.write(json.dumps([tag, anchor, index, scores[:, PRIMARY].tolist()]) + "\n")
    return statistics(totals, funnel, largest_prefix_difference)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    if args.details is None:
        result = run(args.directories)
    else:
        with args.details.open("w", encoding="utf-8", newline="\n") as handle:
            result = run(args.directories, handle)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
