"""Independent row-wise recount with its own clock, matching and coverage decisions."""
from argparse import ArgumentParser
from fractions import Fraction
from itertools import combinations, product
from math import ceil, floor
from pathlib import Path
import runpy
from statistics import median


def same(a, b):
    return len(a.gaps) == len(b.gaps) and max(map(lambda pair: abs(pair[0] - pair[1]),
                                                 zip(a.gaps, b.gaps))) <= .002


def deduplicate(rows):
    reject = {z.line for a, b in combinations(rows, 2)
              if abs(a.start - b.start) <= .01 and same(a, b) for z in (a, b)}
    return [a for a in rows if a.line not in reject]


def fit_clock(pairs):
    singleton = [a.start - b.start for a, b in pairs
                 if sum(a.line == x.line or b.line == y.line for x, y in pairs) == 1]
    bands = []
    for center in sorted(singleton):
        band = [lag for lag in singleton if abs(lag - center) <= .1]
        bands.append((center, band))
    high = max((len(band) for _, band in bands), default=0)
    if high < 5:
        return None, set()
    winners = [(center, band) for center, band in bands if len(band) == high]
    if winners[-1][0] - winners[0][0] > .2:
        return None, set()
    center, band = winners[0]
    members = {a.line for a, b in pairs if abs(a.start - b.start - center) <= .1
               and sum(a.line == x.line or b.line == y.line for x, y in pairs) == 1}
    return median(band), members


def inside(depth, start, end, receiver):
    fs, p, first, last = depth
    if receiver:
        start, end = start - 1, end + 1
    indices = range(floor(start * fs), ceil(end * fs) + 1)
    return first <= indices.start and indices.stop - 1 <= last and (
        not receiver or all(2 <= p[i] <= 200 for i in indices)
    )


def confirm(target, x_rows, y_rows, offset, delta):
    def matches(x, y):
        lag = offset[y.line]
        return lag is not None and abs(x.start - y.start - lag - delta) <= 1 and same(x, y)
    found = [x for x in x_rows if matches(x, target)]
    if not found:
        return "unlisted"
    if len(found) == 1 and found[0].focal == 0 and sum(matches(found[0], y) for y in y_rows) == 1:
        return "hit"
    return "ambiguity"


def flanked(rows, center, guard):
    def before(x):
        return center - 60 <= x.start and (
            x.start <= center if not guard else x.start < center - guard
        )
    def after(x):
        return x.start <= center + 60 and (
            x.start >= center if not guard else x.start > center + guard
        )
    return any(a.line != b.line for a, b in product(
        [x for x in rows if before(x)], [x for x in rows if after(x)]
    ))


def recount(a, b, pa, pb, prior, reference, shifts):
    x_rows, y_rows = deduplicate(a), deduplicate(b)
    anchors = [(x, y) for x, y in product(x_rows, y_rows)
               if abs(x.start - y.start - prior) <= 1 and same(x, y)]
    pooled, shared = fit_clock(anchors)
    offsets, used = {}, {}
    for target in y_rows:
        start = target.start - target.start % 120
        calibration = [(x, y) for x, y in anchors
                       if x.focal == 1 and y.focal == 0
                       and (y.start < start - 2 or y.start > start + 122)
                       and (x.start < start + prior - 4 or x.start > start + prior + 124)]
        offsets[target.line] = fit_clock(calibration)[0]
        used[target.line] = {x.line for x, _ in calibration}
    common = []
    for target in y_rows:
        if target.focal != 1:
            continue
        row = reference[target.line]
        lag = offsets[target.line]
        sender = inside(pb, target.start, target.end, False)
        clean_a = lag is not None and inside(pa, target.start + lag, target.end + lag, True)
        pooled_a = pooled is not None and inside(pa, target.start + pooled, target.end + pooled, True)
        assert (lag, pooled, sender, clean_a, pooled_a) == (
            row["clean_lag"], row["pooled_lag"], row["sender"], row["clean_depth"], row["pooled_depth"]
        ), target.line
        if not (sender and clean_a):
            continue
        candidates = [x for x in x_rows if x.line not in used[target.line]]
        common_time = target.start + lag
        groups = ([x for x in candidates if x.line in shared],
                  [x for x in candidates if x.focal == 1])
        gates = (flanked(groups[0], common_time, 0), flanked(groups[1], common_time, 2),
                 flanked(groups[0], common_time, 2))
        assert gates == (row["pooled_gate"], row["separate_gate"], row["shadow_gate"]), target.line
        for shift in shifts:
            if inside(pa, common_time + shift, target.end + lag + shift, True):
                found = confirm(target, x_rows, y_rows, offsets, shift)
                assert found == row["shifts"][shift], (target.line, shift)
            else:
                assert shift not in row["shifts"], (target.line, shift)
        real = confirm(target, x_rows, y_rows, offsets, 0)
        baseline = confirm(target, x_rows, y_rows, dict.fromkeys(offsets, pooled), 0)
        assert (real, baseline) == (row["clean_result"], row["pooled_result"]), target.line
        if pooled_a:
            common.append((gates, real))
    return [tuple(sum(gates[i] and value == kind for gates, value in common)
                  for kind in ("hit", "ambiguity", "unlisted")) for i in range(3)]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("s06", type=Path)
    args = parser.parse_args()
    api = runpy.run_path(str(Path(__file__).with_name("score.py")))
    data, depth, _ = api["inputs"](args.retagged, args.s06)
    for reverse in (False, True):
        differences = []
        for date, a, b, prior in api["PAIRS"]:
            if reverse:
                a, b, prior = b, a, -prior
            params = data[a], data[b], depth[a], depth[b], prior
            reference = api["evaluate"](*params)
            counts = recount(*params, reference, api["SHIFTS"])
            summary = api["summarize"](reference)
            assert counts == [tuple(summary["gates"][g]) for g in ("pooled", "separate", "shadow")]
            pooled, separate, _ = counts
            if min(sum(pooled), sum(separate)) >= 5:
                differences.append(Fraction(pooled[0], sum(pooled)) - Fraction(separate[0], sum(separate)))
            print(f"{date} {a}/{b} pooled, separate, shadow [hit, ambiguity, unlisted]: {counts}")
        print(f"{'Reverse' if reverse else 'Primary'} supporting dates: {len(differences)}")
        if differences:
            print(f"Equal-date difference: {float(sum(differences) / len(differences)):.12f}")
    print("Independent per-row clock, coverage and listing checks agree.")


if __name__ == "__main__":
    main()
