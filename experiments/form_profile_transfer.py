#!/usr/bin/env python3
"""Prequential S02 coda-form profile comparison; see paired plan."""
import argparse
import collections
import datetime as dt
import hashlib
import json
import math
import random
import sys

EXPECTED_SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MIN_TARGET = 20
MIN_DONOR = 50
CAP_DONOR = 200
DRAWS = 200
ALPHA = 0.5
SEED_DONORS = 20261223
SEED_BOOT = 20261224
BOOT_DRAWS = 10000


def parse(path):
    import csv
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"S02 SHA mismatch: {digest}")
    rows = []
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            try:
                date = dt.date.fromisoformat(row["date"].strip())
                nclicks = int(row["nclicks"])
            except (ValueError, AttributeError):
                continue
            area, clan, form = (row[k].strip() for k in ("loc", "clan_name", "coda_type"))
            if date.year != int(row["year"]):
                continue
            if not area or not clan or not form or clan == "#N/A" or form == "#N/A" or not 3 <= nclicks <= 10:
                continue
            key = (date, row["grpvar"].strip(), row["coda_number"].strip())
            if key in seen:
                continue
            seen.add(key)
            rows.append((date, area, clan, form))
    return rows


def percentile_linear(values, q):
    xs = sorted(values)
    pos = (len(xs) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(xs) - 1)
    w = pos - lo
    return xs[lo] * (1 - w) + xs[hi] * w


def run(path):
    rows = parse(path)
    vocabulary = sorted({r[3] for r in rows})
    k = len(vocabulary)
    cells = collections.defaultdict(list)
    by_date = collections.defaultdict(list)
    for row in rows:
        date, area, clan, form = row
        cells[(date, area, clan)].append(form)
        by_date[date].append(row)
    ordered = rows  # input row order, as fixed in the plan
    eligible = []
    for (date, area, clan), target_forms in sorted(cells.items()):
        if len(target_forms) < MIN_TARGET:
            continue
        pool_a = [r[3] for r in ordered if r[0] < date and r[1] == area and r[2] != clan]
        pool_c = [r[3] for r in ordered if r[0] < date and r[2] == clan and r[1] != area]
        if len(pool_a) < MIN_DONOR or len(pool_c) < MIN_DONOR:
            continue
        eligible.append((date, area, clan, target_forms, pool_a, pool_c))
    rng = random.Random(SEED_DONORS)
    delta_by_date = collections.defaultdict(list)
    form_weight_by_date = collections.defaultdict(lambda: collections.defaultdict(list))
    form_contrib_by_date = collections.defaultdict(lambda: collections.defaultdict(list))
    cells_out = []
    for date, area, clan, target_forms, pool_a, pool_c in eligible:
        m = min(CAP_DONOR, len(pool_a), len(pool_c))
        loss_a = loss_c = 0.0
        target_counts = collections.Counter(target_forms)
        form_delta_sum = collections.Counter()
        for _ in range(DRAWS):
            sample_a = rng.sample(pool_a, m)
            sample_c = rng.sample(pool_c, m)
            ca, cc = collections.Counter(sample_a), collections.Counter(sample_c)
            loss_a += sum(-math.log((ca[t] + ALPHA) / (m + ALPHA * k)) for t in target_forms) / len(target_forms)
            loss_c += sum(-math.log((cc[t] + ALPHA) / (m + ALPHA * k)) for t in target_forms) / len(target_forms)
            for form in target_counts:
                form_delta_sum[form] += -math.log((ca[form] + ALPHA) / (m + ALPHA * k)) + math.log((cc[form] + ALPHA) / (m + ALPHA * k))
        loss_a /= DRAWS
        loss_c /= DRAWS
        delta = loss_a - loss_c
        delta_by_date[date].append(delta)
        cell_form_contrib = {}
        cell_form_weight = {}
        for form, count in target_counts.items():
            weight = count / len(target_forms)
            conditional_delta = form_delta_sum[form] / DRAWS
            contribution = weight * conditional_delta
            cell_form_weight[form] = weight
            cell_form_contrib[form] = contribution
            form_weight_by_date[date][form].append(weight)
            form_contrib_by_date[date][form].append(contribution)
        reconstructed_cell_delta = sum(cell_form_contrib.values())
        if not math.isclose(reconstructed_cell_delta, delta, rel_tol=1e-12, abs_tol=1e-12):
            raise AssertionError(f"form contributions do not reconstruct cell delta: {date} {area} {clan}")
        cells_out.append({"date": date.isoformat(), "area": area, "clan": clan,
                          "n_target": len(target_forms), "n_area_donor": len(pool_a),
                          "n_clan_donor": len(pool_c), "m": m,
                          "loss_area_other_clan": loss_a,
                          "loss_same_clan_other_area": loss_c, "delta": delta,
                          "form_weights": cell_form_weight,
                          "form_conditional_deltas": {f: form_delta_sum[f] / DRAWS for f in target_counts}})
    dates = sorted(delta_by_date)
    per_date = {d: sum(delta_by_date[d]) / len(delta_by_date[d]) for d in dates}
    observed = sum(per_date.values()) / len(dates) if dates else float("nan")
    brng = random.Random(SEED_BOOT)
    boot = [sum(per_date[brng.choice(dates)] for _ in dates) / len(dates) for _ in range(BOOT_DRAWS)] if dates else []
    form_summary = {}
    for form in vocabulary:
        weight = sum(sum(form_weight_by_date[d].get(form, [])) / len(delta_by_date[d]) for d in dates) / len(dates) if dates else 0.0
        contribution = sum(sum(form_contrib_by_date[d].get(form, [])) / len(delta_by_date[d]) for d in dates) / len(dates) if dates else 0.0
        form_summary[form] = {"weight": weight,
                              "conditional_delta": contribution / weight if weight else None,
                              "contribution": contribution}
    reconstructed = sum(v["contribution"] for v in form_summary.values())
    total_form_weight = sum(v["weight"] for v in form_summary.values())
    if not math.isclose(total_form_weight, 1.0, rel_tol=1e-12, abs_tol=1e-12):
        raise AssertionError(f"form weights sum to {total_form_weight}, expected 1")
    if not math.isclose(reconstructed, observed, rel_tol=1e-12, abs_tol=1e-12):
        raise AssertionError(f"form summary {reconstructed} does not reconstruct primary delta {observed}")
    result = {"input_sha256": EXPECTED_SHA256, "retained_rows": len(rows), "types": k,
              "eligible_cells": len(eligible), "eligible_dates": len(dates),
              "eligible_areas": len({x[1] for x in eligible}), "mean_delta": observed,
              "bootstrap_95_linear": [percentile_linear(boot, .025), percentile_linear(boot, .975)] if boot else None,
              "min_omit_date_delta": min((sum(v for d, v in per_date.items() if d != omit)/(len(dates)-1) for omit in dates), default=None),
              "max_omit_date_delta": max((sum(v for d, v in per_date.items() if d != omit)/(len(dates)-1) for omit in dates), default=None),
              "positive_dates": sum(v > 0 for v in per_date.values()), "negative_dates": sum(v < 0 for v in per_date.values()),
              "per_date": {d.isoformat(): per_date[d] for d in dates}, "cells": cells_out,
              "form_summary": form_summary, "form_weight_sum": total_form_weight,
              "form_reconstruction": reconstructed}
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=__import__("pathlib").Path)
    args = parser.parse_args()
    run(args.input)

if __name__ == "__main__":
    main()
