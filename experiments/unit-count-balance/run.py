"""Score the frozen S28V unit matching plan with exact sampling moments."""

from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise, permutations
import json
from math import ceil
from pathlib import Path
import re
from statistics import mean
import sys

from openpyxl import load_workbook

EXPECTED_DIGEST = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
CLICK_COUNTS = range(2, 12)


def integer(value):
    try:
        number = Decimal(str(value))
        if number.is_finite() and number == number.to_integral_value():
            return int(number)
    except InvalidOperation:
        pass
    return None


def clean(value):
    return "" if value is None else str(value).strip()


def load(path):
    if sha256(path.read_bytes()).hexdigest() != EXPECTED_DIGEST:
        raise ValueError("S28V workbook checksum mismatch")
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = iter(workbook["FULL"].values)
        header = next(rows)
        columns = [header.index(field) for field in (
            "Year", "Month", "Day", "LocName", "FVUnit", "REC", "NumClicks",
        )]
        audit = Counter()
        visits = defaultdict(list)
        recording_dates = defaultdict(set)
        for row in rows:
            audit["workbook_rows"] += 1
            year, month, day, place, unit, rec, clicks = (row[i] for i in columns)
            try:
                day = date(integer(year), integer(month), integer(day))
            except (TypeError, ValueError):
                audit["invalid_dates"] += 1
                continue
            rec = clean(rec)
            if rec:
                recording_dates[rec].add(day)
            if day.year == 2010:
                visits[day].append((clean(place), clean(unit), rec, integer(clicks)))
    finally:
        workbook.close()
    return visits, {rec for rec, days in recording_dates.items() if len(days) > 1}, audit


def choose_panels(visits, ambiguous, audit):
    audit["2010_dates"] = len(visits)
    audit["2010_rows"] = sum(map(len, visits.values()))
    audit["cross_date_rec_labels"] = len(ambiguous)
    groups = defaultdict(list)
    for day, rows in sorted(visits.items()):
        units = {unit for _, unit, _, _ in rows}
        local = [(rec, clicks) for place, _, rec, clicks in rows if place == "DOM"]
        if not local:
            audit["dates_no_dom"] += 1
            continue
        if len(units) != 1 or not re.fullmatch("[A-Z]", unit := min(units)):
            audit["dates_ambiguous_unit"] += 1
            continue
        audit["eligible_dom_rows"] += len(local)
        recs = defaultdict(Counter)
        for rec, clicks in local:
            if not rec or rec in ambiguous:
                audit["rows_invalid_rec"] += 1
            elif clicks not in CLICK_COUNTS:
                audit["rows_invalid_count"] += 1
            else:
                recs[rec][clicks] += 1
        qualified = [counts for counts in recs.values() if counts.total() >= 10]
        audit["recordings_below_10"] += len(recs) - len(qualified)
        if len(qualified) < 2:
            audit["dates_below_two_recordings"] += 1
        groups[unit].append((day, qualified))

    panels, blocks_by_unit = {}, {}
    for unit, dates in sorted(groups.items()):
        blocks = [[dates[0]]]
        for (previous, _), visit in pairwise(dates):
            if (visit[0] - previous).days > 3:
                blocks.append([])
            blocks[-1].append(visit)
        qualified = []
        for block in blocks:
            first = next((visit for visit in block if len(visit[1]) >= 2), None)
            if first is not None:
                qualified.append(first)
        blocks_by_unit[unit] = [len(blocks), len(qualified)]
        if len(qualified) >= 2:
            panels[unit] = (qualified[0], qualified[-1])
    return panels, blocks_by_unit


def dot(left, right):
    return sum(a * b for a, b in zip(left, right, strict=True))


def proportions(counts):
    return tuple(Fraction(counts[k], counts.total()) for k in CLICK_COUNTS)


def profile(recordings):
    probabilities = [proportions(counts) for counts in recordings]
    moments = []
    for p, counts in zip(probabilities, recordings, strict=True):
        n = counts.total()
        norm = dot(p, p)
        moments.append(norm + Fraction(n - 10, 10 * (n - 1)) * (1 - norm))
    cross = mean(dot(p, q) for p, q in permutations(probabilities, 2))
    return tuple(map(mean, zip(*probabilities, strict=True))), (mean(moments) + cross) / 2


def sample_scores(units, matrix, gaps):
    observed = mean(matrix[u, u] for u in units)
    scores = []
    for targets in permutations(units):
        pairs = list(zip(units, targets, strict=True))
        scores.append((sum(gaps[p] for p in pairs), mean(matrix[p] for p in pairs)))
    all_distances = sorted(distance for _, distance in scores)
    null_mean = mean(all_distances)
    minimum_gap = min(gap for gap, _ in scores)
    observed_gap = sum(gaps[u, u] for u in units)
    calendar = [distance for gap, distance in scores if gap <= observed_gap]
    nearest = [distance for gap, distance in scores if gap == minimum_gap]
    return {
        "observed": observed,
        "mean": null_mean,
        "reduction": 1 - observed / null_mean if null_mean else Fraction(0),
        "range": [all_distances[0], all_distances[-1]],
        "central_95": [all_distances[ceil(Fraction(p, 40) * len(scores)) - 1] for p in (1, 39)],
        "unrestricted_tail": [sum(d <= observed for d in all_distances), len(scores)],
        "calendar_tail": [sum(d <= observed for d in calendar), len(calendar)],
        "observed_gap": observed_gap,
        "minimum_gap": minimum_gap,
        "minimum_gap_mean": mean(nearest),
        "minimum_gap_count": len(nearest),
    }


def analyze(path):
    visits, ambiguous, audit = load(path)
    panels, blocks_by_unit = choose_panels(visits, ambiguous, audit)
    result = {"audit": audit, "blocks_by_unit": blocks_by_unit}
    if len(panels) < 5:
        return {**result, "verdict": "insufficient coverage"}

    balanced, pooled, gaps = {}, {}, {}
    early = {u: profile(points[0][1]) for u, points in panels.items()}
    late = {u: profile(points[1][1]) for u, points in panels.items()}
    for left, (first, _) in panels.items():
        p, m = early[left]
        pooled_left = proportions(sum(first[1], Counter()))
        for right, (_, last) in panels.items():
            q, n = late[right]
            balanced[left, right] = m + n - 2 * dot(p, q)
            pooled_right = proportions(sum(last[1], Counter()))
            pooled[left, right] = sum((a - b) ** 2 for a, b in zip(pooled_left, pooled_right, strict=True))
            gaps[left, right] = abs((first[0] - last[0]).days)

    units = tuple(panels)
    result["units"] = units
    result["panels"] = {
        u: [[day.isoformat(), len(recs), sum(counts.total() for counts in recs)]
            for day, recs in points]
        for u, points in panels.items()
    }
    result["balanced_distances"] = [[balanced[u, v] for v in units] for u in units]
    result["pooled_distances"] = [[pooled[u, v] for v in units] for u in units]
    primary = sample_scores(units, balanced, gaps)
    result["balanced"] = primary
    result["pooled"] = sample_scores(units, pooled, gaps)
    omissions = {}
    for unit in units:
        kept = tuple(u for u in units if u != unit)
        omissions[unit] = {
            "balanced": sample_scores(kept, balanced, gaps),
            "pooled": sample_scores(kept, pooled, gaps),
        }
    result["omit"] = omissions
    result["gates"] = {
        "reduction": primary["reduction"] >= Fraction(1, 10),
        "unrestricted_tail": Fraction(*primary["unrestricted_tail"]) <= Fraction(1, 20),
        "calendar_tail": Fraction(*primary["calendar_tail"]) <= Fraction(1, 20),
        "omissions": all(v["balanced"]["reduction"] > 0 for v in omissions.values()),
    }
    result["verdict"] = "passes" if all(result["gates"].values()) else "does not pass"
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1])), default=float, indent=2, sort_keys=True))
