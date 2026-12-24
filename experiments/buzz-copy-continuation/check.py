"""Independently enumerate eligible rows and confirm detector-time matches."""
import argparse
import itertools
import json
import os
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import mean

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[name] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import GROUPS, epoch, load


def openings(time, clip):
    output = []
    end = bisect_left(time, 2_000_000)
    for i in range(end - 6):
        if any(clip[i:i+7]):
            continue
        points = time[i:i+7]
        gaps = [b-a for a, b in zip(points, points[1:])]
        if (min(gaps) >= 12_000 and max(gaps) <= 200_000 and max(gaps)-min(gaps) >= 15_000
                and sum(abs(a-b) >= 5000 for a, b in zip(gaps, gaps[1:])) >= 2):
            output.append(points)
    return output


def establish(a, b):
    best = None
    shifts = []
    first = None
    for one in a:
        for two in b:
            dx = [y-x for x, y in zip(one, two)]
            if max(dx) - min(dx) > 4000:
                continue
            center = sorted(dx)[3]
            errors = [abs(t-center) for t in dx]
            worst = max(errors)
            if worst > 2000:
                continue
            loss = worst, sum(errors)
            if best is None or loss < best:
                best, shifts = loss, [center]
                first = one[-1], center
            elif loss == best:
                shifts.append(center)
    if not shifts:
        return "no anchor", None
    if max(shifts)-min(shifts) > 2000:
        return "ambiguous anchor", None
    return "anchor", first


def summarize(left, right):
    a, ca, da, ia = left
    b, cb, db, ib = right
    outcome, first = establish(ia, ib)
    if first is None:
        return outcome, None, None
    anchor, offset = first
    lo = anchor + 250_000
    hi = lo + 1_250_000
    if hi > da or lo + offset < 0 or hi + offset > db:
        return "window outside mark", None, None
    a = [t for t, clip in zip(a, ca) if not clip and lo <= t < hi]
    b = [t-offset for t, clip in zip(b, cb) if not clip and lo+offset <= t < hi+offset]
    last = 0
    matches = 0
    for t in a:
        i = bisect_left(b, t-5000, lo=last)
        if i == len(b):
            break
        if b[i] <= t+5000:
            matches += 1
            last = i+1
    counts = [len(a), len(b)]
    success = matches >= 18 and 20 * matches >= 17 * max(counts)
    return "pass" if success else "continuation failed", matches, counts


def convert(mark, perturbed=False):
    detects = [(int(t), bool(c)) for t, c in zip(mark.time, mark.clip)]
    if perturbed:
        moved = [(t+50_000+(i%3-1)*1000, c) for i, (t, c) in enumerate(detects, 1) if i%10]
        detects = [(t, c) for t, c in moved if t < mark.duration]
    time = [t for t, _ in detects]
    clip = [c for _, c in detects]
    return time, clip, mark.duration, openings(time, clip)


def independently_check(folder, details):
    marks, minute_starts = load(folder)
    flat = {x.key: x for marks_on_tag in marks.values() for x in marks_on_tag}
    series = {key: convert(mark) for key, mark in flat.items()}
    prefix = {key: sum(t < 2_000_000 and not c for t, c in zip(time, clip))
              for key, (time, clip, _, _) in series.items()}
    clock = {}
    for date, tags, _, cutoff in GROUPS:
        clock[date] = tags, None if cutoff is None else epoch(date)+cutoff*1_000_000

    @lru_cache(maxsize=None)
    def outcome(a, b):
        return summarize(series[a], series[b])

    for shift in (0, -30, 30):
        dt = shift * 1_000_000
        for date, (tags, cutoff) in clock.items():
            computed = {}
            for a, b in itertools.combinations(tags, 2):
                mask = {x: sorted(t+(dt if x==b else 0) for t in minute_starts[x]) for x in (a,b)}
                def valid(x):
                    low = x.start + (dt if x.tag == b else 0) - 120_000_000
                    high = low + x.duration + 240_000_000
                    if cutoff is not None and high > cutoff:
                        return False
                    for grid in mask.values():
                        j = bisect_left(grid, low-59_999_999)
                        if j == len(grid) or grid[j] > low:
                            return False
                        while grid[j]+60_000_000 < high:
                            j += 1
                            if j == len(grid) or grid[j]-grid[j-1] != 60_000_000:
                                return False
                    return True
                eligible_b = [y for y in marks[b] if valid(y)]
                for x in filter(valid, marks[a]):
                    for y in eligible_b:
                        if abs(x.start-y.start-dt) > 120_000_000:
                            continue
                        decoys = []
                        p = prefix[y.key]
                        if p > 0:
                            for z in eligible_b:
                                dz = abs(z.start-y.start)
                                if (abs(x.start-z.start-dt) > 120_000_000 and dz <= 1_800_000_000
                                        and .8 <= z.duration/y.duration <= 1.25
                                        and .8 <= prefix[z.key]/p <= 1.25):
                                    decoys.append((dz, z.start, z.key))
                        order = [key for _, _, key in sorted(decoys)[:3]]
                        computed[x.key,y.key] = outcome(x.key,y.key), [
                            (key, outcome(x.key,key)) for key in order]
            if details is not None:
                original = {}
                for row in details["rows"][str(shift)][date]:
                    def fields(result):
                        return result["status"], result.get("matched"), result.get("counts")
                    original[row["a"], row["b"]] = fields(row["real"]), [
                        (k, fields(r)) for k, r in row["control"]]
                if computed != original:
                    difference = {key for key in computed.keys() | original.keys()
                                  if computed.get(key) != original.get(key)}
                    raise ValueError(f"Replay disagrees on {len(difference)} pairs for {date} at {shift}")
            real, decoy, rates = Counter(), Counter(), defaultdict(list)
            for (a, _), (value, controls) in computed.items():
                real[value[0]] += 1
                decoy.update(v[0] for _, v in controls)
                if controls:
                    rates[a].append((value[0] == "pass", mean(v[0]=="pass" for _, v in controls)))
            count_a = len(rates)
            both_openings = sum(bool(series[a][3]) and bool(series[b][3]) for a, b in computed)
            contrast = mean(mean(x-y for x,y in cases) for cases in rates.values()) if rates else None
            exact = perturbed = 0
            if shift == 0:
                exact = sum(summarize(series[key],series[key])[0]=="pass" for key in rates)
                perturbed = sum(summarize(series[key],convert(flat[key], True))[0]=="pass" for key in rates)
            print(shift, date, "real", dict(real), "controls", dict(decoy), "comparable A", count_a,
                  "both with eligible openings", both_openings,
                  "contrast", contrast, "plants", exact, perturbed)
            if details is not None:
                parent = details["summary"][str(shift)][date]
                assert parent["exact"] == exact and parent["perturbed"] == perturbed
                assert parent["comparable_a"] == count_a
                assert parent["real"] == real and parent["control"] == decoy
    if details is not None:
        print("All real and control pairs, statuses and continuation counts agree.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("inputs", type=Path)
    cli.add_argument("--against", type=Path)
    args = cli.parse_args()
    comparison = None if args.against is None else json.loads(args.against.read_text(encoding="utf-8"))
    independently_check(args.inputs, comparison)
