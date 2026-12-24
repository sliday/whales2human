#!/usr/bin/env python3
"""Independent S02 conditional near-collision recount and permutation check."""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import math
import random
import statistics
import sys
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def read_input(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != PIN:
        raise RuntimeError("pinned S02 v2 checksum mismatch")
    eligible = {}
    dropped = Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"clan_name", "coda_type", "date", "nclicks", "ICI1"}
        if not required <= set(reader.fieldnames or []):
            raise RuntimeError("required S02 columns absent")
        nrows = 0
        for r in reader:
            nrows += 1
            d = (r.get("date") or "").strip()
            try:
                parts = d.split("-")
                if len(parts) != 3 or len(parts[0]) != 4:
                    raise ValueError
                y, m, day = map(int, parts)
                import datetime
                datetime.date(y, m, day)
            except ValueError:
                dropped["date"] += 1
                continue
            c = (r.get("clan_name") or "").strip()
            t = (r.get("coda_type") or "").strip()
            if any(s.lower() in ("", "na", "#n/a", "noise", "-noise") for s in (c, t)):
                dropped["labels"] += 1
                continue
            try:
                count = Decimal((r.get("nclicks") or "").strip())
                if count != count.to_integral_value() or count < 3 or count > 10:
                    raise ValueError
                k = int(count)
            except Exception:
                dropped["nclicks"] += 1
                continue
            vector = []
            try:
                for j in range(k - 1):
                    gap = Decimal((r.get(f"ICI{j+1}") or "").strip())
                    if not gap.is_finite() or gap < Decimal("0.015"):
                        raise ValueError
                    vector.append(gap)
            except Exception:
                dropped["ici"] += 1
                continue
            total = sum(vector, Decimal(0))
            bin10 = int((total * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
            key = (c, t, k, bin10)
            eligible.setdefault(key, []).append((d, vector))
    # Keep only panels with cross-date controls and same-date opportunities.
    eligible = {key: rows for key, rows in eligible.items()
                if len(set(d for d, _ in rows)) > 1
                and max(Counter(d for d, _ in rows).values()) > 1}
    return eligible, dropped, nrows


def close(a, b):
    if len(a) != len(b):
        return False
    return all(abs(x - y) <= Decimal("0.002") for x, y in zip(a, b))


def prepare(panels):
    result = []
    for panel in sorted(panels):
        entries = panels[panel]
        links = []
        if entries:
            order = sorted(range(len(entries)), key=lambda i: (entries[i][1][0], i))
            for pos, left in enumerate(order):
                for nxt in range(pos + 1, len(order)):
                    right = order[nxt]
                    if entries[right][1][0] - entries[left][1][0] > Decimal("0.002"):
                        break
                    if close(entries[left][1], entries[right][1]):
                        links.append((min(left, right), max(left, right)))
            links.sort()
        result.append((entries, links))
    return result


def calc(prepared, excluded_date=None):
    pairs = 0
    near = 0
    per_date = Counter()
    chunks = []
    for all_entries, all_links in prepared:
        retained = {i: (d, v) for i, (d, v) in enumerate(all_entries)
                    if d != excluded_date}
        entries = list(retained.values())
        alloc = Counter(d for d, _ in entries)
        if len(alloc) < 2 or max(alloc.values(), default=0) < 2:
            continue
        pairs += sum(count * (count - 1) // 2 for count in alloc.values())
        for d, count in alloc.items():
            if count > 1:
                per_date[d] += count * (count - 1) // 2
        remap = {old: new for new, old in enumerate(retained)}
        links = [(remap[i], remap[j]) for i, j in all_links
                 if i in remap and j in remap]
        near += sum(entries[i][0] == entries[j][0] for i, j in links)
        chunks.append((entries, links))
    return (near / pairs if pairs else math.nan), near, pairs, per_date, chunks


def permute(chunks, draws, seed):
    gen = random.Random(seed)
    fixed_denominator = sum(
        n * (n - 1) // 2
        for entries, _ in chunks
        for n in Counter(d for d, _ in entries).values()
    )
    active_chunks = [(entries, links) for entries, links in chunks if links]
    vals = []
    for _ in range(draws):
        same = 0
        for entries, links in active_chunks:
            labels = [entry[0] for entry in entries]
            gen.shuffle(labels)
            for a, b in links:
                if labels[a] == labels[b]:
                    same += 1
        vals.append(same / fixed_denominator if fixed_denominator else math.nan)
    return vals


def expectation(chunks):
    total_expected = 0.0
    total_pairs = 0
    for entries, links in chunks:
        counts = Counter(date for date, _ in entries)
        size = len(entries)
        total_pairs += sum(count * (count - 1) // 2 for count in counts.values())
        chance = sum(count * (count - 1) for count in counts.values()) / (size * (size - 1))
        total_expected += len(links) * chance
    return total_expected / total_pairs if total_pairs else math.nan


def go(path, draws, seed):
    panels, dropped, nrows = read_input(path)
    prepped = prepare(panels)
    obs, n, den, per_date, blocks = calc(prepped)
    if not math.isfinite(obs) or len(per_date) < 5:
        print(f"support insufficient rows={nrows} panels={len(panels)} dates={len(per_date)} pairs={den}")
        return 2
    sims = permute(blocks, draws, seed)
    avg = statistics.fmean(sims)
    tail = sum(x >= obs for x in sims)
    p = (tail + 1) / (draws + 1)
    print(f"input_sha256 {PIN}")
    print(f"rows total={nrows} eligible_panels={len(panels)} qualifying_dates={len(per_date)}")
    for label in ("date", "labels", "nclicks", "ici", "duration"):
        print(f"excluded {label}={dropped[label]}")
    print(f"observed near_pairs={n} eligible_pairs={den} rate={obs:.12g}")
    print(f"null reps={draws} seed={seed} mean={avg:.12g} median={statistics.median(sims):.12g} min={min(sims):.12g} max={max(sims):.12g}")
    print(f"null_exact_mean {expectation(blocks):.12g}")
    print(f"comparison excess={obs-avg:.12g} p_one_sided={p:.12g}")
    for d in sorted(per_date):
        hits = sum(sum(rows[a][0] == d and rows[b][0] == d for a, b in links)
                   for rows, links in blocks)
        print(f"date {d} near_pairs={hits} eligible_pairs={per_date[d]}")
    for d in sorted(per_date):
        lobs, ln, ld, _, lblocks = calc(prepped, d)
        lavg = expectation(lblocks)
        print(f"omit_date {d} near_pairs={ln} eligible_pairs={ld} rate={lobs:.12g} null_mean={lavg:.12g} excess={lobs-lavg:.12g}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", type=Path)
    ap.add_argument("--permutations", type=int, default=9999)
    ap.add_argument("--seed", type=int, default=5601)
    a = ap.parse_args()
    if a.permutations != 9999 or a.seed != 5601:
        ap.error("frozen settings are --permutations 9999 --seed 5601")
    try:
        return go(a.input, a.permutations, a.seed)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
