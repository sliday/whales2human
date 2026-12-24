"""Independently verify the decisive Cabrera count and calendar gate."""
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import re
import sys

PIN = "5ddf3624dd35e1d958cc4b93860f7a4460b2ebb04d4a39c3258542b6f2c9d360"


def native(value):
    groups = re.fullmatch(r"CESCAB_([0-9]{4})([0-9]{2})([0-9]{2})_([0-9]{2})([0-9]{2})([0-9]{2})\.flac", value)
    if groups:
        return datetime(*map(int, groups.groups()))
    raise ValueError(value)


def calendar(value):
    groups = re.fullmatch(
        r"([0-9]{4})[-/]([0-9]{1,2})[-/]([0-9]{1,2})\s+"
        r"([0-9]{1,2}):([0-9]{2}):([0-9]{2})(?:\.([0-9]{1,6}))?", value.strip()
    )
    if groups is None:
        raise ValueError(value)
    pieces = groups.groups()
    return datetime(*map(int, pieces[:6]), int((pieces[6] or "").ljust(6, "0")))


def compatible(observed, native_start):
    try:
        return -1 <= (calendar(observed) - native_start).total_seconds() <= 31
    except ValueError:
        return False


def label(start, stop, span, valid_calendar):
    raven = "S" if span <= 60 else "L"
    if start == stop:
        return raven + ("S" if span <= 31 else "U")
    if start.date() != stop.date() or not valid_calendar:
        return raven + "U"
    seconds = int((stop - start).total_seconds())
    # Every positive cadence-compatible gap is at least 449 s.
    if seconds >= 449 and seconds % 450 in (449, 0, 1):
        return raven + "L"
    return raven + "U"


def recount(path):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == PIN
    lines = data.decode("utf-8-sig").splitlines()
    header = lines[0].split("\t")
    # Read named columns by position, without the scorer's parser or classifiers.
    fields = [header.index(name) for name in
              ("Species", "Signal Type", "Begin File", "End File", "Begin Time (s)",
               "End Time (s)", "Begin Date Time", "End Date", "End Clock Time")]
    intervals = defaultdict(list)
    for line in lines[1:]:
        columns = line.split("\t")
        p, kind, first, last, left, right, stamp1, day, stamp2 = (columns[k] for k in fields)
        if (p, kind) != ("Physeter macrocephalus", "clicks"):
            continue
        try:
            start, stop = native(first), native(last)
            a, b = Fraction(left), Fraction(right)
        except (ValueError, ZeroDivisionError):
            continue
        if 0 <= a < b:
            intervals[start, stop, a, b].append(
                compatible(stamp1, start) and compatible(f"{day} {stamp2}", stop)
            )
    days = defaultdict(Counter)
    for (start, stop, a, b), corroboration in intervals.items():
        days[start.date().isoformat()][label(start, stop, b - a, all(corroboration))] += 1
    return days


def main():
    assert label(native("CESCAB_20240804_120000.flac"), native("CESCAB_20240804_120000.flac"),
                 Fraction(30), True) == "SS"
    assert label(native("CESCAB_20240804_120000.flac"), native("CESCAB_20240804_120730.flac"),
                 Fraction(60), True) == "SL"
    days = recount(Path(sys.argv[1]))
    order = ("SS", "SL", "SU", "LS", "LL", "LU")
    pooled = [sum(counts[key] for counts in days.values()) for key in order]
    lower = sum(Fraction(c["SL"], sum(c.values())) for c in days.values()) / len(days)
    upper = sum(Fraction(c["SL"] + c["SU"], sum(c.values())) for c in days.values()) / len(days)
    print(json.dumps({
        "dates": {day: [counts[key] for key in order] for day, counts in sorted(days.items())},
        "total": pooled,
        "lower_upper": [float(lower), float(upper)],
        "exact_lower_upper": [str(lower), str(upper)],
    }, indent=2))


if __name__ == "__main__":
    main()
