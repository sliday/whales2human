"""Recount T-2047 pressure coverage before T-1632's estimated detachment."""
import argparse
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import sys

# Isolated mode omits the script directory; use only the two trusted sibling modules.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface_event_latency import (
    date_key, depth_series, display, read_pressure, read_rows, shallow_runs,
)
from surface_event_latency_check import classify


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"{path.name}: SHA-256 mismatch")


def checked_classes(pressure, filename):
    classes, _ = shallow_runs(depth_series(pressure))
    independent, _, _ = classify(pressure)
    if classes != independent:
        raise ValueError(f"{filename}: pressure classifications disagree")
    return classes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retag", required=True, type=Path)
    parser.add_argument("--tags", required=True, type=Path)
    args = parser.parse_args()

    table = Path("experiments/behaviour-labels/deployments.csv")
    verify(table, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    verify(args.retag, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    off = {row["tag"]: int(row["off_whale_s"]) for row in read_rows(table)}
    dates = defaultdict(set)
    for row in read_rows(args.retag):
        # Use only tag and date for the original manifest match and date support.
        dates[row["Tag"].strip()].add(date_key(row["Date"]))

    totals = Counter()
    by_date = defaultdict(Counter)
    count = 0
    manifest = Path("experiments/surface-event-latency-inputs.sha256")
    for line in manifest.read_text().splitlines():
        digest, relative_path = line.split()
        filename = Path(relative_path).name
        tag = filename[:9]
        year = "20" + tag[2:4]
        days = {day for day in dates["sw" + tag[5:]] if day.startswith(year)}
        if len(days) != 1:
            raise ValueError(f"{tag}: expected one normalized recording date, found {len(days)}")
        day = next(iter(days))
        path = args.tags / filename
        verify(path, digest)
        pressure = read_pressure(path)
        end = min(len(pressure), off[tag] * 10)
        classes = checked_classes(pressure[:end], filename)
        totals.update(classes.values())
        by_date[day].update(classes.values())
        count += 1
        for start, kind in classes.items():
            if kind == "edge":
                print(f"EDGE {tag} {day} off_s={off[tag]} follow_up_s={(end - start) / 10:.1f}")
        if tag == "sw16_115b":
            # Reviewer-cited T-2403 boundary, used only as a one-tag illustration.
            alternative = checked_classes(pressure[:32200], filename)
            print(f"BOUNDARY_EXAMPLE {tag} {off[tag]} s: {display(Counter(classes.values()))}")
            print(f"BOUNDARY_EXAMPLE {tag} 3220 s: {display(Counter(alternative.values()))}")

    mixed = sorted(day for day, counts in by_date.items() if counts["full"] and counts["edge"])
    print(f"DETACHMENT {count} profiles {display(totals)} total={sum(totals.values())}")
    print(f"DATE_SUPPORT edge={sum(counts['edge'] > 0 for counts in by_date.values())} "
          f"both={len(mixed)} {' '.join(mixed)}")
    print("Both classifiers agree on every event start and class.")


if __name__ == "__main__":
    main()
