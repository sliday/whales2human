"""Replay the ADEON worksheet review-candidate audit."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from statistics import mean

HOUR = timedelta(hours=1)
ANCHOR = datetime(2018, 11, 5)
MANIFEST = Path(__file__).resolve().parent.parent / "adeon-listener.sha256"


def load_inputs(directory):
    hashes = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if line.endswith(".csv"):
            digest, path = line.split()
            hashes[Path(path).name] = digest
    if len(hashes) != 4:
        raise ValueError("Manifest must specify four worksheets")
    for name, digest in sorted(hashes.items()):
        path = directory / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Digest mismatch for {name}")
        rows = {}
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            auto, = [header for header in reader.fieldnames
                     if header.startswith("AutomatedSpermWhale(")]
            for field in ("Time(UTC)", "ValidatedSpermWhale"):
                if reader.fieldnames.count(field) != 1:
                    raise ValueError(f"Expected exactly one {field} header in {name}")
            for row in reader:
                raw = row["Time(UTC)"]
                clock = datetime.strptime(raw, "%Y-%m-%d %H:%M")
                if clock in rows:
                    raise ValueError(f"Duplicate time in {name}")
                rows[clock] = (row[auto], row["ValidatedSpermWhale"])
        yield name, rows


def block(clock):
    return (clock - ANCHOR).days // 28


def tally(inputs, guard, ledger=None):
    counts = defaultdict(Counter)
    for name, rows in inputs:
        cells = defaultdict(dict)
        for clock, (auto, validated) in sorted(rows.items()):
            record = counts[name, block(clock)]
            record["rows"] += 1
            cell = (clock.date(), clock.hour // 6)
            previous = clock - HOUR
            if auto not in {"0", "1"}:
                status = "auto_unavailable"
            elif validated != "0":
                status = "center_validated_nonzero_or_unknown"
            elif any(clock + i * HOUR not in rows
                     for i in range(-guard, guard + 1)):
                status = "guard_missing"
            elif any(rows[clock + i * HOUR][1] != "0"
                     for i in range(-guard, guard + 1)):
                status = "guard_validated_nonzero_or_unknown"
            else:
                status = "eligible"
                cells[cell][clock] = int(auto)
            record[status] += 1
            if ledger is not None:
                previous_alert = cells.get(cell, {}).get(previous) == 1
                merged = status == "eligible" and auto == "1" and previous_alert
                ledger.writerow((name, clock.isoformat(timespec="minutes"),
                                 status, auto, int(merged)))

        for eligible in cells.values():
            record = counts[name, block(next(iter(eligible)))]
            n, m = len(eligible), sum(eligible.values())
            predecessors = [(clock, clock - HOUR) for clock in eligible
                            if clock - HOUR in eligible]
            e = len(predecessors)
            record["alerts"] += m
            record["edges"] += e
            record["merges"] += sum(eligible[a] * eligible[b] for a, b in predecessors)
            record["expected"] += e * m * (m - 1) / (n * (n - 1)) if n >= 2 else 0
            record["informative"] += int(e > 0 and 2 <= m < n)
    return counts


def summarize(counts):
    rates = defaultdict(Counter)
    for (name, _), stats in counts.items():
        rates[name].update(stats)
    for stats in rates.values():
        if stats["alerts"]:
            stats["observed_rate"] = 100 * stats["merges"] / stats["alerts"]
            stats["expected_rate"] = 100 * stats["expected"] / stats["alerts"]
    return rates


def difference(rates):
    values = [s["observed_rate"] - s["expected_rate"]
              for s in rates.values() if s["alerts"]]
    return mean(values) if values else None


def bootstrap(counts, names, blocks):
    if not names:
        return None
    rng = Random(23636)
    values = []
    by_block = {block_id: [counts.get((name, block_id), Counter()) for name in names]
                for block_id in blocks}
    for _ in range(2200):
        chosen = Counter(rng.choice(blocks) for _ in blocks)
        alerts = [0] * len(names)
        excess = [0.0] * len(names)
        for block_id, multiplicity in chosen.items():
            for i, stats in enumerate(by_block[block_id]):
                alerts[i] += multiplicity * stats["alerts"]
                excess[i] += multiplicity * (stats["merges"] - stats["expected"])
        if all(alerts):
            values.append(mean(100 * excess[i] / m for i, m in enumerate(alerts)))
        if len(values) == 2000:
            values.sort()
            return [values[49], values[1949]]
    return None


def analyze(inputs, ledger):
    counts = tally(inputs, 1, ledger)
    rates = summarize(counts)
    names = sorted(name for name, stats in rates.items() if stats["alerts"])
    blocks = sorted({block_id for _, block_id in counts})
    dropped_deployment = {name: difference({k: v for k, v in rates.items() if k != name})
                          for name in names}
    dropped_block = {
        (ANCHOR + timedelta(days=28 * block_id)).date().isoformat():
            difference(summarize({k: v for k, v in counts.items() if k[1] != block_id}))
        for block_id in blocks
    }
    info_blocks = len({b for (_, b), s in counts.items() if s["informative"]})
    info_deployments = sum(s["informative"] > 0 for s in rates.values())
    total_alerts = sum(s["alerts"] for s in rates.values())
    total_info = sum(s["informative"] for s in rates.values())
    deletions = [*dropped_deployment.values(), *dropped_block.values()]
    support = total_alerts >= 100 and total_info >= 40 and info_blocks >= 8 and info_deployments >= 2
    interval = bootstrap(counts, names, blocks)
    delta = difference(rates)
    verdict = "inconclusive"
    if support and interval:
        if delta >= 5 and interval[0] > 0 and all(x > 0 for x in deletions if x is not None):
            verdict = "practical_excess_supported"
        elif interval[1] < 5:
            verdict = "practical_excess_excluded"
    second_guard = summarize(tally(inputs, 2))
    return {
        "deployments": rates, "difference": delta, "interval": interval,
        "informative_blocks": info_blocks, "informative_deployments": info_deployments,
        "deletions_deployment": dropped_deployment, "deletions_block": dropped_block,
        "second_guard_deployments": second_guard,
        "second_guard_difference": difference(second_guard),
        "support": support, "verdict": verdict,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--ledger", type=Path, help="Optional local row-level audit CSV")
    args = parser.parse_args()
    inputs = list(load_inputs(args.inputs))
    if args.ledger is None:
        result = analyze(inputs, None)
    else:
        with args.ledger.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(("file", "utc", "status", "automatic_flag", "merged_into_previous"))
            result = analyze(inputs, writer)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
