"""Score the frozen cross-station ADEON worksheet-hour contrast."""

import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import NamedTuple


CAMPAIGNS = ("ADEON3_2018-11", "ADEON4_2019-10")
SITES = ("BLE", "SAV")
MINUTES = ((56, 52), (57, 53))
ANCHOR = datetime(2018, 11, 5).date()
MANIFEST = Path(__file__).resolve().parent.parent / "adeon-listener.sha256"


class Counts(NamedTuple):
    flags: int = 0
    joint: int = 0
    phase_sum: int = 0
    inside_flags: int = 0
    inside_joint: int = 0
    neighbor_sum: int = 0


def combine(counts):
    columns = zip(*counts)
    return Counts(*(sum(column) for column in columns))


def fields(directory):
    pins = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            digest, relative_path = line.split()
            pins[Path(relative_path).name] = digest

    sheets = {}
    source = {}
    for campaign, minutes in zip(CAMPAIGNS, MINUTES):
        for site, phase in zip(SITES, minutes):
            filename = f"{campaign}_{site}.csv"
            path = directory / filename
            if hashlib.sha256(path.read_bytes()).hexdigest() != pins[filename]:
                raise ValueError(f"SHA-256 mismatch for {filename}")
            rows = {}
            with path.open(encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                header = reader.fieldnames or []
                labels = [name for name in header if name.startswith("AutomatedSpermWhale(")]
                if len(labels) != 1 or header.count("Time(UTC)") != 1:
                    raise ValueError(f"Unexpected headers in {filename}")
                for row in reader:
                    timestamp = datetime.strptime(row["Time(UTC)"], "%Y-%m-%d %H:%M")
                    hour = timestamp.replace(minute=0)
                    if timestamp.minute != phase or hour in rows:
                        raise ValueError(f"Unexpected UTC minute or duplicate hour in {filename}")
                    rows[hour] = row[labels[0]]
            sheets[campaign, site] = rows
            source[filename] = {"rows": len(rows), "nonbinary": sum(v not in ("0", "1") for v in rows.values())}
    return sheets, source


def remove_duplicate_hours(sheets):
    duplicates = {}
    for site in SITES:
        first, second = (sheets[campaign, site] for campaign in CAMPAIGNS)
        overlap = first.keys() & second.keys()
        duplicates[site] = len(overlap)
        for hour in overlap:
            del first[hour]
            del second[hour]
    return duplicates


def measure(ble, sav):
    inside = range(1, 5)
    return Counts(
        sum(ble) + sum(sav),
        sum(a * b for a, b in zip(ble, sav)),
        sum(ble) * sum(sav),
        sum(ble[i] + sav[i] for i in inside),
        sum(ble[i] * sav[i] for i in inside),
        sum(
            ble[i] * (sav[i - 1] + sav[i + 1]) + sav[i] * (ble[i - 1] + ble[i + 1])
            for i in inside
        ),
    )


def collect_cells(ble, sav):
    cells = defaultdict(dict)
    paired = ble.keys() & sav.keys()
    for hour in paired:
        day, band = hour.date(), hour.hour // 6
        cells[day, band][hour.hour % 6] = (ble[hour], sav[hour])
    audit = dict(
        ble_without_sav=len(ble) - len(paired), sav_without_ble=len(sav) - len(paired),
        paired_hours=len(paired), incomplete_cells=0, nonbinary_cells=0, excluded_paired_hours=0,
    )
    scored = []
    for (day, band), hours in sorted(cells.items()):
        if len(hours) < 6:
            audit["incomplete_cells"] += 1
            audit["excluded_paired_hours"] += len(hours)
            continue
        values = [hours[index] for index in range(6)]
        if any(flag not in ("0", "1") for row in values for flag in row):
            audit["nonbinary_cells"] += 1
            audit["excluded_paired_hours"] += 6
            continue
        x, y = zip(*[tuple(map(int, row)) for row in values])
        informative = 1 <= sum(x) <= 5 and 1 <= sum(y) <= 5
        scored.append((day, band, informative, measure(x, y)))
    return scored, audit


def rates(counts):
    if counts.flags:
        observed = 100 * counts.joint / counts.flags
        expected = 100 * counts.phase_sum / (6 * counts.flags)
        excess = 100 * (6 * counts.joint - counts.phase_sum) / (6 * counts.flags)
    else:
        observed = expected = excess = None
    adjacent = None
    if counts.inside_flags:
        adjacent = 100 * (4 * counts.inside_joint - counts.neighbor_sum) / (4 * counts.inside_flags)
    return dict(observed=observed, expected=expected, excess=excess, adjacent=adjacent)


def mean_defined(values):
    values = tuple(values)
    return None if None in values else sum(values) / len(values)


def block_excess(block_totals):
    totals = [combine(campaign_counts) for campaign_counts in zip(*block_totals)]
    return mean_defined(rates(counts)["excess"] for counts in totals)


def resample(block_totals):
    rng = random.Random(115275)
    n_blocks = len(block_totals)
    draws = []
    if n_blocks:
        for _ in range(2200):
            sample = [block_totals[rng.randrange(n_blocks)] for _ in range(n_blocks)]
            estimate = block_excess(sample)
            if estimate is not None:
                draws.append(estimate)
            if len(draws) == 2000:
                draws.sort()
                return [draws[49], draws[1949]]
    return None


def verdict(supported, interval, mean_rates, panels, deletions):
    if not supported or interval is None:
        return "inconclusive"
    if interval[1] < 2:
        return "material_excess_ruled_out"
    if (mean_rates["excess"] >= 2 and interval[0] > 0
            and all(panel["rates"]["excess"] > 0 for panel in panels.values())
            and all(value is not None and value > 0 for value in deletions.values())
            and mean_rates["adjacent"] is not None and mean_rates["adjacent"] > 0):
        return "material_excess_supported"
    return "inconclusive"


def analyze(sheets):
    panels, blocks, ledger = {}, defaultdict(lambda: defaultdict(list)), []
    informative_blocks = set()
    for campaign in CAMPAIGNS:
        cells, audit = collect_cells(*(sheets[campaign, site] for site in SITES))
        counts = combine(row[3] for row in cells)
        signs = Counter()
        for day, band, informative, row in cells:
            block = (day - ANCHOR).days // 28
            blocks[block][campaign].append(row)
            if informative:
                informative_blocks.add(block)
            excess_scaled = 6 * row.joint - row.phase_sum
            signs[(excess_scaled > 0) - (excess_scaled < 0)] += 1
            ledger.append((campaign, day.isoformat(), band, informative, *row, excess_scaled))
        panels[campaign] = dict(
            audit=audit, cells=len(cells), dates=len({row[0] for row in cells}),
            informative_cells=sum(row[2] for row in cells), counts=counts._asdict(),
            cell_excess_signs=dict(negative=signs[-1], tied=signs[0], positive=signs[1]), rates=rates(counts),
        )
    ordered_blocks = sorted(blocks)
    totals = [tuple(combine(blocks[block][campaign]) for campaign in CAMPAIGNS) for block in ordered_blocks]
    deletions = {str(block): block_excess(totals[:i] + totals[i + 1:]) if len(totals) > 1 else None
                 for i, block in enumerate(ordered_blocks)}
    interval = resample(totals)
    mean_rates = {key: mean_defined(panel["rates"][key] for panel in panels.values())
                  for key in ("observed", "expected", "excess", "adjacent")}
    informative_cells = [panel["informative_cells"] for panel in panels.values()]
    supported = sum(informative_cells) >= 20 and min(informative_cells) >= 4 and len(informative_blocks) >= 8
    return dict(
        panels=panels, mean_rates=mean_rates, informative_blocks=len(informative_blocks),
        blocks=len(totals), support_passed=supported, interval=interval, delete_block=deletions,
        verdict=verdict(supported, interval, mean_rates, panels, deletions),
    ), ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--ledger", type=Path, help="Optional local CSV of cellwise contrasts")
    args = parser.parse_args()
    sheets, source = fields(args.inputs)
    duplicate_keys = remove_duplicate_hours(sheets)
    summary, ledger = analyze(sheets)
    if args.ledger:
        with args.ledger.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("campaign", "utc_date", "six_hour_band", "informative", *Counts._fields, "excess_scaled_by_6"))
            writer.writerows(ledger)
    print(json.dumps(dict(source=source, duplicate_keys=duplicate_keys, **summary), indent=2))


if __name__ == "__main__":
    main()
