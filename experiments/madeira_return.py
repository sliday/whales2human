"""Recording-of-origin test. See madeira-return-plan.md. Run with assertions."""

import hashlib
import sys
import wave
from collections import Counter
from itertools import product
from pathlib import Path
from typing import NamedTuple

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.signal import butter, sosfilt

FS = 288000
BIN = FS // 100
SOS = butter(4, [4000, 20000], btype="bandpass", fs=FS, output="sos")


class Trial(NamedTuple):
    block: int
    pace: float
    past: np.ndarray
    gap: float
    target: np.ndarray


def peaks(y):
    frames = y[: len(y) // BIN * BIN].reshape(-1, BIN)
    rms = np.sqrt(np.mean(frames**2, axis=1))
    floor = np.median(sliding_window_view(rms[:-1], 50), axis=1)
    top = np.argmax(abs(frames[50:]), axis=1) + np.arange(50, len(frames)) * BIN
    keep = []
    for i in top[(floor > 0) & (abs(y[top]) > 8 * floor)]:
        if not keep or i - keep[-1] >= FS // 10:
            keep.append(int(i))
    return keep


def unit(x):
    norm = np.linalg.norm(x)
    return x / norm if norm else None


def profile(raw, y, peak):
    span = slice(peak - 288, peak + 3168)
    if np.max(abs(raw[span])) >= 0.99:
        return None
    z = np.sqrt(np.mean(y[span].reshape(-1, 12) ** 2, axis=1))
    z -= np.median(z)
    return unit(np.correlate(z, z, "full")[len(z) - 1 + 44 : len(z) + 168])


def candidates(y, marks, interleaved):
    for i in range(3, len(marks)):
        if marks[i] > 8 * FS:
            break
        if not interleaved:
            yield i, marks[i - 3 : i + 1], 0
            continue
        for j in range(i - 2):
            if marks[i] - marks[j] > 4.5 * FS:
                continue
            ranked = sorted(marks[j : i + 1], key=lambda pos: -abs(y[pos]))
            four = sorted(ranked[:4])
            if (four[0], four[-1]) != (marks[j], marks[i]):
                continue
            threshold = abs(y[ranked[3]])
            if len(ranked) == 4 or abs(y[ranked[4]]) < threshold:
                yield i, four, threshold


def history(raw, y, marks, interleaved):
    for i, four, threshold in candidates(y, marks, interleaved):
        d = np.diff(four)
        if d.min() < FS // 4 or d.max() > 1.5 * FS or 4 * d.max() > 5 * d.min():
            continue
        v = [profile(raw, y, j) for j in four]
        past = None if any(p is None for p in v) else unit(np.mean(v, axis=0))
        return i, np.median(d) / FS, past, threshold
    return None


def panel(path, digest, interleaved):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Check version of {path.name}")
    counts, out = Counter(), []
    with wave.open(str(path), "rb") as f:
        assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (FS, 1, 2)
        for block in range(f.getnframes() // (10 * FS)):
            counts["blocks"] += 1
            raw = np.frombuffer(f.readframes(10 * FS), "<i2") / 32768.0
            y = sosfilt(SOS, raw)
            marks = peaks(y)
            if not interleaved:
                gaps = np.diff([j for j in marks if j <= 8 * FS])
                counts["four by 8s"] += int(len(gaps) >= 3)
                ok = (gaps >= FS // 4) & (gaps <= 1.5 * FS)
                counts["three gaps in range"] += int(
                    np.any(ok[:-2] & ok[1:-1] & ok[2:])
                )
            pick = history(raw, y, marks, interleaved)
            if pick is None:
                counts["no history"] += 1
                continue
            i, pace, past, threshold = pick
            stop = marks[i] + FS // 50 + 1
            short = sosfilt(SOS, raw[:stop])
            before = peaks(short)
            ii, pp, vv, limit = history(raw[:stop], short, before, interleaved)
            assert threshold == limit
            assert (ii, pp) == (i, pace) and before[: i + 1] == marks[: i + 1]
            assert np.array_equal(vv, past)
            if past is None:
                counts["bad history"] += 1
                continue
            counts["attempts"] += 1
            k = next((k for k in marks[i + 1 :] if abs(y[k]) >= threshold), None)
            if k is None or k - marks[i] > 1.8 * FS:
                counts["missing"] += 1
                continue
            target = profile(raw, y, k)
            if target is None:
                counts["bad return"] += 1
                continue
            out.append(Trial(block, pace, past, (k - marks[i]) / FS, target))
    print(path.name, dict(counts), "scored", len(out))
    return counts["attempts"], out


def win(margin):
    return 0.5 if abs(margin) <= 1e-12 else float(margin > 0)


def compare(a, b):
    # For larger sums of profile similarities take the pairing as given.
    profile_score = win((a.past - b.past) @ (a.target - b.target))
    h, k, u, v = [int(z.argmax()) for z in (a.past, b.past, a.target, b.target)]
    lag = win(abs(h - v) + abs(k - u) - abs(h - u) - abs(k - v))
    pace = np.array([a.pace, b.pace])
    gap = np.array([a.gap, b.gap])
    predictions = np.stack([pace, 0.75 * pace + 0.25 * pace[::-1]])
    true = np.mean(abs(predictions - gap), axis=1)
    swapped = np.mean(abs(predictions - gap[::-1]), axis=1)
    time = win(2 * (swapped[0] - true[0]))
    assigned = profile_score * true + (1 - profile_score) * swapped
    return [
        a.block,
        b.block,
        abs(h - k),
        profile_score,
        time,
        lag,
        *true * 1000,
        *assigned * 1000,
    ]


def summarize(left, right):
    n, x = left
    m, y = right
    print("pairs attempted", n * m, "missing", n * m - len(x) * len(y))
    if not x or not y:
        print("no complete pairs")
        return
    data = np.array([compare(a, b) for a, b in product(x, y)])
    for label, rows in [("all", data), ("lag apart", data[data[:, 2] >= 6])]:
        print(label, len(rows))
        if not len(rows):
            continue
        scores = rows[:, 3:].mean(0)
        print(
            "profile clock lag own blend assigned-own assigned-blend", scores.round(6)
        )
        print("wins and ties", (rows[:, 3:6] == 1).sum(0), (rows[:, 3:6] == 0.5).sum(0))
        gains = scores[[3, 5]] - scores[[4, 6]]
        print(
            "gains and assigned minus true",
            gains.round(6),
            round(gains[1] - gains[0], 6),
        )
    # Post hoc, also check the gains and locate a sign reversal.
    known = data[:, 6] - data[:, 7]
    assigned = data[:, 8] - data[:, 9]
    stats = np.column_stack([data[:, 3], known, assigned, assigned - known])
    omitted = [
        stats[data[:, i] != j].mean(axis=0)
        for i in (0, 1)
        if len(set(data[:, i])) > 1
        for j in sorted(set(data[:, i]))
    ]
    if omitted:
        print("omit one, accuracy and gains and difference")
        print("min", np.min(omitted, axis=0).round(6))
        print("max", np.max(omitted, axis=0).round(6))
    misses = data[data[:, 3] == 0]
    if len(misses):
        print("first error, zero-based blocks and scores", misses[0].round(6))
    flips = data[(known < -1e-9) & (assigned > 1e-9)]
    if len(flips):
        print("first reversal, zero-based blocks and scores", flips[0].round(6))


if __name__ == "__main__":
    plan = Path(__file__).with_name("madeira-return-plan.md").read_text(encoding="utf8")
    inputs = [r.split() for r in plan.splitlines() if r.endswith("_Pm.wav")]
    assert len(inputs) == 3
    for interleaved in (False, True):
        print("interleaved" if interleaved else "consecutive")
        a, b, c = [
            panel(Path(sys.argv[1]) / name, digest, interleaved)
            for digest, name in inputs
        ]
        for left in (a, b):
            summarize(left, c)
