"""Audit the post hoc fixed-margin ceiling and detector headers for T-1152."""

import argparse
import csv
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import DEPLOYMENTS, records


def header_metrics(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        header = next(csv.reader(stream))
    (label,) = [name for name in header if name.startswith("AutomatedSpermWhale(")]
    match = re.fullmatch(r"AutomatedSpermWhale\(P:([0-9.]+)_R:([0-9.]+)\)", label)
    if match is None:
        raise ValueError(f"Unexpected detector header in {path.name}")
    return dict(zip(("precision", "recall"), map(float, match.groups())))


def audit(directory):
    sheets, _, _ = records(directory)
    campaigns = {}
    ceilings = []
    for campaign in DEPLOYMENTS:
        ble, sav = (sheets[campaign, station] for station in ("BLE", "SAV"))
        cells = defaultdict(list)
        for day, hour in ble.keys() & sav.keys():
            cells[day, hour // 6].append((ble[day, hour], sav[day, hour]))
        margins = [tuple(sum(flag == "1" for flag in channel) for channel in zip(*flags))
                   for flags in cells.values() if len(flags) == 6
                   and all(x in ("0", "1") and y in ("0", "1") for x, y in flags)]
        highest_joint = sum(min(left, right) for left, right in margins)
        alert_counts = [sum(station) for station in zip(*margins)]
        expected = Fraction(sum(left * right for left, right in margins), 6)
        ceiling = (highest_joint - expected) * 100 / sum(alert_counts)
        ceilings.append(ceiling)
        campaigns[campaign] = {
            "complete_cells": len(margins),
            "highest_joint_hours_given_margins": highest_joint,
            "expected_joint_hours_under_rotations": float(expected),
            "excess_ceiling_per_100_station_alerts": float(ceiling),
            "station_alert_rows": dict(zip(("BLE", "SAV"), alert_counts)),
            "worksheet_header_metrics": {station: header_metrics(directory / f"{campaign}_{station}.csv")
                                         for station in ("BLE", "SAV")},
        }
    return {"campaigns": campaigns, "equal_campaign_excess_ceiling_per_100_station_alerts":
            float(sum(ceilings) / len(ceilings))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    print(json.dumps(audit(parser.parse_args().inputs), indent=2))
