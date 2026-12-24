"""Post hoc S02 location sensitivity on the original collision test."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
from statistics import fmean

DRAWS, SEED = 9999, 5601


def matched_panels(path, primary):
    if sha256(path.read_bytes()).hexdigest() != primary["SHA"]:
        raise ValueError("input SHA-256 does not match pinned S02 v2")
    placed = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            parsed = primary["parse_row"](row, line)
            if isinstance(parsed, str):
                continue
            key, value = parsed
            placed[key + (row["loc"].strip(),)].append((line, value))
    with_place, pooled = {}, defaultdict(list)
    for key, rows in placed.items():
        counts = Counter(value[0] for _, value in rows)
        if len(counts) >= 2 and max(counts.values()) >= 2:
            with_place[key] = [value for _, value in rows]
            pooled[key[:-1]].extend(rows)
    # Restore the original source order after merging the location panels.
    without_place = {key: [value for _, value in sorted(rows)]
                     for key, rows in pooled.items()}
    return with_place, without_place


def measure(panels, primary):
    observed, hits, denominator, dates, eligible = primary["score"](primary["prepare"](panels))
    if len(dates) < 5:
        raise ValueError("insufficient dates for location sensitivity")
    shuffled = primary["null_rates"](eligible, DRAWS, SEED)
    tail = sum(rate >= observed for rate in shuffled)
    return {
        "panels": len(eligible), "dates": len(dates), "near": hits, "pairs": denominator,
        "observed": observed, "exact_mean": primary["exact_null_mean"](eligible),
        "shuffle_mean": fmean(shuffled), "shuffle_min": min(shuffled), "shuffle_max": max(shuffled),
        "tail": tail, "p": (tail + 1) / (DRAWS + 1),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    primary = run_path(str(Path(__file__).with_name("s02_duplicate_collision.py")))
    with_place, without_place = matched_panels(args.input, primary)
    print(json.dumps({
        "draws": DRAWS, "seed": SEED,
        "with_location": measure(with_place, primary),
        "without_location_on_retained_rows": measure(without_place, primary),
    }, indent=2))


if __name__ == "__main__":
    main()
