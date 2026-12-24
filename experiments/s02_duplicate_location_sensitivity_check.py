"""Independent integer-grid replay of the post hoc S02 location sensitivity."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
import json
from math import comb
from pathlib import Path
from random import Random

PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
BAD = {"", "na", "#n/a", "noise", "-noise"}
DRAWS, SEED = 9999, 5601


def read(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("input SHA-256 does not match pinned S02 v2")
    groups = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for index, row in enumerate(csv.DictReader(stream)):
            day, clan, form, loc = (row[k].strip() for k in ("date", "clan_name", "coda_type", "loc"))
            if clan.lower() in BAD or form.lower() in BAD:
                continue
            try:
                if date.fromisoformat(day).isoformat() != day:
                    continue
                clicks = Fraction(row["nclicks"])
                if clicks.denominator != 1 or not 3 <= clicks <= 10:
                    continue
                gaps = [Fraction(row[f"ICI{i}"]) * 10**9 for i in range(1, int(clicks))]
            except (ValueError, ZeroDivisionError):
                continue
            if min(gaps) < 15_000_000:
                continue
            if any(value.denominator != 1 for value in gaps):
                raise ValueError("admitted ICI is off the nanosecond grid")
            vector = tuple(map(int, gaps))
            duration = (sum(vector) + 5_000_000) // 10_000_000
            groups[clan, form, int(clicks), duration, loc].append((index, day, vector))
    return groups


def candidate_indices(entries):
    ordered = sorted(range(len(entries)), key=lambda idx: entries[idx][2][0])
    for at, i in enumerate(ordered):
        left = entries[i][2]
        for next_at in range(at + 1, len(ordered)):
            j = ordered[next_at]
            right = entries[j][2]
            if right[0] - left[0] > 2_000_000:
                break
            if max(abs(a - b) for a, b in zip(left, right)) <= 2_000_000:
                yield i, j


def measure(panels):
    pairs = hits = 0
    expected = Fraction()
    dates, active = set(), []
    for _, entries in sorted(panels.items()):
        days = [entry[1] for entry in entries]
        counts = Counter(days)
        block_pairs = sum(comb(count, 2) for count in counts.values())
        pairs += block_pairs
        dates.update(day for day, count in counts.items() if count >= 2)
        edges = tuple(candidate_indices(entries))
        hits += sum(days[i] == days[j] for i, j in edges)
        expected += Fraction(block_pairs * len(edges), comb(len(entries), 2))
        if edges:
            active.append((days, edges))
    if len(dates) < 5:
        raise ValueError("insufficient dates for location sensitivity")
    rng = Random(SEED)
    tally = Counter()
    for _ in range(DRAWS):
        matches = 0
        for days, edges in active:
            labels = days.copy()
            rng.shuffle(labels)
            for i, j in edges:
                matches += labels[i] == labels[j]
        tally[matches] += 1
    tail = sum(count for n, count in tally.items() if n >= hits)
    return {
        "panels": len(panels), "dates": len(dates), "near": hits, "pairs": pairs,
        "observed": hits / pairs, "exact_mean": float(expected / pairs),
        "shuffle_mean": sum(n * count for n, count in tally.items()) / (pairs * DRAWS),
        "shuffle_min": min(tally) / pairs, "shuffle_max": max(tally) / pairs,
        "tail": tail, "p": (tail + 1) / (DRAWS + 1),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    groups = read(parser.parse_args().input)
    local, merged = {}, defaultdict(list)
    for key, entries in groups.items():
        counts = Counter(day for _, day, _ in entries)
        if len(counts) > 1 and any(count > 1 for count in counts.values()):
            local[key] = entries
            merged[key[:-1]].extend(entries)
    for entries in merged.values():
        entries.sort()
    print(json.dumps({
        "draws": DRAWS, "seed": SEED,
        "with_location": measure(local),
        "without_location_on_retained_rows": measure(merged),
    }, indent=2))


if __name__ == "__main__":
    main()
