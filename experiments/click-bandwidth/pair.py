"""Lock two-hydrophone matches before evaluating the reduced frequency bands."""
import argparse
from collections import Counter
import csv
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score
from pair_inputs import CHANNELS, FILES, RATE, SECONDS, hashes, slice_name, verify

PIECE = 120 * RATE
BLOCK = RATE // 4
RADIUS = 1600
HALF = 35
LIMIT = 36
SHIFT = 13_700


def pieces(directory):
    digests = hashes()
    for filename, start in FILES.items():
        paths = [directory / slice_name(filename, key) for key in CHANNELS]
        for path in paths:
            verify(path, digests[path.name])
        top, side = [np.memmap(path, dtype="<f4", mode="r") for path in paths]
        for pos in range(0, SECONDS * RATE, PIECE):
            raw = np.array([top[pos:pos + PIECE], side[pos:pos + PIECE]], dtype=float)
            if (not np.isfinite(raw).all() or np.any(np.ptp(raw, axis=1) == 0)
                    or np.array_equal(raw[0], raw[1])):
                raise ValueError(f"Invalid pair in {filename} at sample {pos}")
            yield filename[:10], start * RATE + pos, raw


def snippet(signal, center, half=HALF):
    return signal[center - half:center + half + 1]


def delay(top, side, center):
    """Find a unique positive short-waveform match within the array aperture."""
    pulse = snippet(top, center)
    windows = sliding_window_view(snippet(side, center, HALF + LIMIT), len(pulse))
    norms = np.linalg.norm(windows, axis=1) * np.linalg.norm(pulse)
    corr = np.divide(windows @ pulse, norms, out=np.zeros(len(windows)), where=norms > 0)
    best = np.argmax(corr)
    rivals = np.abs(np.arange(len(corr)) - best) >= 10
    if corr[best] < .70 or np.max(corr[rivals]) >= corr[best] - .05:
        return None
    return int(best - LIMIT)


def flat_peak(signal, center):
    window = snippet(signal, center, RADIUS)
    plateau = (window[1:-1] == window[:-2]) & (window[1:-1] == window[2:])
    return np.any(plateau & (abs(window[1:-1]) == np.max(abs(window))))


def match(top, side, raw_top, raw_side, center):
    offset = delay(top, side, center)
    if offset is None:
        return None, "waveform"
    start = center // BLOCK * BLOCK
    amplitude = np.max(abs(snippet(side, center + offset)))
    if amplitude <= 0 or amplitude < 12 * np.median(abs(side[start:start + BLOCK])):
        return None, "weak"
    if flat_peak(raw_top, center) or flat_peak(raw_side, center + offset):
        return None, "flat"
    return offset, "matched"


def early_path(top, side, center, offset, ref):
    """Return a signed repeat location and a diagnostic, never a score filter."""
    mate = max((center - ref, center + ref), key=lambda t: abs(top[t]))
    span = mate - center
    if abs(top[mate]) < .25 * abs(top[center]):
        return span, "faint"
    other = delay(top, side, mate)
    if other is None or abs(other - offset) > 3:
        return span, "delay"
    for trace, main, repeat in ((top, center, mate), (side, center + offset, mate + other)):
        first = min(main, repeat)
        earlier = trace[first - 800:first - 50 + 1]
        if np.max(abs(earlier)) >= .5 * np.max(abs(snippet(trace, main))):
            return span, "earlier"
    return span, "early"


def references(raw, base, counts, direct):
    top, side = [score.band(trace, RATE, 15_000) for trace in raw]
    shifted = np.roll(side, -SHIFT)
    shifted_raw = np.roll(raw[1], -SHIFT)
    screens = Counter()
    for center in score.candidate_centers(top, RATE, "S09", screens, base):
        ref = score.lag(snippet(top, center, RADIUS), RATE, reference=True, direct=direct)
        if ref is None:
            counts["no_ref"] += 1
            continue
        decoy, _ = match(top, shifted, raw[0], shifted_raw, center)
        counts["decoys"] += int(decoy is not None)
        offset, reason = match(top, side, raw[0], raw[1], center)
        counts[reason] += 1
        if offset is None:
            continue
        side_ref = score.lag(snippet(side, center + offset, RADIUS), RATE, reference=True, direct=direct)
        span, flag = early_path(top, side, center, offset, ref)
        counts["agree"] += int(score.hit(ref, side_ref, RATE))
        counts["missing"] += int(side_ref is None)
        counts["early"] += int(flag == "early")
        yield base + center, offset, ref, side_ref, span, flag
    counts.update(screens)


def lock(directory, target, direct):
    totals = {}
    columns = ("blocks", "level", "edge", "local", "no_ref", "waveform", "weak",
               "flat", "matched", "decoys", "agree", "missing", "early")
    with (target / "references.csv").open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("date", "sample", "delay", "top", "side", "repeat", "path"))
        for date, base, raw in pieces(directory):
            counts = totals.setdefault(date, Counter())
            for row in references(raw, base, counts, direct):
                writer.writerow((date, *row))
    with (target / "screens.csv").open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("date", *columns))
        for date, counts in totals.items():
            if counts["blocks"] != sum(counts[key] for key in columns[1:9]):
                raise ValueError(f"Unaccounted blocks on {date}")
            writer.writerow([date, *(counts[key] for key in columns)])


def read_csv(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def evaluate(directory, target, direct):
    # Only proceed from the exact decisions published before band comparison.
    for name in ("references.csv", "screens.csv"):
        if (target / name).read_bytes() != (HERE / name).read_bytes():
            raise ValueError(f"Reproduce the locked {name} before scoring")
    decisions = read_csv(target / "references.csv")
    screens = read_csv(target / "screens.csv")
    totals = {row["date"]: Counter() for row in screens}
    with (target / "bands.csv").open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("date", "sample", "top", "lag11", "lag7", "hit11", "hit7"))
        for date, base, raw in pieces(directory):
            wide, narrow = [score.band(raw[1], RATE, high) for high in (11_000, 7_000)]
            counts = totals[date]
            for row in decisions:
                sample = int(row["sample"])
                if row["date"] != date or not base <= sample < base + PIECE:
                    continue
                center = sample - base + int(row["delay"])
                ref = int(row["top"])
                lag11, lag7 = [score.lag(snippet(view, center, RADIUS), RATE, direct=direct)
                               for view in (wide, narrow)]
                hit11, hit7 = [int(score.hit(ref, lag, RATE)) for lag in (lag11, lag7)]
                writer.writerow((date, sample, ref, lag11, lag7, hit11, hit7))
                counts.update(n=1, hit11=hit11, hit7=hit7, missing11=int(lag11 is None),
                              missing7=int(lag7 is None), both=hit11 * hit7)
                if row["path"] == "early":
                    counts.update(early=1, early11=hit11, early7=hit7)
                if row["side"] and score.hit(ref, int(row["side"]), RATE):
                    counts.update(agree=1, agree11=hit11, agree7=hit7)
    report(screens, totals, target)


def report(screens, totals, target):
    columns = ("n", "hit11", "hit7", "missing11", "missing7", "both",
               "early", "early11", "early7", "agree", "agree11", "agree7")
    gains = {}
    veto = False
    successes = 0
    with (target / "paired-results.csv").open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("date", *columns))
        for row in screens:
            date = row["date"]
            counts = totals[date]
            n = counts["n"]
            if (n, counts["early"], counts["agree"]) != tuple(int(row[k]) for k in ("matched", "early", "agree")):
                raise ValueError(f"Count mismatch on {date}")
            writer.writerow([date, *(counts[key] for key in columns)])
            if n >= 10:
                gains[date] = (counts["hit11"] - counts["hit7"]) / n
                successes += int(counts["hit11"] * 10 >= 9 * n)
                veto |= 10 * int(row["decoys"]) >= n
    if len(gains) < 3:
        print("Inconclusive coverage", len(gains), "eligible dates")
        return
    gain = mean(gains.values())
    print(f"Gain {100 * gain:+.4f} pp, recovery target on {successes}/{len(gains)} dates")
    for date, delta in gains.items():
        omitted = mean(v for k, v in gains.items() if k != date)
        print(f"{date} {100 * delta:+.4f} pp, omitting it {100 * omitted:+.4f} pp")
    if veto:
        print("Inconclusive pairing")
    else:
        print("Target held" if successes >= 3 and gain >= .10 else "Target failed")


def planted():
    score.planted()
    t = np.arange(BLOCK) - 10_000
    pulse = np.exp(-(t / 7) ** 2) * np.cos(2 * np.pi * .065 * t)
    top = pulse + .8 * np.roll(pulse, 400)
    raw = np.stack((top, np.roll(top, -17)))
    for direct in (False, True):
        counts = Counter()
        rows = list(references(raw, 0, counts, direct))
        assert rows == [(10_000, -17, 400, 400, 400, "early")], rows
        assert counts["decoys"] == 0
        for high in (11_000, 7_000):
            trace = score.band(raw[1], RATE, high)
            assert score.lag(snippet(trace, 9983, RADIUS), RATE, direct=direct) == 400
    print("Planted pair recovered at -17 samples with 4 ms lag. Shifted decoy rejected.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("planted", "lock", "score"))
    parser.add_argument("directory", type=Path, nargs="?")
    parser.add_argument("target", type=Path, nargs="?")
    parser.add_argument("--direct", action="store_true")
    args = parser.parse_args()
    if args.step == "planted":
        planted()
    elif args.directory is None or args.target is None:
        parser.error("specify input and output directories")
    else:
        args.target.mkdir(parents=True, exist_ok=True)
        if args.step == "lock":
            lock(args.directory, args.target, args.direct)
        else:
            evaluate(args.directory, args.target, args.direct)
