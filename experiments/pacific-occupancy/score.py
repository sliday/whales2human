#!/usr/bin/env python3
"""Score the frozen S02 Pacific long-coda occupancy plan (Python 3.11+)."""

import csv
import datetime as dt
import hashlib
import random
import sys
from collections import Counter, defaultdict
from math import sqrt

PINNED_SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
PERMUTATIONS = 99_999
EXPECTED = {
    ("PALI", "GAL", "2013"): "2013-02-11 2013-02-12 2013-02-13 2013-02-14 2013-02-15 2013-02-16 2013-02-17 2013-02-18",
    ("PO", "GAL", "1987"): "1987-04-16 1987-04-17 1987-04-18 1987-04-19 1987-04-20 1987-04-28 1987-06-03 1987-06-04 1987-06-17",
    ("REG", "GAL", "1985"): "1985-02-23 1985-02-24 1985-03-08 1985-03-09 1985-03-10 1985-03-21 1985-03-23 1985-03-24 1985-03-29 1985-03-30 1985-03-31 1985-04-12 1985-04-14 1985-04-17",
    ("REG", "GAL", "1987"): "1987-01-06 1987-01-07 1987-01-09 1987-01-23 1987-01-24 1987-02-07 1987-02-11 1987-02-13 1987-03-22 1987-05-02 1987-05-12 1987-05-13",
    ("REG", "GAL", "1989"): "1989-04-27 1989-04-29 1989-04-30 1989-05-01 1989-05-02 1989-05-04 1989-05-05",
    ("REG", "GAL", "1995"): "1995-04-27 1995-04-28 1995-05-28 1995-05-30 1995-06-01 1995-06-02",
    ("RI", "JPN_Ku", "2007"): "2007-04-29 2007-05-04 2007-05-07 2007-05-21 2007-05-24 2007-05-26",
    ("SH", "GAL", "2014"): "2014-01-19 2014-05-08 2014-05-11 2014-05-12 2014-05-14 2014-05-15 2014-05-16 2014-05-17 2014-05-18",
    ("SH", "JPN_Og", "2008"): "2008-09-20 2008-09-21 2008-09-22 2008-09-23 2008-09-25",
    ("SH", "NZL_S", "2010"): "2010-02-02 2010-02-04 2010-09-11 2010-09-12 2010-09-16",
    ("SI", "GAL", "1999"): "1999-03-10 1999-03-13 1999-03-14 1999-03-15 1999-03-16 1999-03-18 1999-03-19 1999-03-20 1999-03-28 1999-04-06",
}


def wilson(k, n):
    z = 1.959963984540054
    phat = k / n
    den = 1 + z * z / n
    mid = (phat + z * z / (2 * n)) / den
    half = z * sqrt(phat * (1 - phat) / n + z * z / (4 * n * n)) / den
    return max(0.0, mid - half), min(1.0, mid + half)


def load(path):
    raw = open(path, "rb").read()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != PINNED_SHA256:
        raise SystemExit(f"source SHA mismatch: {digest}")
    lines = raw.decode("utf-8-sig").splitlines()
    source = list(csv.DictReader(lines))
    exclusions = Counter()
    eligible = []
    for row in source:
        try:
            date = dt.date.fromisoformat(row["date"])
            if len(row["date"]) != 10 or date.isoformat() != row["date"]:
                raise ValueError
        except (ValueError, TypeError):
            exclusions["invalid_or_partial_date"] += 1
            continue
        try:
            clicks = int(row["nclicks"])
        except (ValueError, TypeError):
            exclusions["noninteger_click_count"] += 1
            continue
        if row["year"] != f"{date.year:04d}":
            exclusions["date_year_mismatch"] += 1
            continue
        if not row["clan_name"] or row["clan_name"] == "#N/A":
            exclusions["unassigned_clan"] += 1
            continue
        if not row["loc"]:
            exclusions["missing_locality"] += 1
            continue
        eligible.append((row["clan_name"], row["loc"], row["year"], date.isoformat(), clicks >= 11))

    all_strata_dates = defaultdict(set)
    for clan, loc, year, date, _ in eligible:
        all_strata_dates[(clan, loc, year)].add(date)
    active = {key for key, dates in all_strata_dates.items() if len(dates) >= 5}
    pre_gate_rows = len(eligible)
    pre_gate_strata = len(all_strata_dates)
    data = [r for r in eligible if r[:3] in active]
    roster = defaultdict(set)
    for clan, loc, year, date, _ in data:
        roster[(clan, loc, year)].add(date)
    actual = {key: " ".join(sorted(dates)) for key, dates in roster.items()}
    if actual != EXPECTED:
        raise SystemExit("eligible strata/date roster differs from the frozen plan")
    if len(data) == 0 or all(r[4] for r in data) or not any(r[4] for r in data):
        raise SystemExit("eligible sample has zero or all long calls; frozen test is uninformative")
    return source, exclusions, data, pre_gate_rows, pre_gate_strata


def describe(data):
    keys = sorted({r[:3] for r in data})
    k_index = {key: i for i, key in enumerate(keys)}
    date_keys = sorted({(r[:3], r[3]) for r in data})
    d_index = {key: i for i, key in enumerate(date_keys)}
    n_s = [0] * len(keys)
    k_s = [0] * len(keys)
    row_stratum = []
    row_dates_by_stratum = [[] for _ in keys]
    n_sd = [0] * len(date_keys)
    x_sd = [0] * len(date_keys)
    date_to_stratum = [k_index[key] for key, _ in date_keys]
    for row in data:
        key = row[:3]
        si = k_index[key]
        di = d_index[(key, row[3])]
        long = row[4]
        n_s[si] += 1
        k_s[si] += int(long)
        row_stratum.append(si)
        row_dates_by_stratum[si].append(di)
        n_sd[di] += 1
        x_sd[di] += int(long)
    return keys, date_keys, n_s, k_s, row_stratum, row_dates_by_stratum, n_sd, x_sd, date_to_stratum


def mixture_stat(n_s, k_s):
    total_n = sum(n_s)
    p = sum(k_s) / total_n
    return sum(n * (k / n - p) ** 2 for n, k in zip(n_s, k_s))


def date_stat(n_s, k_s, n_by_date, x_by_date, date_strata):
    total = 0.0
    for n, k, sizes, counts in zip(n_s, k_s, n_by_date, x_by_date):
        p = k / n
        if p == 0 or p == 1:
            continue
        for nd, xd in zip(sizes, counts):
            variance = nd * p * (1 - p) * (n - nd) / (n - 1)
            if variance > 0:
                total += (xd - nd * p) ** 2 / variance
    return total


def date_arrays(n_s, date_keys, n_sd, date_to_stratum):
    grouped = [[] for _ in n_s]
    for size, si in zip(n_sd, date_to_stratum):
        grouped[si].append(size)
    return grouped


def randomization(n_s, k_s, row_stratum, row_dates_by_stratum, date_group_sizes, date_group_counts, observed_mix, observed_date, seed):
    mix_rng = random.Random(seed)
    date_rng = random.Random(seed + 1)
    mix_ge = date_ge = 0
    total_n = sum(n_s)
    total_k = sum(k_s)
    local_date_position = []
    for row_dates in row_dates_by_stratum:
        local_date_position.append({di: j for j, di in enumerate(sorted(set(row_dates)))})
    for _ in range(PERMUTATIONS):
        perm_k = [0] * len(n_s)
        for i in mix_rng.sample(range(total_n), total_k):
            perm_k[row_stratum[i]] += 1
        if mixture_stat(n_s, perm_k) >= observed_mix - 1e-14:
            mix_ge += 1

        perm_x = [[0] * len(sizes) for sizes in date_group_sizes]
        for si, (n, k, row_dates) in enumerate(zip(n_s, k_s, row_dates_by_stratum)):
            if k == 0 or k == n:
                continue
            for pos in date_rng.sample(range(n), k):
                perm_x[si][local_date_position[si][row_dates[pos]]] += 1
        if date_stat(n_s, k_s, date_group_sizes, perm_x, None) >= observed_date - 1e-14:
            date_ge += 1
    return mix_ge, date_ge


def arrays_for(data):
    keys, date_keys, n_s, k_s, row_stratum, row_dates, n_sd, x_sd, date_strata = describe(data)
    sizes = date_arrays(n_s, date_keys, n_sd, date_strata)
    counts = date_arrays(n_s, date_keys, x_sd, date_strata)
    return keys, date_keys, n_s, k_s, row_stratum, row_dates, sizes, counts


def main(path, details=False):
    source, exclusions, data, pre_gate_rows, pre_gate_strata = load(path)
    keys, date_keys, n_s, k_s, row_stratum, row_dates, sizes, counts = arrays_for(data)
    observed_mix = mixture_stat(n_s, k_s)
    observed_date = date_stat(n_s, k_s, sizes, counts, None)
    mix_ge, date_ge = randomization(n_s, k_s, row_stratum, row_dates, sizes, counts, observed_mix, observed_date, 4412026)
    n_mc = PERMUTATIONS
    mix_p = (mix_ge + 1) / (n_mc + 1)
    date_p = (date_ge + 1) / (n_mc + 1)
    print(f"source_sha256={PINNED_SHA256}")
    print(f"input_rows={len(source)} exclusions_before_stratum_gate={dict(sorted(exclusions.items()))}")
    print(f"pre_gate_rows={pre_gate_rows} pre_gate_strata={pre_gate_strata} excluded_by_stratum_gate={pre_gate_rows-len(data)}")
    print(f"included_rows={len(data)} strata={len(keys)} dates={len(date_keys)} long={sum(k_s)} share={sum(k_s)/len(data):.8f}")
    print(f"mixture_T={observed_mix:.12g} exceedances={mix_ge}/{n_mc} p={mix_p:.8f} wilson95={wilson(mix_ge,n_mc)}")
    print(f"date_T={observed_date:.12g} exceedances={date_ge}/{n_mc} p={date_p:.8f} wilson95={wilson(date_ge,n_mc)}")
    print("stratum clan locality year N long rate")
    for key, n, k in zip(keys, n_s, k_s):
        print("STRATUM", *key, n, k, f"{k/n:.8f}")
    if details:
        print("date clan locality year date N long")
        for (key, date), n, k in zip(date_keys, [v for group in sizes for v in group], [v for group in counts for v in group]):
            print("DATE", *key, date, n, k)
    print("leave_one_stratum_out: omitted clan locality year; mixture_T; date_T; mixture p; date p")
    for omitted, omit_key in enumerate(keys):
        subset = [r for r in data if r[:3] != omit_key]
        loo_keys, loo_dates, loo_n, loo_k, loo_row_s, loo_row_dates, loo_sizes, loo_counts = arrays_for(subset)
        loo_mix = mixture_stat(loo_n, loo_k)
        loo_date = date_stat(loo_n, loo_k, loo_sizes, loo_counts, None)
        lg, ld = randomization(loo_n, loo_k, loo_row_s, loo_row_dates, loo_sizes, loo_counts, loo_mix, loo_date, 4413026 + omitted * 100)
        print("LOO", *omit_key, f"{loo_mix:.12g}", f"{loo_date:.12g}", f"{(lg+1)/(PERMUTATIONS+1):.8f}", f"{(ld+1)/(PERMUTATIONS+1):.8f}")


if __name__ == "__main__":
    args = sys.argv[1:]
    details = args[:1] == ["--details"]
    if details:
        args = args[1:]
    if len(args) != 1:
        raise SystemExit("usage: python3 -I experiments/pacific-occupancy/score.py [--details] DATA/pacific_coda_data.csv")
    main(args[0], details=details)
