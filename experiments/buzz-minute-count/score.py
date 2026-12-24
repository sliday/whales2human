"""Score the frozen T-1417 occupancy and start-count comparison."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import random
import runpy
from statistics import mean

DIGEST = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
ACTIVE = {"CAS", "CAS2", "MPAS", "HPAS"}
FIELDS = ("Tag_ID", "Start_UTC", "Session", "depth_first", "nBUZZ")
RATE_NAMES = ("target_count", "reference_count", "target_binary", "reference_binary")


def read_minutes(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S148M archive digest mismatch")
    decoder = runpy.run_path(str(Path(__file__).resolve().parents[1] / "continuous_pos_control.py"))
    table = decoder["_unpack_df"](decoder["_read_rdata"](archive)["mtab"])
    minutes = defaultdict(dict)
    for tag, time, session, depth, count in zip(*(table[key] for key in FIELDS), strict=True):
        if not isinstance(tag, str) or not tag.startswith(("sw16_", "sw17_")):
            continue
        if not finite(time) or time in minutes[tag]:
            raise ValueError(f"{tag}: invalid or duplicate UTC timestamp")
        minutes[tag][time] = (session, depth, count)
    return minutes


def finite(value):
    return value is not None and math.isfinite(value)


def stratum(rows, time):
    recent = rows.get(time - 60)
    older = rows.get(time - 120)
    if recent is None or older is None or not (finite(recent[1]) and finite(older[1])):
        return None
    change = recent[1] - older[1]
    return math.floor(max(recent[1], 0) / 100), int(change > 30) - int(change < -30)


def mean_rates(rates):
    return tuple(mean(column) for column in zip(*rates, strict=True))


def score_wearer(rows, target_labels):
    first_trial = min((time for time, row in rows.items() if row[0] != "Baseline"), default=math.inf)
    reference = defaultdict(list)
    candidates = []
    totals = Counter(target=0, invalid_count=0, clock_depth=0, reference=0, supported=0)
    for time, (session, _, count) in rows.items():
        target = session in target_labels
        if not target and not (session == "Baseline" and time < first_trial):
            continue
        totals["target"] += target
        if not finite(count) or count < 0 or count != int(count):
            totals["invalid_count"] += target
            continue
        key = stratum(rows, time)
        if key is None:
            totals["clock_depth"] += target
            continue
        if target:
            candidates.append((key, int(count)))
        else:
            reference[key].append((int(count), int(count > 0)))

    expected = {key: mean_rates(values) for key, values in reference.items() if len(values) >= 5}
    rates = []
    for key, count in candidates:
        if key not in expected:
            totals["reference"] += 1
            continue
        count_ref, binary_ref = expected[key]
        rates.append((count, count_ref, int(count > 0), binary_ref))
    totals["supported"] = len(rates)
    return dict(totals), mean_rates(rates) if rates else None, sum(row[0] for row in rates), sum(row[2] for row in rates)


def date_components(minutes):
    # Merge tag groups at every shared UTC calendar date.
    groups = []
    for tag, rows in sorted(minutes.items()):
        dates = {datetime.fromtimestamp(time, timezone.utc).date() for time in rows}
        tags = {tag}
        separate = []
        for old_tags, old_dates in groups:
            if dates & old_dates:
                tags.update(old_tags)
                dates.update(old_dates)
            else:
                separate.append((old_tags, old_dates))
        groups = separate + [(tags, dates)]
    return sorted(tuple(sorted(tags)) for tags, _ in groups)


def divide(numerator, denominator):
    return numerator / denominator if denominator else None


def ratios(rates):
    count, ref_count, binary, ref_binary = rates
    rc = divide(count, ref_count)
    rb = divide(binary, ref_binary)
    rm = rc / rb if binary and rc is not None and rb else None
    return rc, rb, rm


def intervals(component_rates):
    randomizer = random.Random(59)
    draws = [ratios(mean_rates(randomizer.choices(component_rates, k=len(component_rates)))) for _ in range(10000)]
    return [None if None in values else [sorted_values[249], sorted_values[9749]]
            for values in zip(*draws, strict=True)
            for sorted_values in [sorted(values) if None not in values else []]]


def decision(point, bounds, omissions):
    rc, rb, _ = point
    cb, bb, mb = bounds
    occupancy = (rb is not None and rb <= 0.90 and bb is not None and bb[1] < 1
                 and all(r[1] is not None and r[1] <= 0.90 for r in omissions.values()))
    equivalent = (cb is not None and 0.90 <= cb[0] <= cb[1] <= 1.10
                  and mb is not None and mb[0] > 1
                  and all(r[0] is not None and 0.90 <= r[0] <= 1.10
                          and r[2] is not None and r[2] > 1 for r in omissions.values()))
    lower_count = (rc is not None and cb is not None and cb[1] < 1
                   and all(r[0] is not None and r[0] < 1 for r in omissions.values()))
    return {"occupancy_decline": occupancy, "redistribution_with_equivalence": occupancy and equivalent,
            "lower_count": lower_count}


def score(minutes, components, targets):
    wearers = {tag: score_wearer(rows, targets) for tag, rows in minutes.items()}
    coverage = {tag: audit for tag, (audit, _, _, _) in sorted(wearers.items())}
    component_results = {}
    qualifying = []
    for group in components:
        count_rows = sum(coverage[tag]["supported"] for tag in group)
        if count_rows == 0:
            continue
        group_id = group[0]
        rates = mean_rates([wearers[tag][1] for tag in group if wearers[tag][1] is not None])
        component_results[group_id] = {
            "tags": group, "supported": count_rows, "included": count_rows >= 30,
            "starts": sum(wearers[tag][2] for tag in group), "occupied": sum(wearers[tag][3] for tag in group),
            "rates": dict(zip(RATE_NAMES, rates)), "ratios": ratios(rates),
        }
        if count_rows >= 30:
            qualifying.append((group_id, rates))
    output = {"coverage": coverage, "components": component_results, "summary": None}
    if len(qualifying) < 5:
        return output
    rates = mean_rates([r for _, r in qualifying])
    bounds = intervals([r for _, r in qualifying])
    omissions = {group_id: ratios(mean_rates([r for other, r in qualifying if other != group_id]))
                 for group_id, _ in qualifying}
    dominant = max(omissions, key=lambda key: component_results[key]["supported"])
    point = ratios(rates)
    output["summary"] = {
        "rates": dict(zip(RATE_NAMES, rates)), "ratios": point, "intervals": bounds,
        "omit": omissions, "dominant": dominant, "verdict": decision(point, bounds, omissions),
    }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    minutes = read_minutes(args.archive)
    components = date_components(minutes)
    result = {"active": score(minutes, components, ACTIVE), "NS": score(minutes, components, {"NS"})}
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
