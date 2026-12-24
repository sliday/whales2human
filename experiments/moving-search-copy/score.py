"""Reproduce the frozen moving-copy comparison on the three S08 track tables."""

import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

import numpy as np


DATA = Path(__file__).resolve().parents[1] / "beat-pace-trains.txt"
DIGEST = "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398"
DATES = ("2017-07-16", "2017-09-18", "2017-10-28")
SECOND = 100_000
MINUTE = 60 * SECOND
SCALE = 1000
TOL = 1000 * SCALE
OFFSET_STEP = 500 * SCALE
OFFSETS = np.arange(-SECOND, SECOND + 1, 500)
SLOPES = range(-10, 11)
ARMS = ("real", "plant", "rotation")
MODELS = ("moving", "fixed")


def records():
    data = DATA.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected #1171 track table digest")
    for line in data.decode("utf-8").splitlines():
        clicks, ways = line.split(" | ")
        date, track, *ticks = clicks.split()
        first_bin, *delays = ways.split()
        directions = {
            int(first_bin) + index: int(delay)
            for index, delay in enumerate(delays)
            if delay != "-"
        }
        yield date, int(track), np.cumsum(np.array(ticks, dtype=np.int64)), directions


def ranges_and_tracks(source):
    tracks = {}
    windows = defaultdict(list)
    for date, track, times, directions in source:
        tracks[date, track] = times
        cuts = np.r_[0, np.flatnonzero(np.diff(times // MINUTE)) + 1, len(times)]
        for start, end in zip(cuts[:-1], cuts[1:], strict=True):
            minute = int(times[start] // MINUTE)
            part = times[start:end] - minute * MINUTE
            past = part[part < 30 * SECOND]
            if len(past) < 16:
                continue
            gaps = np.diff(past)
            twice_median = int(2 * np.median(gaps))
            if not 60_000 <= twice_median <= 400_000:
                continue
            if 2 * np.count_nonzero(4 * abs(2 * gaps - twice_median) <= twice_median) < len(gaps):
                continue
            bins = {
                bin_number: directions[bin_number]
                for bin_number in range(minute * 6, minute * 6 + 3)
                if bin_number in directions
            }
            windows[date, minute].append((track, part, bins))
    return windows, tracks


def copy_veto(a, b, units=1):
    a, b = np.diff(a), np.diff(b)
    for lag in range(-25, 26):
        start, stop = max(0, lag), min(len(a), len(b) + lag)
        if stop - start >= 12:
            hits = abs(a[start:stop] - b[start-lag:stop-lag]) < 150 * units
            if np.convolve(hits, np.ones(12, dtype=int), "valid").max() >= 10:
                return True
    return False


def match(a, b):
    if not len(a) or not len(b):
        return 0
    if np.all(np.diff(a) > 2 * TOL) and np.all(np.diff(b) > 2 * TOL):
        indices = np.searchsorted(b, a - TOL)
        padded = np.r_[b, np.iinfo(np.int64).max // 2]
        return int(np.count_nonzero(padded[indices] <= a + TOL))
    i = j = count = 0
    while i < len(a) and j < len(b):
        delta = a[i] - b[j]
        if abs(delta) <= TOL:
            i, j, count = i + 1, j + 1, count + 1
        elif delta < 0:
            i += 1
        else:
            j += 1
    return count


def affine(times, slope, offset):
    return SCALE * times + slope * (times - 15 * SECOND) + SCALE * offset


def interval(times, lo, hi):
    return times[(times >= lo) & (times < hi)]


def pair_counts(a, b, slope, offset, start, stop, lo, hi):
    sa = affine(interval(a, start * SECOND, stop * SECOND), slope, offset)
    sa = interval(sa, lo * SECOND * SCALE, hi * SECOND * SCALE)
    sb = interval(b, lo * SECOND * SCALE, hi * SECOND * SCALE)
    return len(sa), len(sb), match(sa, sb)


def ranking(slope, offset):
    return abs(slope), abs(offset), slope, offset


def fit(a, b):
    a = interval(a, 0, 30 * SECOND)
    b = interval(b, 2 * SECOND * SCALE, 28 * SECOND * SCALE)
    lo, hi = 2 * SECOND * SCALE, 28 * SECOND * SCALE
    grid = []
    for slope in SLOPES:
        mapped = affine(a, slope, 0)
        lower = np.maximum(b[:, None] - TOL, lo) - mapped
        upper = np.minimum(b[:, None] + TOL, hi - 1) - mapped
        left = np.maximum(-200, -np.floor_divide(-lower, OFFSET_STEP))
        right = np.minimum(200, np.floor_divide(upper, OFFSET_STEP))
        valid = left <= right
        rises = np.bincount(left[valid] + 200, minlength=402)
        falls = np.bincount(right[valid] + 201, minlength=402)
        grid.append(np.cumsum(rises - falls)[:-1])

    upper = np.array(grid)
    results = []
    for moving in (True, False):
        scores = upper if moving else upper[10:11]
        slopes = SLOPES if moving else (0,)
        best = (-1, ranking(0, 0))
        bound = int(scores.max())
        while bound >= best[0]:
            candidates = [
                ranking(slopes[i], int(OFFSETS[j])) for i, j in np.argwhere(scores == bound)
            ]
            for order in sorted(candidates):
                if bound == best[0] and order >= best[1]:
                    break
                _, _, slope, offset = order
                mapped = interval(affine(a, slope, offset), lo, hi)
                count = match(mapped, b)
                if count > best[0] or (count == best[0] and order < best[1]):
                    best = (count, order)
                if count == bound:
                    break
            if bound == 0:
                break
            bound -= 1
        results.append(best[1][-2:])
    return results


def plant(a):
    ordinal = np.arange(len(a))
    # The chosen slope also yields sub-tick planted arrival times.
    mapped = affine(a, 6, 35_000) + (2 - ordinal % 5) * 100 * SCALE
    mapped = mapped[(ordinal + 1) % 7 != 0]
    return interval(mapped, 0, MINUTE * SCALE)


def rotate(b):
    return np.sort((b + 10 * SECOND) % MINUTE) * SCALE


def evaluate(a, b):
    values = {}
    for model, (slope, offset) in zip(MODELS, fit(a, b), strict=True):
        fit_counts = pair_counts(a, b, slope, offset, 0, 30, 2, 28)
        test_counts = pair_counts(a, b, slope, offset, 30, 60, 32, 58)
        counts = (fit_counts, test_counts)
        covered = all(min(na, nb) >= 12 for na, nb, _ in counts)
        compatible = covered and all(5 * hits >= 4 * max(na, nb) for na, nb, hits in counts)
        values[model] = (slope, offset, *fit_counts, *test_counts, int(covered), int(compatible))
    return values


def cases(windows, tracks):
    veto_cache = {}
    for (date, minute), entries in sorted(windows.items()):
        for (a_id, a, a_bins), (b_id, b, b_bins) in combinations(sorted(entries), 2):
            shared = a_bins.keys() & b_bins.keys()
            if not shared or abs(sum(a_bins[k] - b_bins[k] for k in shared)) < 10_000 * len(shared):
                continue
            key = date, a_id, b_id
            if key not in veto_cache:
                veto_cache[key] = copy_veto(tracks[date, a_id], tracks[date, b_id])
            yield key, minute, int(veto_cache[key]), a, b


def rows():
    windows, tracks = ranges_and_tracks(records())
    for (date, a_id, b_id), minute, old, a, b in cases(windows, tracks):
        row = {"date": date, "minute": minute, "a": a_id, "b": b_id, "old": old}
        for arm, target in zip(ARMS, (b * SCALE, plant(a), rotate(b)), strict=True):
            row[f"{arm}_old_minute"] = int(copy_veto(a * SCALE, target, units=SCALE))
            for model, counts in evaluate(a, target).items():
                for label, count in zip(
                    ("slope", "offset", "fit_a", "fit_b", "fit_hits", "test_a", "test_b", "test_hits",
                     "covered", "compatible"), counts, strict=True
                ):
                    row[f"{arm}_{model}_{label}"] = count
        yield row


def summary(table):
    per_minute = defaultdict(int)
    for row in table:
        if not row["old"]:
            per_minute[row["date"], row["minute"]] += 1
    prolific = min(per_minute, key=lambda key: (-per_minute[key], key)) if per_minute else None
    print("prolific_minute", prolific, per_minute[prolific])
    for label, date_set, drop in (
        ("all", DATES, None),
        ("omit_minute", DATES, prolific),
        *((f"omit_{date}", tuple(d for d in DATES if d != date), None) for date in DATES),
    ):
        rates = defaultdict(list)
        for date in date_set:
            selected = [r for r in table if r["date"] == date and (date, r["minute"]) != drop]
            survivors = [r for r in selected if not r["old"]]
            comparable = [
                r for r in survivors if all(r[f"{arm}_{model}_covered"] for arm in ARMS for model in MODELS)
            ]
            print(label, date, "eligible", len(selected), "prior_veto", len(selected) - len(survivors),
                  "common_coverage", len(comparable))
            for arm in ARMS:
                old_minute = sum(r[f"{arm}_old_minute"] for r in comparable)
                for model in MODELS:
                    covered = sum(r[f"{arm}_{model}_covered"] for r in survivors)
                    total_hits = sum(r[f"{arm}_{model}_compatible"] for r in survivors)
                    hits = sum(r[f"{arm}_{model}_compatible"] for r in comparable)
                    print(f"  {arm} {model} {hits}/{len(comparable)}; separate {total_hits}/{covered}; "
                          f"old minute {old_minute}/{len(comparable)}")
                    if comparable:
                        rates[arm, model].append(hits / len(comparable))
        for (arm, model), values in rates.items():
            value = f"{sum(values) / len(values):.6f}" if len(values) == len(date_set) else "NA"
            print(label, "equal_date", arm, model, value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true")
    options = parser.parse_args()
    table = list(rows())
    if options.cases and table:
        writer = csv.DictWriter(sys.stdout, fieldnames=table[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    elif not options.cases:
        summary(table)


if __name__ == "__main__":
    main()
