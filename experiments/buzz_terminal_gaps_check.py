"""Independent terminal-gap recount using scalar interval comparisons."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
import hashlib
from io import BytesIO, TextIOWrapper
from itertools import groupby
import json
from math import isfinite, log
import os
from pathlib import Path
from statistics import fmean, median
import sys
from zipfile import ZipFile

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat


def code(gaps):
    a, b, center, d, e = gaps
    neighbors = [a, b, d, e]
    high, low = max(neighbors), min(neighbors)
    if low < .008 or high > .080 or high > low * 1.20:
        return None
    multiplier = center / median(neighbors)
    if 1.85 <= multiplier <= 2.15:
        return 1
    if 1.55 <= multiplier <= 1.70 or 2.30 <= multiplier <= 2.45:
        return -1
    return 0


def region(times, clips, lower, upper):
    start, stop = bisect_left(times, lower), bisect_left(times, upper)
    if stop - start < 11:
        return None
    series = times[start:stop]
    flags = clips[start:stop]
    gaps = [y-x for x, y in zip(series, series[1:])]
    observed = [code(gaps[n:n+5]) for n in range(len(gaps)-4)]
    eligible = [x for x in observed if x is not None]
    counts = Counter(eligible)
    fit = None
    for begin in range(len(gaps)-5):
        run = gaps[begin:begin+6]
        a, b, c, d, e, f = run
        if (min(run) >= .008 and max(run) <= .080 and max(run) <= 1.12 * min(run)
                and not any(flags[begin:begin+7])):
            smooth = [sum(run)*x/6 for x in (1, 1.2, 1.6, 1.2, 1)]
            fit = (code([a, b, c+d, e, f]) == 1, code(smooth) != 1)
            break
    duration = series[-1]-series[0]
    return (log(duration/len(gaps)), log(duration/(len(gaps)+counts[1])),
            len(eligible), counts[1]-counts[-1], any(flags), fit)


def values(paths):
    expected = (
        "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
        "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476",
        "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4",
    )
    for path, digest in zip(paths, expected, strict=True):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Changed input release")
    spans = defaultdict(list)
    count = Counter()
    with ZipFile(paths[0]) as sheet:
        data = TextIOWrapper(sheet.open("IsojunnoMiller_2018_btab.csv"), encoding="utf-8")
        for row in csv.DictReader(data):
            tag = row["ind"]
            count[tag] += 1
            try:
                a, width = float(row["sfromtot"]), float(row["duration"])
            except ValueError:
                continue
            if isfinite(a) and isfinite(width) and width > 0:
                spans[tag].append((a, a+width, width, row[""]))
    exclusions = Counter()
    rows = []
    for path in paths[1:]:
        with ZipFile(path) as sheet:
            for name in sheet.namelist():
                tag = name.removeprefix("C_table_").removesuffix(".mat")
                source = loadmat(BytesIO(sheet.read(name)), squeeze_me=True)
                pos = source["sfromtot"].tolist()
                clips = source["clipped"].tolist()
                exclusions["marks"] += count[tag]
                if (any(not isfinite(x) for x in pos)
                        or any(a >= b for a, b in zip(pos, pos[1:]))
                        or len(clips) != len(pos) or any(x not in (0, 1) for x in clips)):
                    exclusions["tag_invalid"] += 1
                    exclusions["mark_tag_invalid"] += count[tag]
                    continue
                intervals = spans[tag]
                exclusions["invalid_span"] += count[tag]-len(intervals)
                for begin, end, width, ident in intervals:
                    if width < 3:
                        exclusions["short_span"] += 1
                        continue
                    n = sum(max(a, begin) < min(b, end) for a, b, _, _ in intervals)
                    if n > 1:
                        exclusions["competing_mark"] += 1
                        continue
                    mid = (begin+end)/2
                    one = region(pos, clips, mid-.5, mid+.5)
                    two = region(pos, clips, end-1.1, end-.1)
                    if one is None or two is None:
                        exclusions["few_clicks"] += 1
                        continue
                    harmonic = two[3]/two[2]-one[3]/one[2] if min(one[2], two[2]) >= 3 else None
                    rows.append((tag, ident, two[0]-one[0], two[1]-one[1], harmonic,
                                 one[4] or two[4], mid+.5 > end-1.1, one[5], two[5]))
    return rows, dict(exclusions)


def divide(rows, key):
    return {k: list(g) for k, g in groupby(sorted(rows, key=key), key)}


def stratify(part, field):
    known = [r for r in part if r[field] is not None]
    if not known:
        return None
    return fmean(fmean(r[field] for r in tags) for tags in divide(known, lambda r: r[0]).values())


def collect_controls(day_groups, field):
    pairs = {d: [r[:field] + r[field] + r[field+1:] for r in part if r[field] is not None]
             for d, part in day_groups.items()}
    used = [part for part in pairs.values() if part]
    rates = [fmean(stratify(part, i) for part in used) if used else None
             for i in (field, field+1)]
    return {"pairs": sum(map(len, used)), "days": len(used), "rates": rates}


def estimates(rows, full=False):
    days = {day: part for day, part in divide(rows, lambda r: r[0][2:-1]).items()
            if len(part) >= 10}
    totals = {"events": len(rows), "included": sum(map(len, days.values())),
              "days": len(days), "years": len({d[:2] for d in days})}
    if not days:
        return totals
    parts = {day: {"n": len(part), "raw": stratify(part, 2), "repair": stratify(part, 3),
                   "harmonic": stratify(part, 4), "harmonic_n": sum(r[4] is not None for r in part)}
             for day, part in days.items()}
    for field in ("raw", "repair", "harmonic"):
        valid = [v[field] for v in parts.values() if v[field] is not None]
        totals[field] = fmean(valid) if valid else None
    totals["harmonic_n"] = sum(v["harmonic_n"] for v in parts.values())
    if not full:
        return totals
    years = divide(list(parts), lambda d: d[:2])
    totals["influence"] = {year: [fmean(v[field] for d, v in parts.items() if d[:2] != year)
                                  for field in ("raw", "repair")]
                           for year in years if len(years) > 1}
    keys = list(years)
    sample = np.random.default_rng(243080).integers(0, len(keys), (10000, len(keys)))
    bootstrap = []
    for selection in sample:
        selected = [parts[d] for selected_year in selection for d in years[keys[selected_year]]]
        raw = fmean(v["raw"] for v in selected)
        repaired = fmean(v["repair"] for v in selected)
        bootstrap.append([raw, repaired, repaired-.5*raw])
    for field, interval in zip(("raw_ci", "repair_ci", "remaining_half_ci"),
                               np.quantile(bootstrap, [.025, .975], axis=0).T.tolist()):
        totals[field] = interval
    totals["controls"] = {"mid_plant": collect_controls(days, 7),
                          "late_plant": collect_controls(days, 8)}
    totals["by_day"] = parts
    independent_checks = totals["controls"].values()
    controls_pass = all(values["days"] >= 8 and values["pairs"] >= 100
                        and all(rate >= .8 for rate in values["rates"])
                        for values in independent_checks)
    remaining = list(totals["influence"].values())
    supported = (totals["days"] >= 8 and totals["years"] >= 4 and controls_pass
                 and totals["raw"] >= log(1.05) and totals["raw_ci"][0] > 0
                 and min((raw for raw, _ in remaining), default=0) > 0)
    totals["decision"] = "abstain"
    if supported and totals["remaining_half_ci"][0] > 0:
        if all(repair - raw/2 > 0 for raw, repair in remaining):
            totals["decision"] = "isolated compatible gaps explain less than half"
    if (supported and totals["repair"] <= totals["raw"]/2 and totals["harmonic"] is not None
            and totals["harmonic"] > 0):
        totals["decision"] = "compatible with isolated omission"
    return totals


def main():
    rows, exclusions = values([Path(name) for name in sys.argv[1:]])
    result = estimates(rows, full=True)
    result["exclusions"] = exclusions
    result["clipped_free"] = estimates([r for r in rows if not r[5]])
    result["disjoint"] = estimates([r for r in rows if not r[6]])
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
