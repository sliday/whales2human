"""Independent stdlib recount of T-1843 conditional gap-order permutation."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
import statistics
from collections import defaultdict
from pathlib import Path

EXPECTED = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
RE_DATE = re.compile(r"\d{4}-\d{2}-\d{2}\Z")
N_PERM = 4999
PERM_SEED = 8201843


def val(x):
    try:
        y = float((x or "").strip())
    except ValueError:
        return None
    return y if math.isfinite(y) else None


def parse(source):
    assert hashlib.sha256(source.read_bytes()).hexdigest() == EXPECTED
    known = defaultdict(list)
    blocks = defaultdict(list)
    with source.open("r", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            day = (r.get("date") or "").strip()
            family = (r.get("clan_name") or "").strip()
            form = (r.get("coda_type") or "").strip()
            n0 = val(r.get("nclicks"))
            if not RE_DATE.fullmatch(day) or family in ("", "#N/A") or form in ("", "#N/A") or n0 is None or n0 % 1:
                continue
            n = int(n0)
            if n not in range(5, 11):
                continue
            seq = [val(r.get("ICI" + str(j))) for j in range(1, n)]
            if any(v is None or v < .015 for v in seq):
                continue
            key = (day, family, n)
            if any(max(abs(v - z) for v, z in zip(seq, old)) <= .002 for old in known[key]):
                continue
            known[key].append(seq)
            blocks[(day, family, form, n)].append(seq)
    out = []
    for key in sorted(blocks):
        rows = blocks[key]
        if len(rows) >= 8:
            out.append((key[0], key[1], key[2], key[3], rows))
    return out


def summarize(rows):
    n, m = len(rows), len(rows[0])
    totals = [sum(row[j] for row in rows) for j in range(m)]
    means = [v / n for v in totals]
    sumsq = [0.0] * m
    adj = m / (m - 1)
    for row in rows:
        center = sum(row)
        loo = [(totals[j] - row[j]) / (n - 1) for j in range(m)]
        denom = sum(loo)
        correction = center / denom
        for j in range(m):
            error = row[j] - correction * loo[j]
            sumsq[j] += adj * error * error
    spread = [math.sqrt(s / n) for s in sumsq]
    return max(means) / min(means), means, spread


def estimate(bunch, features=None):
    by_group = defaultdict(list)
    for idx, item in enumerate(bunch):
        ratio, means, spread = summarize(item[4]) if features is None else features[idx]
        if ratio < 1.3:
            continue
        for x, y in zip(means, spread):
            if x > 0 and y > 0 and math.isfinite(y):
                by_group[idx].append((math.log(x), math.log(y), len(item[4])))
    if len({bunch[i][0] for i in by_group}) < 5:
        return math.nan
    numerator = denominator = 0.0
    for values in by_group.values():
        wt = sum(w for _, _, w in values)
        mx = sum(w*x for x, _, w in values) / wt
        my = sum(w*y for _, y, w in values) / wt
        numerator += sum(w*(x-mx)*(y-my) for x, y, w in values)
        denominator += sum(w*(x-mx)**2 for x, _, w in values)
    return numerator / denominator if denominator > 1e-12 else math.nan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("s02_csv", type=Path)
    args = ap.parse_args()
    groups = parse(args.s02_csv)
    observed_groups = [g for g in groups if summarize(g[4])[0] >= 1.3]
    dcount = len({g[0] for g in observed_groups})
    calls = sum(len(g[4]) for g in observed_groups)
    observed = estimate(groups)
    assert (dcount, len(observed_groups), calls) == (82, 221, 4227)
    assert abs(observed - 0.527) < 0.002, observed

    dates = sorted({g[0] for g in observed_groups})
    by_day = defaultdict(list)
    for g in observed_groups:
        by_day[g[0]].append(g)
    boot_rng = random.Random(2026)
    boots = []
    for _ in range(999):
        sample = []
        for _j in dates:
            sample.extend(by_day[dates[boot_rng.randrange(len(dates))]])
        b = estimate(sample)
        if math.isfinite(b):
            boots.append(b)
    boots.sort()
    ci = [boots[int(.025 * len(boots))], boots[int(.975 * len(boots))]]

    rng = random.Random(PERM_SEED)
    null = []
    ng, nc = [], []
    for _ in range(N_PERM):
        shuffled = []
        for day, clan, form, n, rows in groups:
            sw = []
            for row in rows:
                new = row[:]
                rng.shuffle(new)
                assert sorted(new) == sorted(row)
                sw.append(new)
            shuffled.append((day, clan, form, n, sw))
        features = [summarize(g[4]) for g in shuffled]
        kept = [i for i, feature in enumerate(features) if feature[0] >= 1.3]
        selected = [shuffled[i] for i in kept]
        selected_features = [features[i] for i in kept]
        ng.append(len(selected))
        nc.append(sum(len(g[4]) for g in selected))
        b = estimate(selected, selected_features)
        if math.isfinite(b):
            null.append(b)
    assert len(null) >= 4000
    null.sort()
    p = (1 + sum(v >= observed for v in null)) / (1 + len(null))
    result = {"observed": {"dates": dcount, "groups": len(observed_groups), "calls": calls, "beta": observed, "bootstrap_ci95": ci}, "permutation": {"draws": N_PERM, "finite": len(null), "abstentions": N_PERM-len(null), "group_denominator_min_median_max": [min(ng), statistics.median(ng), max(ng)], "call_denominator_min_median_max": [min(nc), statistics.median(nc), max(nc)], "null_beta_median": statistics.median(null), "null_beta_q95": null[int(.95*len(null))], "positive_tail_p": p}}
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
