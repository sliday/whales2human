"""Score the frozen Cabrera duration audit. See plan.md."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from statistics import mean

TABLE_SHA = "5ddf3624dd35e1d958cc4b93860f7a4460b2ebb04d4a39c3258542b6f2c9d360"
FILE_NAME = re.compile(r"CESCAB_[0-9]{8}_[0-9]{6}\.flac")
EARLY = timedelta(seconds=1)
LATE = timedelta(seconds=31)
COLUMNS = ("SS", "SL", "SU", "LS", "LL", "LU")


def file_start(name):
    if FILE_NAME.fullmatch(name) is None:
        raise ValueError("Invalid native filename")
    return datetime.strptime(name[7:22], "%Y%m%d_%H%M%S")


def calendar_check(value, start):
    if not value.strip():
        return "missing-calendar"
    text = " ".join(value.replace("/", "-").split())
    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
        try:
            stamp = datetime.strptime(text, fmt)
            break
        except ValueError:
            pass
    else:
        return "invalid-calendar"
    if not start - EARLY <= stamp <= start + LATE:
        return "contradictory-calendar"
    return None


def clocks(begin, end, span, calendar_errors):
    raven = "S" if span <= 60 else "L"
    if begin == end:
        reasons = ["same-file-span-over-31"] if span > 31 else []
        return raven + ("U" if reasons else "S"), reasons
    gap = int((end - begin).total_seconds())
    cycles = (gap + 225) // 450
    reasons = sorted(calendar_errors)
    if begin.date() != end.date():
        reasons.append("cross-midnight")
    if gap <= 0:
        reasons.append("nonforward-files")
    elif cycles < 1 or abs(gap - 450 * cycles) > 1:
        reasons.append("off-grid")
    if reasons:
        return raven + "U", reasons
    if gap + 31 <= 60:
        return raven + "S", []
    if gap - 31 > 60:
        return raven + "L", []
    return raven + "U", ["bound-straddles-60"]


def read(path):
    data = path.read_bytes()
    if sha256(data).hexdigest() != TABLE_SHA:
        raise ValueError("Unexpected S1543C annotation table digest")
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig")), delimiter="\t")


def eligible(rows):
    groups = defaultdict(list)
    exclusions = Counter()
    for row in rows:
        if row["Species"] != "Physeter macrocephalus" or row["Signal Type"] != "clicks":
            exclusions["other-label"] += 1
            continue
        files = row["Begin File"], row["End File"]
        try:
            begin, end = map(file_start, files)
        except ValueError:
            exclusions["invalid-or-flagged-file"] += 1
            continue
        try:
            left = Decimal(row["Begin Time (s)"])
            right = Decimal(row["End Time (s)"])
            valid = left.is_finite() and right.is_finite() and 0 <= left < right
        except InvalidOperation:
            valid = False
        if not valid:
            exclusions["invalid-raven-span"] += 1
            continue
        groups[(begin, end, left, right)].append(row)
    exclusions["duplicate"] = sum(len(rows) - 1 for rows in groups.values())
    return groups, exclusions


def measure(groups):
    dates = defaultdict(Counter)
    reasons = Counter()
    same_file_flags = Counter()
    details = []
    for (begin, end, left, right), rows in sorted(groups.items()):
        errors = set()
        for row in rows:
            errors.add(calendar_check(row["Begin Date Time"], begin))
            errors.add(calendar_check(row["End Date"] + " " + row["End Clock Time"], end))
        errors.discard(None)
        if begin == end:
            same_file_flags.update(errors)
        pair, flags = clocks(begin, end, right - left, errors)
        day = begin.date().isoformat()
        dates[day][pair] += 1
        reasons.update(flags)
        if pair != "SS":
            details.append({
                "selections": [row["Selection"] for row in rows],
                "date": day, "pair": pair, "unresolved_reasons": flags,
            })
    return dates, reasons, same_file_flags, details


def summarize(dates):
    totals = sum(dates.values(), Counter())
    per_day = {day: counts["SL"] / counts.total() for day, counts in sorted(dates.items())}
    upper = mean((c["SL"] + c["SU"]) / c.total() for c in dates.values())
    affected = sum(counts["SL"] > 0 for counts in dates.values())
    possible = sum(counts["SL"] + counts["SU"] > 0 for counts in dates.values())
    without = {
        day: mean(rate for other, rate in per_day.items() if day != other)
        for day in per_day
    }
    per_short = [
        counts["SL"] / sum(counts[c] for c in COLUMNS[:3])
        for counts in dates.values() if any(counts[c] for c in COLUMNS[:3])
    ]
    lower = mean(per_day.values())
    if lower >= .10 and totals["SL"] >= 10 and affected >= 5 and min(without.values()) > 0:
        verdict = "material"
    elif upper >= .10 and totals["SL"] + totals["SU"] >= 10 and possible >= 5:
        verdict = "inconclusive"
    else:
        verdict = "retire"
    return {
        "verdict": verdict,
        "columns": COLUMNS,
        "dates": {day: [counts[k] for k in COLUMNS] for day, counts in sorted(dates.items())},
        "total": [totals[k] for k in COLUMNS],
        "equal_date_verified_lower_upper": [lower, upper],
        "affected_dates": affected,
        "short_only_date_mean": mean(per_short),
        "short_only_dates": len(per_short),
        "leave_one_date_out": without,
    }


def self_test():
    begin = datetime(2024, 8, 4, 12)
    end = begin + timedelta(seconds=450)
    assert clocks(begin, begin, Decimal(30), set()) == ("SS", [])
    assert clocks(begin, end, Decimal(60), set()) == ("SL", [])
    assert clocks(begin, end, Decimal(60), {"contradictory-calendar"}) == (
        "SU", ["contradictory-calendar"]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("--details", type=Path, help="private JSON of all non-SS decisions")
    options = parser.parse_args()
    self_test()
    groups, exclusions = eligible(read(options.table))
    dates, reasons, same_file_flags, details = measure(groups)
    summary = summarize(dates)
    summary.update(exclusions=exclusions, unresolved_flags=reasons,
                   same_file_calendar_flags=same_file_flags)
    print(json.dumps(summary, indent=2))
    if options.details is not None:
        options.details.write_text(json.dumps(details, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
