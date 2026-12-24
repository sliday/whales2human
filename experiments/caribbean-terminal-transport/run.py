"Exploratory calibration test on completed Caribbean codas."
import argparse
import csv
import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import mean

from openpyxl import load_workbook


SITES = ("DOM", "MAR", "SLU")
YEARS = (2019, 2020)
UNKNOWN = {"", "UNK", "UNKNOWN", "NA"}
PINS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
)
STEM = re.compile(r"(?<![0-9])([0-9]{8})_([0-9]+)")
GAPS = tuple(f"ICI{i}" for i in range(1, 5))
TOLERANCE = 0.10
JITTER = 10_000


def label(value):
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return "" if value is None else str(value).strip()


def gaps(row):
    try:
        values = tuple(Decimal(str(row[name])) for name in GAPS)
        if all(value.is_finite() for value in values):
            rounded = tuple(round(value * 10_000_000) for value in values)
            if min(rounded) > 0:
                return rounded
    except (InvalidOperation, ValueError):
        pass
    return None


@dataclass(frozen=True)
class Call:
    site: str
    day: date
    unit: str
    rec: str
    locator: int
    intervals: tuple

    @property
    def group(self):
        return self.day, self.site, self.unit

    @property
    def flag(self):
        a, b, c, _ = self.intervals
        return 5 * min(a, b) > 7 * c

    @property
    def longest(self):
        return self.intervals[3] > max(self.intervals[:3])

    @property
    def robust(self):
        a, b, c, d = self.intervals
        first, later = min(a, b), max(a, b, c)
        low_flag = 5 * (first - JITTER) > 7 * (c + JITTER)
        high_flag = 5 * (first + JITTER) > 7 * (c - JITTER)
        low_longest = d - JITTER > later + JITTER
        high_longest = d + JITTER > later - JITTER
        return min(self.intervals) > JITTER and low_flag == high_flag and low_longest == high_longest


def historical(path):
    rows = []
    audit = Counter()
    with path.open(encoding="utf-8-sig", newline="") as file:
        for line, row in enumerate(csv.DictReader(file), 2):
            audit["all rows"] += 1
            if row["nClicks"].strip() != "5":
                continue
            audit["five clicks"] += 1
            try:
                day = datetime.strptime(row["Date"].replace("-", "/"), "%d/%m/%Y").date()
            except ValueError:
                audit["invalid dates"] += 1
                continue
            if not 2005 <= day.year <= 2016:
                audit["outside era"] += 1
                continue
            intervals = gaps(row)
            if intervals is None:
                audit["invalid gaps"] += 1
                continue
            call = Call("S01", day, label(row["Unit"]).upper(), "", line, intervals)
            rows.append((call, row["Clan"].strip()))
    copies = Counter((call.day, call.intervals) for call, _ in rows)
    clean = []
    for call, clan in rows:
        if copies[call.day, call.intervals] > 1:
            audit["duplicate copies"] += 1
        elif clan != "EC1":
            audit["other clan"] += 1
        else:
            clean.append(call)
    return clean, audit


def survey(path):
    rows = []
    audit = Counter()
    metadata = defaultdict(set)
    stems = defaultdict(set)
    book = load_workbook(path, read_only=True, data_only=True)
    grid = book["FULL"].values
    header = next(grid)
    for line, cells in enumerate(grid, 2):
        row = dict(zip(header, cells))
        if row["Year"] not in YEARS:
            continue
        audit["all rows"] += 1
        try:
            integers = tuple(int(row[key]) for key in ("Year", "Month", "Day"))
            day = date(*integers)
            if any(row[key] != value for key, value in zip(("Year", "Month", "Day"), integers)):
                day = None
        except (ValueError, TypeError):
            day = None
        rec = label(row["REC"])
        site = label(row["LocName"])
        unit = label(row["FVUnit"]).upper()
        metadata[rec].add((day, site, unit))
        stem = STEM.search(rec)
        if stem:
            stems[stem.groups()].add(rec)
        if row["NumClicks"] != 5:
            continue
        audit["five clicks"] += 1
        if day is None:
            audit["invalid dates"] += 1
            continue
        intervals = gaps(row)
        if intervals is None:
            audit["invalid gaps"] += 1
            continue
        rows.append(Call(site, day, unit, rec, line, intervals))
    book.close()
    copies = Counter((row.day, row.intervals) for row in rows)
    valid = []
    for call in rows:
        stem = STEM.search(call.rec)
        if copies[call.day, call.intervals] > 1:
            audit["duplicate copies"] += 1
        elif call.site not in SITES:
            audit["other site"] += 1
        elif (len(metadata[call.rec]) != 1 or not stem
              or stem[1] != call.day.strftime("%Y%m%d")
              or len(stems[stem.groups()]) != 1):
            audit["ambiguous recording"] += 1
        else:
            valid.append(call)
    return valid, audit


def eligible(rows, guard="primary"):
    groups = defaultdict(list)
    audit = Counter()
    for row in rows:
        if row.unit in UNKNOWN and guard != "unresolved":
            audit["unresolved unit"] += 1
        elif guard == "letter" and re.fullmatch(r"[A-Z]{1,2}", row.unit) is None:
            audit["outside single-letter-code guard"] += 1
        elif guard == "jitter" and not row.robust:
            audit["fails jitter guard"] += 1
        else:
            unit = "?" if row.unit in UNKNOWN else row.unit
            call = Call(row.site, row.day, unit, row.rec, row.locator, row.intervals)
            groups[call.site, call.unit, call.day, call.rec].append(call)
    result = []
    for group in groups.values():
        if len(group) < 5:
            audit["fewer than five eligible calls"] += len(group)
        else:
            result.extend(group)
    return result, audit


def tokens(unit):
    return set(unit.split("-"))


def components(rows):
    parents = {row.group: row.group for row in rows}

    def root(group):
        while group != parents[group]:
            group = parents[group]
        return group

    tags = {}
    for key in sorted(parents):
        day, _, unit = key
        for tag in [day, *sorted(tokens(unit))]:
            other = tags.setdefault(tag, key)
            a, b = sorted((root(key), root(other)))
            parents[b] = a
    return {key: root(key) for key in parents}


def weights(rows, call_weight=False):
    if call_weight:
        return [1 / len(rows)] * len(rows)
    units, days, recs = (defaultdict(set) for _ in range(3))
    sizes = Counter()
    for row in rows:
        units[row.day.year].add(row.unit)
        days[row.day.year, row.unit].add(row.day)
        recs[row.day.year, row.unit, row.day].add(row.rec)
        sizes[row.day.year, row.unit, row.day, row.rec] += 1
    if rows[0].site == "S01":
        unit_days = defaultdict(set)
        for row in rows:
            unit_days[row.unit].add(row.day)
        return [
            1 / (len(unit_days) * len(unit_days[row.unit])
                 * sizes[row.day.year, row.unit, row.day, row.rec])
            for row in rows
        ]
    return [
        1 / (len(units) * len(units[row.day.year])
             * len(days[row.day.year, row.unit])
             * len(recs[row.day.year, row.unit, row.day])
             * sizes[row.day.year, row.unit, row.day, row.rec])
        for row in rows
    ]


def prepare(rows, memberships=None, call_weight=False):
    cells = defaultdict(float)
    for row, weight in zip(rows, weights(rows, call_weight)):
        year = 0 if row.site == "S01" or call_weight else row.day.year
        component = None if memberships is None else memberships[row.group]
        cells[year, component, row.flag, row.longest] += weight
    return cells


def moments(cells, multipliers=None):
    sub = defaultdict(Counter)
    for (year, component, flag, longest), weight in cells.items():
        sub[year][flag, longest] += weight if multipliers is None else weight * multipliers[component]
    sums = Counter()
    for cell in sub.values():
        scale = len(sub) * sum(cell.values())
        for pair, value in cell.items():
            sums[pair] += value / scale
    return sums


def predict(panels, multipliers=None):
    history = moments(panels["S01"], multipliers)
    historical_flag = history[True, True] + history[True, False]
    if not 0 < historical_flag < 1:
        raise ValueError("Both historical opening classes required")
    marginal = history[True, True] + history[False, True]
    fit = (marginal, history[False, True] / (1 - historical_flag),
           history[True, True] / historical_flag)
    results = {}
    for site in SITES:
        panel = moments(panels[site], multipliers)
        flag = panel[True, True] + panel[True, False]
        observed = panel[True, True] + panel[False, True]
        adjusted = flag * fit[2] + (1 - flag) * fit[1]
        residual = observed - adjusted
        results[site] = {
            "flag_share": flag,
            "observed": observed,
            "marginal": marginal,
            "adjusted": adjusted,
            "residual": residual,
            "relative_DOM": 0,  # filled below after all sites have been scored
            "gain": abs(observed - marginal) - abs(residual),
        }
    for values in results.values():
        values["relative_DOM"] = values["residual"] - results["DOM"]["residual"]
    return {"fit": fit, "sites": results,
            "remote_gain": mean(results[site]["gain"] for site in ("MAR", "SLU"))}


def split(rows):
    panels = defaultdict(list)
    for row in rows:
        panels[row.site].append(row)
    return panels


def point(panels, call_weight=False):
    if any(not panels[site] for site in ("S01", *SITES)):
        raise ValueError("Empty archive panel")
    return predict({site: prepare(rows, call_weight=call_weight) for site, rows in panels.items()})


def metrics(values):
    return {**{site: v["residual"] for site, v in values["sites"].items()},
            "remote_gain": values["remote_gain"]}


def decide(bands):
    failures = {}
    for site in SITES:
        low, high = bands[site]
        if low > TOLERANCE:
            failures[site] = "positive"
        elif high < -TOLERANCE:
            failures[site] = "negative"
    if bands["remote_gain"][1] < 0:
        failures["remote_gain"] = "negative"
    passes = (all(-TOLERANCE < bands[site][0] and bands[site][1] < TOLERANCE for site in SITES)
              and bands["remote_gain"][0] > 0)
    return passes, failures


def deletions(rows):
    restrictions = {
        "unit": (sorted(set().union(*(tokens(row.unit) for row in rows))),
                 lambda row, value: value in tokens(row.unit)),
        "date": (sorted({row.day for row in rows}), lambda row, value: row.day == value),
        "year": (YEARS, lambda row, value: row.site != "S01" and row.day.year == value),
    }
    out = {}
    decisions = []
    for kind, (values, drop) in restrictions.items():
        results = []
        unavailable = 0
        for value in values:
            try:
                results.append(metrics(point(split(row for row in rows if not drop(row, value)))))
            except ValueError:
                unavailable += 1
        decisions.extend(decide({key: (v, v) for key, v in result.items()}) for result in results)
        out[kind] = {"available": len(results), "unavailable": unavailable, "ranges": {
            key: (min(result[key] for result in results), max(result[key] for result in results))
            for key in results[0]
        } if results else {}}
    return out, decisions


def support(rows, membership):
    return {
        "calls": len(rows),
        "hits": sum(row.longest for row in rows),
        "dates": len({row.day for row in rows}),
        "years": len({row.day.year for row in rows}),
        "recordings": len({row.rec for row in rows if row.rec}),
        "units": len({row.unit for row in rows}),
        "components": len({membership[row.group] for row in rows}),
        "prefixes": [(sum(row.flag == flag for row in rows),
                      len({row.day for row in rows if row.flag == flag}))
                     for flag in (False, True)],
    }


def evaluate(rows):
    panels = split(rows)
    membership = components(rows)
    sample = {site: support(calls, membership) for site, calls in panels.items()}
    primary = point(panels)
    frozen = {site: prepare(calls, membership) for site, calls in panels.items()}
    rng = random.Random(1762)
    keys = sorted(set(membership.values()))
    draws = defaultdict(list)
    for _ in range(4_000):
        scores = metrics(predict(frozen, {key: rng.expovariate(1) for key in keys}))
        for key, score in scores.items():
            draws[key].append(score)
    intervals = {}
    for key, values in draws.items():
        values.sort()
        intervals[key] = values[100], values[3899]
    passes, failures = decide(intervals)
    omission, decisions = deletions(rows)
    sufficient = all(
        item["years"] == 2 and item["dates"] >= 5 and item["components"] >= 4
        and all(n >= 20 and days >= 3 for n, days in item["prefixes"])
        for site, item in sample.items() if site in SITES
    )
    stable_fails = {site: sign for site, sign in failures.items()
                    if all(fails.get(site) == sign for _, fails in decisions)}
    verdict = "inconclusive"
    if sufficient and not any(item["unavailable"] for item in omission.values()):
        if passes and all(passes_after for passes_after, _ in decisions):
            verdict = "supports opening-mix transport"
        elif stable_fails:
            verdict = "fails opening-mix transport"
    return {
        "sample": sample, "primary": primary, "intervals": intervals,
        "deletions": omission, "stable_failed_contrasts": stable_fails,
        "support_floor_met": sufficient, "verdict": verdict,
        "by_site_year": {
            f"{site} {year}": support([call for call in panels[site] if call.day.year == year], membership)
            for site in SITES for year in YEARS
        },
    }


def detail(rows, fit, destination):
    with destination.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("site", "date", "sheet_row", "opening", "terminal_longest",
                         "marginal_probability", "opening_probability"))
        for row in sorted(rows, key=lambda call: (call.site, call.day, call.locator)):
            writer.writerow((row.site, row.day, row.locator, int(row.flag), int(row.longest),
                             fit[0], fit[1 + row.flag]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s28v", type=Path)
    parser.add_argument("--private-cases", type=Path, help="Optional local row-locator audit")
    args = parser.parse_args()
    for path, pin in zip((args.s01, args.s28v), PINS):
        if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
            raise SystemExit("Input checksum differs from the plan")
    old, old_audit = historical(args.s01)
    new, new_audit = survey(args.s28v)
    rows, old_filter = eligible(old)
    survey_rows, new_filter = eligible(new)
    rows.extend(survey_rows)
    report = evaluate(rows)
    report["exclusions"] = {"S01": old_audit + old_filter, "S28V": new_audit + new_filter}
    report["checks"] = {"call weight": point(split(rows), call_weight=True)}
    for guard in ("letter", "unresolved", "jitter"):
        guarded, _ = eligible(old + new, guard)
        panels = split(guarded)
        report["checks"][guard] = {"counts": {site: len(calls) for site, calls in panels.items()},
                                   "score": point(panels)}
    fit = report["primary"]["fit"]
    report["by_date"] = []
    for site in SITES:
        calls = split(rows)[site]
        for day in sorted({call.day for call in calls}):
            day_calls = [call for call in calls if call.day == day]
            count = len(day_calls)
            hits = sum(call.longest for call in day_calls)
            flags = sum(call.flag for call in day_calls)
            report["by_date"].append({
                "site": site, "date": day.isoformat(), "calls": count, "hits": hits, "flags": flags,
                "marginal_error": abs(hits / count - fit[0]),
                "opening_error": abs(hits / count - (flags * fit[2] + (count - flags) * fit[1]) / count),
            })
    if args.private_cases:
        detail(rows, fit, args.private_cases)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
