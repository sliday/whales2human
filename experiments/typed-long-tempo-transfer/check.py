#!/usr/bin/env python3
"""Independent direct-sum recount for the typed-to-long tempo analysis."""
import csv
import hashlib
import hashlib
import math
import random
import statistics
import sys
from collections import defaultdict
from datetime import date


MISSING = ("", "#N/A", "NA", "NaN", "nan")
INPUT_SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def read_data(filename):
    with open(filename, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != INPUT_SHA256:
            raise SystemExit("input SHA-256 does not match S02 Pacific v2")
    ordinary, long_calls = defaultdict(list), defaultdict(list)
    audit = defaultdict(int)
    with open(filename, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            try:
                count = int(row["nclicks"])
                kind = row["coda_type"].strip()
                group, place = row["clan_name"].strip(), row["loc"].strip()
                if 3 <= count <= 10:
                    audit["typed"] += 1
                    if kind in MISSING:
                        raise SystemExit("S02 boundary check failed: a 3–10-click call lacks coda_type")
                if 11 <= count <= 29:
                    audit["long"] += 1
                    if kind not in MISSING:
                        raise SystemExit("S02 boundary check failed: an 11–29-click call has coda_type")
                    audit["long_missing_clan"] += int(group in MISSING)
                    audit["long_missing_area"] += int(place in MISSING)
                stamp = date.fromisoformat(row["date"])
                if stamp.isoformat() != row["date"] or stamp.year != int(row["year"]):
                    continue
                values = [float(row["ICI" + str(j)]) for j in range(1, count)]
                if len(values) != count - 1 or min(values) <= 0 or not all(math.isfinite(x) for x in values):
                    continue
                y = math.log(sum(values) / (count - 1))
            except (ValueError, KeyError, TypeError, ZeroDivisionError):
                continue
            typ = kind
            if group in MISSING or place in MISSING:
                continue
            if 3 <= count <= 10 and typ not in MISSING:
                ordinary[(place, group, stamp.isoformat(), count)].append(y)
            elif 11 <= count <= 29 and typ in MISSING:
                long_calls[(place, stamp.isoformat(), group)].append((count, y))
    return ordinary, long_calls, audit


def line(xs, ys, ws):
    # Solve the weighted two-column normal equations directly.
    a = sum(ws)
    b = sum(w * x for x, w in zip(xs, ws))
    c = sum(w * x * x for x, w in zip(xs, ws))
    d = sum(w * y for y, w in zip(ys, ws))
    e = sum(w * x * y for x, y, w in zip(xs, ys, ws))
    det = a * c - b * b
    if not det:
        raise ValueError("click count does not vary")
    return (d * c - b * e) / det, (a * e - b * d) / det


def median_abs(calls, coeff):
    return statistics.median(abs(y - coeff[0] - coeff[1] * math.log(n)) for n, y in calls)


def quantile(items, q):
    ordered = sorted(items)
    pos = q * (len(ordered) - 1)
    lo, hi = int(pos), min(int(pos) + 1, len(ordered) - 1)
    return ordered[lo] + (pos - lo) * (ordered[hi] - ordered[lo])


def main(filename, diagnostic_file=None):
    ordinary, long_calls, audit = read_data(filename)
    targets = []
    for (place, day, clan), calls in sorted(long_calls.items()):
        old = [(key, vals) for key, vals in ordinary.items() if key[0] == place and key[2] < day]
        by_clan = defaultdict(list)
        for key, vals in old:
            by_clan[key[1]].append((key[3], statistics.median(vals), len(vals), key[2]))
        def enough(name):
            v = by_clan[name]
            return len({r[3] for r in v}) >= 2 and sum(r[2] for r in v) >= 5 and len({r[0] for r in v}) >= 3
        if not enough(clan) or not any(other != clan and enough(other) for other in by_clan):
            continue
        own = by_clan[clan]
        fit_own = line([math.log(r[0]) for r in own], [r[1] for r in own], [1] * len(own))
        xs, ys, weights = [], [], []
        for v in by_clan.values():
            for n, y, m, _ in v:
                xs.append(math.log(n)); ys.append(y); weights.append(m)
        fit_weighted = line(xs, ys, weights)
        fit_equal = line(xs, ys, [1] * len(xs))
        counts = defaultdict(int)
        for key, vals in old:
            counts[key[1]] += len(vals)
        winner = sorted(counts, key=lambda name: (-counts[name], name))[0]
        targets.append((place, day, clan, calls, median_abs(calls, fit_own), median_abs(calls, fit_weighted), median_abs(calls, fit_equal), int(winner == clan)))
    if not targets:
        raise SystemExit("no eligible targets")
    grouped = defaultdict(lambda: defaultdict(list))
    for item in targets:
        grouped[item[1]][item[0]].append(item)
    days = list(sorted(grouped))
    day_gain = {d: statistics.mean(statistics.mean(item[5] - item[4] for item in block) for block in grouped[d].values()) for d in days}
    day_equal = {d: statistics.mean(statistics.mean(item[6] - item[4] for item in block) for block in grouped[d].values()) for d in days}
    score = statistics.mean(day_gain.values())
    even = statistics.mean(day_equal.values())
    generator = random.Random(33033)
    bootstrap = [statistics.mean(day_gain[generator.choice(days)] for _ in days) for _ in range(10000)]
    gal = defaultdict(list)
    for item in targets:
        if item[0] == "GAL": gal[item[1]].append(item[5] - item[4])
    gal_gain = statistics.mean(statistics.mean(v) for v in gal.values())
    majority = statistics.mean(item[7] for item in targets)
    majority_correct = sum(item[7] for item in targets)
    state_hash = hashlib.sha256(repr(random.Random(33033).getstate()).encode("ascii")).hexdigest()
    print(f"catalogue_boundary typed_3_10={audit['typed']} with_type={audit['typed']} long_11_29={audit['long']} missing_type={audit['long']} missing_clan={audit['long_missing_clan']} missing_area={audit['long_missing_area']}")
    print(f"independent rows: target_dates={len(days)} target_cells={len(targets)} target_calls={sum(len(x[3]) for x in targets)}")
    print(f"primary_mae_gain={score:.9f} date_bootstrap95=[{quantile(bootstrap,.025):.9f},{quantile(bootstrap,.975):.9f}]")
    print(f"frequency_balanced_gain={even:.9f} GAL_gain={gal_gain:.9f} majority_earlier_typed_same_area={majority_correct}/{len(targets)} ({majority:.9f})")
    print(f"bootstrap_rng=Python random.Random/MT19937 version=3 seed=33033 initial_state_sha256={state_hash} draw_order=lexicographically_sorted_dates")
    if diagnostic_file:
        print("cell metric agreement:")
        with open(diagnostic_file, encoding="utf-8", newline="") as f:
            recorded = list(csv.DictReader(f))
        keys = {(x["loc"], x["date"], x["clan"]): x for x in recorded}
        agrees = len(keys) == len(targets)
        for p, d, c, _, own, weighted, equal, maj in targets:
            r = keys.get((p, d, c))
            if r is None or any(abs(float(r[k]) - v) > 1e-10 for k, v in (("typed_mae", own), ("freq_rate_mae", weighted), ("balanced_mae", equal))) or int(r["majority"]) != maj:
                agrees = False
        print("all cell metrics agree" if agrees else "DISAGREEMENT")
        if not agrees:
            raise SystemExit(1)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("usage: check.py INPUT.csv [CELL_DIAGNOSTICS.csv]")
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else None)
