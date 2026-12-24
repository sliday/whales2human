"""Exact adversarial bound for missing S02 coda types in T-1479 G4."""
import hashlib
import pathlib
import re
import sys

import numpy as np
import pandas as pd

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
NA_LABELS = {"", "#N/A", "#N/A N/A", "#NA", "-1.#IND", "-1.#QNAN", "-NaN", "-nan", "1.#IND", "1.#QNAN", "N/A", "NA", "NULL", "NaN", "n/a", "nan", "null"}


def g4(labels):
    same = np.asarray(labels[1:] == labels[:-1], dtype=float)
    return float(np.mean(same[-5:]) - np.mean(same[6:-6]))


def exact_expected_down(counts):
    n = len(counts)
    return sum(float(a > b) for a in counts for b in counts) / (n * (n - 1))


def main(path):
    exact_screen = "--exact-screen" in sys.argv
    p = pathlib.Path(path)
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    if digest != SHA:
        raise SystemExit(f"unexpected input SHA-256: {digest}")
    d = pd.read_csv(p, low_memory=False)
    d = d[d.date.astype("string").str.len() == 10].copy()
    d["at"] = pd.to_numeric(d.coda_number.astype("string").str.extract(r"(\d+)$")[0], errors="coerce")
    d = d.dropna(subset=["at"])
    d["day"] = d["loc"].astype(str) + d["date"].astype(str)
    rng = np.random.default_rng(0)
    rows, threshold_ties = [], []
    for day, group in d.sort_values("at", kind="stable").groupby("day", sort=True):
        counts = group.nclicks.to_numpy(dtype=float)
        if len(counts) < 20:
            continue
        observed_down = int(np.sum(np.diff(counts) < 0))
        if exact_screen:
            expected_down = exact_expected_down(counts) * (len(counts) - 1)
        else:
            shuffled = float(np.mean([np.mean(np.diff(rng.permutation(counts)) < 0) for _ in range(100)]))
            expected_down = shuffled * (len(counts) - 1)
        if observed_down == .5 * expected_down:
            threshold_ties.append((day, observed_down, expected_down))
        if observed_down < .5 * expected_down:
            continue
        labels = group.coda_type.to_numpy(dtype=object)
        labels = np.array([None if pd.isna(x) or str(x).strip() in NA_LABELS else str(x) for x in labels], dtype=object)
        ns = group.nclicks.to_numpy(dtype=float)
        rows.append((day, labels, ns))
    expected_dates = 197 if exact_screen else 196
    if len(rows) != expected_dates:
        raise SystemExit(f"selection mismatch: expected {expected_dates} dates, got {len(rows)}")

    total_base = total_lo = total_hi = total_shared = 0.0
    unknown_eq_edges = 0
    chosen_lo = chosen_hi = 0
    for _, labels, ns in rows:
        n = len(labels)
        total_shared += g4(np.array(["__all_missing__" if x is None else x for x in labels], dtype=object))
        same = np.zeros(n - 1, dtype=float)
        low_extra = high_extra = 0.0
        for i in range(n - 1):
            a, b = labels[i], labels[i + 1]
            w = (1 / 5 if i >= n - 6 else 0.0) - (1 / (n - 13) if 6 <= i < n - 7 else 0.0)
            if a is not None and b is not None:
                same[i] = float(a == b)
            elif a is None and b is None and np.isfinite(ns[i]) and ns[i] == ns[i + 1] and ns[i] > 0 and ns[i].is_integer():
                unknown_eq_edges += 1
                low_extra += min(0.0, w)
                high_extra += max(0.0, w)
                chosen_lo += int(w < 0)
                chosen_hi += int(w > 0)
        base = float(np.mean(same[-5:]) - np.mean(same[6:-6]))
        total_base += base
        total_lo += base + low_extra
        total_hi += base + high_extra

    print(f"input_sha256={digest}")
    print(f"order_screen={'exact' if exact_screen else 'seeded_100_permutations_seed_0'}")
    print(f"dates={len(rows)} equal_date_weight=1/{len(rows)}")
    for day, observed, expected in threshold_ties:
        print(f"order_threshold_tie={day} observed_desc={observed} expected_desc={expected:.9f} strict_less_keeps=yes")
    print(f"g4_unique_unknown_baseline={total_base / len(rows):.9f}")
    print(f"g4_all_missing_as_one_legacy_recode={total_shared / len(rows):.9f}")
    print(f"g4_adversarial_lower={total_lo / len(rows):.9f}")
    print(f"g4_adversarial_upper={total_hi / len(rows):.9f}")
    print(f"eligible_unknown_same_count_adjacencies={unknown_eq_edges}")
    print(f"lower_equal_edges_chosen={chosen_lo} upper_equal_edges_chosen={chosen_hi}")
    print("cyclic_turn_expected_g4=0.000000000 (weights sum to zero over a full cycle)")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] != "--exact-screen"):
        raise SystemExit("usage: python -I score.py S02.csv [--exact-screen]")
    main(sys.argv[1])
