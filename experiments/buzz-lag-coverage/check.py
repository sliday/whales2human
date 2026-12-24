"""Recount the audit from source using sweep samples, not interval unions."""
import argparse
from collections import Counter
from itertools import permutations
import json
from math import isfinite
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

import pandas as pd
import rdata


GROUPS = {
    "2017-07-01": ("sw17_182a", "sw17_182b"),
    "2017-07-05": ("sw17_186a", "sw17_186b"),
    "2005-07-18": ("sw05_199a", "sw05_199b", "sw05_199c"),
}
WINDOWS = (0, 5000, 15000)


def millis(value):
    return round(float(value) * 1000)


def sample(a_starts, b_starts, limit, extra=()):
    # A candidate's truth can change only at the first included and first excluded
    # integer shift. Test those breakpoints and an interior point of each segment.
    cuts = {-limit, limit}
    for a in (*a_starts, *extra):
        for b in b_starts:
            for cut in (b - a - 60000, b - a):
                if -limit <= cut <= limit:
                    cuts.add(cut)
    ordered = sorted(cuts)
    return ordered + [(a + b) // 2 for a, b in zip(ordered, ordered[1:])]


def hit(donors, targets, shift):
    return any(0 < b - a - shift <= 60000 for b in targets for a in donors)


def read_source(buzz, minute):
    utc = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda data, attrs: data}
    table = rdata.read_rda(minute, constructor_dict=utc)["mtab"]
    with ZipFile(buzz) as z, z.open("IsojunnoMiller_2018_btab.csv") as entry:
        events = pd.read_csv(entry, usecols=["ind", "sfromtot"], dtype={"ind": "string"},
                             float_precision="round_trip")
    views = {}
    for group in GROUPS.values():
        for tag in group:
            records = table.loc[table.Tag_ID == tag].sort_values("Start_UTC")
            origins = {millis(start) - millis(elapsed)
                       for start, elapsed in zip(records.Start_UTC, records.sfromtot)}
            (zero,) = origins
            absolute = [zero + millis(t) for t in events.loc[events.ind == tag, "sfromtot"]]
            native = {}
            for row in records.itertuples():
                stamp = millis(row.Start_UTC)
                label = None if pd.isna(row.nBUZZ) else int(row.nBUZZ)
                depth = float("nan") if pd.isna(row.depth_first) else float(row.depth_first)
                baseline = not pd.isna(row.Session) and row.Session == "Baseline"
                marks = [e for e in absolute if stamp <= e < stamp + 60000]
                native[stamp] = (label, depth, baseline, marks)
            views[tag] = native
    return views


def clean(row):
    return row[0] == len(row[3])


def raw_a_range(a_rows, b):
    lo, hi = b - 75000, b + 15000
    coverage = 0
    observed = []
    for time, row in a_rows.items():
        start, stop = max(lo, time), min(hi, time + 60000)
        if start < stop and row[2] and clean(row):
            coverage += stop - start
            observed.extend(a for a in row[3] if lo <= a < hi)
    return observed if coverage == hi - lo else None


def recount(a_rows, b_rows):
    n = Counter()
    steps = {str(d): Counter() for d in WINDOWS}
    for u, b0 in b_rows.items():
        b1 = [row for v, row in b_rows.items() if abs(u - v - 60000) <= 500]
        b2 = [row for v, row in b_rows.items() if abs(u - v - 120000) <= 500]
        a0 = [row for v, row in a_rows.items() if 60000 <= u - v < 120000]
        if any(len(rows) != 1 for rows in (b1, b2, a0)):
            continue
        cue, before, older = a0[0], b1[0], b2[0]
        if not all(row[0] is not None and row[2] for row in (cue, before, older, b0)):
            continue
        if not (isfinite(b0[1]) and isfinite(before[1])):
            continue
        a_on, b_on = cue[0] > 0, b0[0] > 0
        n.update(["eligible"])
        n["donor_positive"] += a_on
        n["target_positive"] += b_on
        n["parent_copositive"] += a_on and b_on
        a_clean, b_clean = clean(cue), clean(b0)
        n["unclean_a"] += not a_clean
        n["unclean_b"] += not b_clean
        if not (a_clean and b_clean):
            n["unclean_either"] += 1
            n["unclean_copositive"] += a_on and b_on
            continue
        n["clean_rows"] += 1
        aa, bb = cue[3], b0[3]
        if a_on and b_on:
            n["copositive"] += 1
            n["multi_a"] += len(aa) > 1
            n["multi_b"] += len(bb) > 1
            n["zero_pair"] += bool(set(aa) & set(bb))
            raw = {0 < b - a <= 60000 for a in aa for b in bb}
            n["mixed_lag_pairs"] += len(raw) == 2
            for d in WINDOWS:
                hits = {hit(aa, bb, shift) for shift in sample(aa, bb, d)}
                steps[str(d)]["co_all"] += hits == {True}
                steps[str(d)]["co_none"] += hits == {False}
                steps[str(d)]["co_some"] += len(hits) == 2
        for b in bb:
            around = raw_a_range(a_rows, b)
            if around is None:
                n["incomplete_onsets"] += 1
                continue
            n["covered_onsets"] += 1
            for d in WINDOWS:
                lag_hit, miss_hit = [], []
                for shift in sample(around, (b,), d, extra=aa):
                    full, within = hit(around, (b,), shift), hit(aa, (b,), shift)
                    if within and not full:
                        raise AssertionError("A qualifying cue onset fell outside the coverage range")
                    lag_hit.append(full)
                    miss_hit.append(full and not within)
                steps[str(d)]["full_all"] += all(lag_hit)
                steps[str(d)]["full_any"] += any(lag_hit)
                steps[str(d)]["miss_all"] += all(miss_hit)
                steps[str(d)]["miss_any"] += any(miss_hit)
                if d == 0 and any(miss_hit):
                    n["miss_positive_cue" if a_on else "miss_negative_cue"] += 1
    return {"counts": dict(n), "shifts": {key: dict(value) for key, value in steps.items()}}


def check(buzz, minute):
    scorer = Path(__file__).with_name("score.py")
    scored = json.loads(subprocess.check_output(
        [sys.executable, "-I", "-X", "utf8", str(scorer), str(buzz), str(minute)], text=True))
    views = read_source(buzz, minute)
    for date, group in GROUPS.items():
        for a, b in permutations(group, 2):
            direction = a + ">" + b
            actual = recount(views[a], views[b])
            expected = scored[date][direction]
            if actual != expected:
                raise AssertionError(f"{date} {direction}: {actual!r} != {expected!r}")
    print("Independent audit agreed on all 10 ordered pairs at 0, 5 and 15 s.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("buzz", type=Path)
    parser.add_argument("minute", type=Path)
    args = parser.parse_args()
    check(args.buzz, args.minute)
