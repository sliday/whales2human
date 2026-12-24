"""Independently check exposure membership and loss from an original replay."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from hashlib import sha256
import math
from pathlib import Path
from statistics import fmean

import rdata

TAGS = ("sw05_199a", "sw05_199b", "sw05_199c")
STEP = 600
HOUR = 36000


def timelines(path):
    selected = defaultdict(list)
    for r in rdata.read_rda(path)["mtab"].itertuples():
        if r.Tag_ID in TAGS:
            selected[r.Tag_ID].append(r)
    return {tag: sorted(selected[tag], key=lambda r: r.Start_UTC) for tag in TAGS}


def direct_ticks(path, tracks):
    origins = {
        tag: round(track[0].Start_UTC - track[0].sfromtot)
        for tag, track in tracks.items()
    }
    assert tuple(origins.values()) == tuple(
        int(datetime.fromisoformat(f"2005-07-18T{h}").replace(tzinfo=timezone.utc).timestamp())
        for h in ("11:05:47", "12:43:15", "14:57:12")
    )
    starts = set()
    match = Counter()
    keys = {
        (tag, round(row.sfromtot)): row.sfromtot
        for tag, track in tracks.items() for row in track
    }
    with path.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            tag = row["tagid"]
            if tag not in tracks:
                continue
            elapsed = float(row["sfromtot"])
            partner = keys.get((tag, round(elapsed)))
            if partner is not None:
                assert abs(partner - elapsed) <= .201
                match[row["experiment"]] += 1
            if row["experiment"] == "SON 05":
                starts.add(round(10 * (origins[tag] + elapsed)))
    assert match == {"SON 05": 152, "post SON 05": 2473}
    assert len(keys) - match.total() == 485
    # Integer ticks let the check use direct membership rather than merged intervals.
    return sorted({instant for t in starts for instant in range(t, t + STEP)})


def reconstructed_cases(tracks):
    result = {}
    times = {tag: [round(10 * r.Start_UTC) for r in rows] for tag, rows in tracks.items()}
    base_tick = min(t[0] for t in times.values())
    for tag, rows in tracks.items():
        other_tags = [peer for peer in TAGS if peer != tag]
        for i, row in enumerate(rows):
            now = times[tag][i]
            if i < 3 or not all(valid(r) and math.isfinite(r.depth_first) for r in rows[i - 3:i + 1]):
                continue
            windows = [(now - 3 * STEP, now + STEP)]
            pointers, donor_flags = [], []
            for peer in other_tags:
                times_peer = times[peer]
                end_bin = bisect_right(times_peer, now - 2 * STEP) - 1
                latest_depth = bisect_right(times_peer, now) - 1
                if end_bin < 2 or times_peer[end_bin] <= now - 3 * STEP or latest_depth < 3:
                    break
                donor = tracks[peer]
                bins = donor[end_bin - 2:end_bin + 1][::-1]
                depths = [donor[latest_depth], donor[latest_depth - 3]]
                if not all(valid(r) for r in bins) or not all(
                    r.Session == "Baseline" and math.isfinite(r.depth_first) for r in depths
                ):
                    break
                windows.append((times_peer[end_bin - 2], times_peer[end_bin] + STEP))
                # Represent an instantaneous boundary as one check tick.
                windows.extend((times_peer[j], times_peer[j] + 1) for j in (latest_depth, latest_depth - 3))
                pointers.extend(r.Index for r in bins)
                donor_flags.append([int(r.nBUZZ > 0) for r in bins])
            else:
                delta = [a - c for a, c in zip(*donor_flags)]
                informative = delta[0] != delta[1] or delta[2] != delta[1]
                result[(tag, row.Index)] = (now, (now - base_tick) // HOUR, pointers,
                                             int(row.nBUZZ > 0), informative, windows)
    return result


def valid(row):
    return row.Session == "Baseline" and math.isfinite(row.nBUZZ) and row.nBUZZ >= 0


def impacted(ticks, cases, shift):
    output = set()
    for key, (_, _, _, _, _, windows) in cases.items():
        for lo, hi in windows:
            i = bisect_left(ticks, lo - shift)
            if i < len(ticks) and ticks[i] < hi - shift:
                output.add(key)
                break
    return output


def loss(predictions, keys, index):
    return fmean((predictions[k][index] - predictions[k][0]) ** 2 for k in keys)


def gain(predictions, keys):
    return loss(predictions, keys, 1) - loss(predictions, keys, 2)


def check(s23, s148m, predictions):
    assert sha256(s23.read_bytes()).hexdigest() == "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
    assert sha256(s148m.read_bytes()).hexdigest() == "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
    tracks = timelines(s148m)
    ticks = direct_ticks(s23, tracks)
    cases = reconstructed_cases(tracks)
    assert len(cases) == 1989
    baseline = min(round(10 * rows[0].Start_UTC) for rows in tracks.values())
    archive_end = max(round(10 * rows[-1].Start_UTC) for rows in tracks.values()) + STEP
    views = defaultdict(dict)
    with predictions.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            key = row["tag"], int(row["row"])
            view = views[row["view"]]
            assert key not in view
            tick, hour, pointers, y, _, _ = cases[key]
            assert tick == int(row["tick"]) and hour == int(row["hour"])
            assert pointers == [int(row[k]) for k in ("a0", "a1", "a2", "c0", "c1", "c2")]
            assert y == int(row["y"])
            p, q = float(row["anonymous"]), float(row["named"])
            assert 0 <= p <= 1 and 0 <= q <= 1
            view[key] = y, p, q

    def expected(excluded):
        retained = cases.keys() - excluded
        groups = defaultdict(list)
        for key in retained:
            groups[key[0]].append(cases[key])
        fits = {
            (tag, hour): len({
                y for tick, _, _, y, _, _ in groups[tag]
                if tick < baseline + hour * HOUR - 5 * STEP
                or tick >= baseline + (hour + 1) * HOUR + 5 * STEP
            }) == 2
            for tag, group in groups.items() for hour in {r[1] for r in group}
        }
        return {key for key in retained if fits[key[0], cases[key][1]]}

    original = views.pop("original")
    refit = views.pop("refit")
    affected = impacted(ticks, cases, 0)
    assert original.keys() == expected(set()) and refit.keys() == expected(affected)
    count = Counter(key[0] for key in affected)
    assert [count[tag] for tag in TAGS] == [44, 46, 45]
    assert len({cases[k][1] for k in affected}) == 3
    assert sum(original[k][0] for k in original) == 349
    assert sum(refit[k][0] for k in refit) == 324
    main_keys = sorted(original.keys() & refit.keys())
    actual = gain(refit, main_keys) - gain(original, main_keys)
    assert round(actual, 9) == -.000000972
    assert [round(loss(refit, main_keys, j), 9) for j in (1, 2)] == [.079611346, .080389083]
    actual_support = [k for k in main_keys if cases[k][3] and cases[k][4]]
    assert len(actual_support) == 108 and len({cases[k][1] for k in actual_support}) == 9

    matched = []
    for shift in range(math.ceil((baseline - ticks[0]) / STEP),
                       (archive_end - ticks[-1] - 1) // STEP + 1):
        if abs(shift) < 10:
            continue
        excluded = impacted(ticks, cases, shift * STEP)
        sizes = Counter(key[0] for key in excluded)
        if all(abs(sizes[tag] - count[tag]) <= max(5, math.ceil(count[tag] / 5)) for tag in TAGS):
            matched.append((shift, excluded))
    assert len(matched) == 33
    reproduced = 0
    for shift, excluded in matched:
        keys = sorted(original.keys() & expected(excluded))
        support = [k for k in keys if cases[k][3] and cases[k][4]]
        assert len(support) >= 20 and len({cases[k][1] for k in support}) >= 3
        stored = views.pop(f"control {shift}")
        assert sorted(stored) == keys
        reproduced += abs(gain(stored, keys) - gain(original, keys)) >= abs(actual)
    assert reproduced == 33 and not views
    print(f"Checked {len(original)} original, {len(affected)} overlaps, {len(main_keys)} retained, "
          f"{reproduced}/{len(matched)} controls at least as large. Refit shift {actual:+.9f}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s23", type=Path)
    parser.add_argument("s148m", type=Path)
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    check(args.s23, args.s148m, args.predictions)
