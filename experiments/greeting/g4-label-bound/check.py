"""Independent standard-library recount and tiny exhaustive bound validation."""
import csv
import hashlib
import itertools
import math
import pathlib
import re
import sys

import numpy as np

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
NA_LABELS = {"", "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "-NaN", "-nan", "1.#IND", "1.#QNAN", "N/A", "NA", "NULL", "NaN", "n/a", "nan", "null"}


def label(s):
    return None if s is None or s.strip() in NA_LABELS else s


def g4(seq):
    eq = [float(seq[i] == seq[i + 1]) for i in range(len(seq) - 1)]
    return sum(eq[-5:]) / 5 - sum(eq[6:-6]) / len(eq[6:-6])


def distinct_partitions(vals):
    groups = []
    def rec(i):
        if i == len(vals):
            yield tuple(tuple(x) for x in groups)
            return
        v = vals[i]
        for group in groups:
            group.append(v)
            yield from rec(i + 1)
            group.pop()
        groups.append([v])
        yield from rec(i + 1)
        groups.pop()
    yield from rec(0)


def exhaustive_check():
    for n in range(2, 8):
        weights = [1.0 if i % 2 else -0.5 for i in range(n - 1)]
        for counts in itertools.product((2, 3), repeat=n):
            for unknown in itertools.product((False, True), repeat=n):
                by_count = {c: [i for i in range(n) if unknown[i] and counts[i] == c] for c in (2, 3)}
                partitions = [list(distinct_partitions(by_count[c])) for c in (2, 3)]
                best = [math.inf, -math.inf]
                for p2, p3 in itertools.product(*partitions):
                    ids = {}
                    for c, parts in ((2, p2), (3, p3)):
                        for j, group in enumerate(parts):
                            for i in group:
                                ids[i] = f"new-{c}-{j}"
                    seq = [ids[i] if unknown[i] else f"known-{counts[i]}" for i in range(n)]
                    val = sum(weights[i] for i in range(n - 1) if seq[i] == seq[i + 1])
                    best[0], best[1] = min(best[0], val), max(best[1], val)
                fixed = 0.0
                lo_extra = hi_extra = 0.0
                for i, w in enumerate(weights):
                    if unknown[i] and unknown[i + 1] and counts[i] == counts[i + 1]:
                        lo_extra += min(0.0, w)
                        hi_extra += max(0.0, w)
                    elif not unknown[i] and not unknown[i + 1] and counts[i] == counts[i + 1]:
                        fixed += w
                assert abs(best[0] - (fixed + lo_extra)) < 1e-12
                assert abs(best[1] - (fixed + hi_extra)) < 1e-12


def main(path):
    exact_screen = "--exact-screen" in sys.argv
    p = pathlib.Path(path)
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    if digest != SHA:
        raise SystemExit(f"unexpected input SHA-256: {digest}")
    grouped = {}
    with p.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            date = row.get("date", "")
            if len(date) != 10:
                continue
            m = re.search(r"(\d+)$", row.get("coda_number", ""))
            if not m:
                continue
            try:
                count = float(row["nclicks"])
            except (ValueError, TypeError):
                count = math.nan
            at = int(m.group(1))
            grouped.setdefault(str(row.get("loc", "")) + date, []).append((at, row, count))
    rng = np.random.default_rng(0)
    dates = []
    threshold_ties = []
    for day in sorted(grouped):
        entries = sorted(grouped[day], key=lambda x: x[0])
        counts = np.array([x[2] for x in entries], dtype=float)
        if len(counts) < 20:
            continue
        observed_down = int(np.sum(np.diff(counts) < 0))
        if exact_screen:
            expected_down = sum(float(a > b) for a in counts for b in counts) / (len(counts) * (len(counts) - 1)) * (len(counts) - 1)
        else:
            null_down = sum(float(np.mean(np.diff(rng.permutation(counts)) < 0)) for _ in range(100)) / 100
            expected_down = null_down * (len(counts) - 1)
        if observed_down == .5 * expected_down:
            threshold_ties.append((day, observed_down, expected_down))
        if observed_down < .5 * expected_down:
            continue
        dates.append(entries)
    expected_dates = 197 if exact_screen else 196
    if len(dates) != expected_dates:
        raise SystemExit(f"selection mismatch: expected {expected_dates} dates, got {len(dates)}")

    base_sum = lo_sum = hi_sum = shared_sum = 0.0
    eligible_edges = 0
    for entries in dates:
        seq = [label(r.get("coda_type")) for _, r, _ in entries]
        ns = [n for _, _, n in entries]
        n = len(seq)
        eq = [float(seq[i] is not None and seq[i] == seq[i + 1]) for i in range(n - 1)]
        base = sum(eq[-5:]) / 5 - sum(eq[6:-6]) / len(eq[6:-6])
        shared_sum += g4(["__all_missing__" if x is None else x for x in seq])
        lo = hi = base
        for i in range(n - 1):
            if seq[i] is None and seq[i + 1] is None and math.isfinite(ns[i]) and ns[i] == ns[i + 1] and ns[i] > 0 and ns[i].is_integer():
                eligible_edges += 1
                weight = (1 / 5 if i >= n - 6 else 0) - (1 / len(eq[6:-6]) if 6 <= i < n - 7 else 0)
                lo += min(0, weight)
                hi += max(0, weight)
        base_sum += base
        lo_sum += lo
        hi_sum += hi
    exhaustive_check()
    print(f"order_screen={'exact' if exact_screen else 'seeded_100_permutations_seed_0'}")
    print(f"independent_dates={len(dates)}")
    for day, observed, expected in threshold_ties:
        print(f"order_threshold_tie={day} observed_desc={observed} expected_desc={expected:.9f} strict_less_keeps=yes")
    print(f"independent_g4_unique_unknown={base_sum / len(dates):.9f}")
    print(f"independent_g4_all_missing_shared={shared_sum / len(dates):.9f}")
    print(f"independent_lower={lo_sum / len(dates):.9f}")
    print(f"independent_upper={hi_sum / len(dates):.9f}")
    print(f"independent_eligible_edges={eligible_edges}")
    print("tiny_partition_check=passed")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] != "--exact-screen"):
        raise SystemExit("usage: python -I check.py S02.csv [--exact-screen]")
    main(sys.argv[1])
