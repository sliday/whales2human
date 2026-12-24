"""Replay the fixed-pair ADEON silence-to-start order audit."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
from statistics import mean


HERE = Path(__file__).resolve().parent
DIGESTS = {
    "events.csv": "ce14d9e820470ddfec0e1639f942aa18070367e74c2f7253564c1a58010351e8",
    "onsets.csv": "11f05aa7c1c8a8acce55f761d69c6b32c81394462680968018abc7c382d1038e",
}
DEVELOPMENT = {"ble_amar384", "sav_amar509", "wil_amar504"}
MEASUREMENTS = ("original", "end_only", "start_only", "both")
CATEGORIES = ("reversed", "tie", "near", "beyond")


def load(name):
    path = HERE / name
    if sha256(path.read_bytes()).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Unexpected SHA-256 for {name}")
    keyed = {}
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            key = tuple(row[field] for field in ("station", "file", "kind", "t"))
            if key in keyed:
                raise ValueError(f"Duplicate event key in {name}")
            keyed[key] = row
    return keyed


def classify(lag):
    if lag < 0:
        return "reversed"
    if lag == 0:
        return "tie"
    if lag < 120:
        return "near"
    return "beyond"


def pairs():
    events, onsets = load("events.csv"), load("onsets.csv")
    if events.keys() != onsets.keys():
        raise ValueError("The event and onset keys differ")

    recordings = defaultdict(lambda: {"start": [], "end": []})
    durations = {}
    for key, row in events.items():
        station, file, kind, t = key
        clock, bearing, duration = map(Decimal, (t, row["az"], row["seconds"]))
        extension = Decimal(onsets[key]["late"])
        if not all(value.is_finite() for value in (clock, bearing, duration, extension)):
            raise ValueError("Nonfinite event measurement")
        if extension < 0 or durations.setdefault(key[:2], duration) != duration:
            raise ValueError("Invalid correction or inconsistent file duration")
        recordings[station, file][kind].append((key, clock, bearing, extension))

    for (station, file), tracks in sorted(recordings.items()):
        stamp = datetime.strptime(re.search(r"\d{8}T\d{6}", file).group(), "%Y%m%dT%H%M%S")
        day = stamp.date()
        _, week, weekday = day.isocalendar()
        if station in DEVELOPMENT:
            panel = "development"
        elif day >= date(2018, 11, 1) or (week % 2 == 1 and weekday != 1):
            panel = "reused_test"
        else:
            continue
        seconds = durations[station, file]
        for a, b in product(tracks["end"], tracks["start"]):
            separation = abs(a[2] - b[2]) % 360
            if min(separation, 360 - separation) < 8:
                continue
            early_b, late_a = b[1] - b[3], a[1] + a[3]
            lags = b[1] - a[1], b[1] - late_a, early_b - a[1], early_b - late_a
            if not (lags[3] <= min(lags[1:3]) <= max(lags[1:3]) <= lags[0]):
                raise ValueError("Corrected lag increased")
            keep_end, keep_start = late_a < seconds - 105, early_b >= 25
            keep = True, keep_end, keep_start, keep_end and keep_start
            bins = tuple(map(classify, lags))
            yield {
                "panel": panel,
                "date": day.isoformat(),
                "station_day": (station.split("_")[0], day.isoformat()),
                "end_key": a[0],
                "start_key": b[0],
                "lags": lags,
                "bins": bins,
                "edge_bins": tuple(value if ok else "edge" for value, ok in zip(bins, keep)),
                "clear_reversal": bins[0] == "near" and keep_end and lags[1] < -1,
            }


def public_summary(rows):
    clear = [row for row in rows if row["clear_reversal"]]
    by_day = defaultdict(list)
    for row in rows:
        if row["bins"][0] == "near":
            by_day[row["station_day"]].append(row)
    retention = {}
    for i, name in enumerate(MEASUREMENTS[1:], start=1):
        daily = {
            day: mean(row["edge_bins"][i] == "near" for row in cases)
            for day, cases in by_day.items()
        }
        dates = sorted({day[1] for day in daily})
        deleted = [mean(value for day, value in daily.items() if day[1] != drop) for drop in dates] if len(dates) > 1 else []
        retention[name] = {
            "equal_station_day": mean(daily.values()) if daily else None,
            "leave_one_utc_date_range": [min(deleted), max(deleted)] if deleted else [],
        }
    tables = {}
    for field in ("bins", "edge_bins"):
        targets = CATEGORIES + ("edge",) if field == "edge_bins" else CATEGORIES
        counts = {}
        for i, name in enumerate(MEASUREMENTS[1:], start=1):
            matrix = Counter((row["bins"][0], row[field][i]) for row in rows)
            counts[name] = {source: [matrix[source, target] for target in targets] for source in CATEGORIES}
        tables[field] = counts
    keys = sorted([row["end_key"], row["start_key"]] for row in clear)
    return {
        "pairs": len(rows),
        "recordings": len({row["end_key"][:2] for row in rows}),
        "utc_dates": len({row["date"] for row in rows}),
        "station_days": len({row["station_day"] for row in rows}),
        "near_station_days": len(by_day),
        "original": {label: sum(row["bins"][0] == label for row in rows) for label in CATEGORIES},
        **tables,
        "retention": retention,
        "clear_reversals": len(clear),
        "clear_reversal_utc_dates": len({row["date"] for row in clear}),
        "clear_reversal_margins_s": sorted(float(-row["lags"][1]) for row in clear),
        "clear_reversal_digest": sha256(json.dumps(keys, separators=(",", ":")).encode()).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", type=Path, help="Write a private JSONL ledger of changed pairs")
    args = parser.parse_args()
    grouped = defaultdict(list)
    for row in pairs():
        grouped[row["panel"]].append(row)
    if args.audit:
        with args.audit.open("w", encoding="utf-8", newline="\n") as handle:
            for rows in grouped.values():
                for row in rows:
                    if any(label != row["bins"][0] for label in row["edge_bins"]):
                        print(json.dumps(row, default=str), file=handle)
    print(json.dumps({key: public_summary(rows) for key, rows in sorted(grouped.items())}, indent=2))


if __name__ == "__main__":
    main()
