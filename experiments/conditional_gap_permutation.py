"""Conditional gap-order null for T-1843's within-uneven-coda position slope."""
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

PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
BOOT_SEED = 2026
BOOT_N = 999
PERM_SEED = 8201843
PERM_N = 4999
MIN_GROUP_N = 8
MIN_GAP_S = 0.015
DUP_TOL_S = 0.002
EVEN_RATIO = 1.3
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def number(s: str | None) -> float | None:
    try:
        x = float((s or "").strip())
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def load(path: Path) -> tuple[list[dict], dict[str, int]]:
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise SystemExit("S02 SHA-256 mismatch")
    stats: dict[str, int] = defaultdict(int)
    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    raw: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            stats["rows"] += 1
            date = (row.get("date") or "").strip()
            clan = (row.get("clan_name") or "").strip()
            typ = (row.get("coda_type") or "").strip()
            nc0 = number(row.get("nclicks"))
            if not DATE_RE.fullmatch(date) or not clan or clan == "#N/A" or not typ or typ == "#N/A":
                stats["bad_metadata"] += 1
                continue
            if nc0 is None or not nc0.is_integer() or not 5 <= int(nc0) <= 10:
                stats["bad_count"] += 1
                continue
            nc = int(nc0)
            gaps = [number(row.get(f"ICI{k}")) for k in range(1, nc)]
            if any(x is None or x < MIN_GAP_S for x in gaps):
                stats["bad_gaps"] += 1
                continue
            vals = [float(x) for x in gaps]
            dkey = (date, clan, nc)
            if any(max(abs(a - b) for a, b in zip(vals, old)) <= DUP_TOL_S for old in seen[dkey]):
                stats["duplicates"] += 1
                continue
            seen[dkey].append(vals)
            raw[(date, clan, typ, nc)].append(vals)
            stats["valid_calls"] += 1
    groups: list[dict] = []
    for (date, clan, typ, nc), calls in sorted(raw.items()):
        if len(calls) >= MIN_GROUP_N:
            groups.append({"date": date, "clan": clan, "type": typ, "nc": nc, "calls": calls})
            stats["groups"] += 1
            stats["calls"] += len(calls)
        else:
            stats["small_group_calls"] += len(calls)
    return groups, dict(stats)


def group_features(g: dict) -> tuple[float, list[float], list[float]]:
    calls = g["calls"]
    n, m = len(calls), len(calls[0])
    sums = [sum(c[k] for c in calls) for k in range(m)]
    means = [v / n for v in sums]
    rms2 = [0.0] * m
    scale_df = m / (m - 1)
    for c in calls:
        loo = [(sums[k] - c[k]) / (n - 1) for k in range(m)]
        den = sum(loo)
        if den <= 0:
            return math.nan, means, [math.nan] * m
        factor = sum(c) / den
        for k in range(m):
            r = c[k] - factor * loo[k]
            rms2[k] += scale_df * r * r
    return max(means) / min(means), means, [math.sqrt(v / n) for v in rms2]


def slope(groups: list[dict], summaries=None, diag: bool = False):
    points = []
    date_num: dict[str, float] = defaultdict(float)
    group_counts: list[tuple[str, int]] = []
    for gi, g in enumerate(groups):
        ratio, means, rms = group_features(g) if summaries is None else summaries[gi]
        if not ratio >= EVEN_RATIO:
            continue
        group_counts.append((g["date"], len(g["calls"])))
        for x0, y0 in zip(means, rms):
            if x0 <= 0 or y0 <= 0 or not math.isfinite(y0):
                continue
            points.append((math.log(x0), math.log(y0), len(g["calls"]), gi, g["date"]))
    if len({p[4] for p in points}) < 5:
        return (math.nan, [], group_counts) if diag else math.nan
    wsum: dict[int, float] = defaultdict(float)
    xsum: dict[int, float] = defaultdict(float)
    ysum: dict[int, float] = defaultdict(float)
    for x, y, w, gi, _ in points:
        wsum[gi] += w
        xsum[gi] += w * x
        ysum[gi] += w * y
    num = den = 0.0
    for x, y, w, gi, date in points:
        dx = x - xsum[gi] / wsum[gi]
        dy = y - ysum[gi] / wsum[gi]
        a, b = w * dx * dy, w * dx * dx
        num += a
        den += b
        date_num[date] += a
    beta = num / den if den > 1e-12 else math.nan
    if not diag:
        return beta
    contrib = {d: date_num[d] for d in sorted(date_num)}
    return beta, contrib, group_counts


def date_boot(groups: list[dict]) -> tuple[float, float, list[tuple[str, float]]]:
    by_date: dict[str, list[dict]] = defaultdict(list)
    for g in groups:
        by_date[g["date"]].append(g)
    dates = sorted(by_date)
    rng = random.Random(BOOT_SEED)
    vals = []
    for _ in range(BOOT_N):
        sample = []
        for _k in dates:
            sample.extend(by_date[dates[rng.randrange(len(dates))]])
        b = slope(sample)
        if math.isfinite(b):
            vals.append(b)
    vals.sort()
    loo = [(d, slope([g for g in groups if g["date"] != d])) for d in dates]
    return vals[int(.025 * len(vals))], vals[int(.975 * len(vals))], loo


def permuted(groups: list[dict], rng: random.Random) -> list[dict]:
    out = []
    for g in groups:
        calls = []
        for row in g["calls"]:
            c = row.copy()
            rng.shuffle(c)
            if sorted(c) != sorted(row):
                raise AssertionError("gap permutation changed a coda's gap multiset")
            calls.append(c)
        out.append({**g, "calls": calls})
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("s02_csv", type=Path)
    ap.add_argument("--observed-only", action="store_true", help="reproduce original denominator and point estimate")
    a = ap.parse_args()
    groups, counts = load(a.s02_csv)
    original_features = [group_features(g) for g in groups]
    obs, date_num, _ = slope(groups, original_features, diag=True)
    uneven = [g for g, ft in zip(groups, original_features) if ft[0] >= EVEN_RATIO]
    dates = sorted({g["date"] for g in uneven})
    if (len(dates), len(uneven), sum(len(g["calls"]) for g in uneven)) != (82, 221, 4227) or abs(obs - 0.527) >= 0.002:
        raise SystemExit(f"T-1843 identity-order mismatch: {len(dates)} dates, {len(uneven)} groups, {sum(len(g['calls']) for g in uneven)} calls, beta={obs!r}")
    if a.observed_only:
        print(json.dumps({"counts": counts, "observed_dates": len(dates), "observed_groups": len(uneven), "observed_calls": sum(len(g["calls"]) for g in uneven), "beta": obs}, sort_keys=True))
        return
    lo, hi, loo = date_boot(uneven)
    # The date-weighted covariance numerator is the sum of these group-FE contributions.
    largest_date = max(date_num, key=lambda d: abs(date_num[d]))
    sum_abs_date_num = sum(abs(v) for v in date_num.values())
    rng = random.Random(PERM_SEED)
    null = []
    null_ng = []
    null_nc = []
    abstain = 0
    for _ in range(PERM_N):
        pgs = permuted(groups, rng)
        features = [group_features(g) for g in pgs]
        indices = [i for i, ft in enumerate(features) if ft[0] >= EVEN_RATIO]
        selected = [pgs[i] for i in indices]
        selected_features = [features[i] for i in indices]
        ng = len(selected)
        nc = sum(len(g["calls"]) for g in selected)
        null_ng.append(ng)
        null_nc.append(nc)
        b = slope(selected, selected_features)
        if math.isfinite(b):
            null.append(b)
        else:
            abstain += 1
    if null:
        tail = (1 + sum(x >= obs for x in null)) / (1 + len(null))
        sn = sorted(null)
        null_med = statistics.median(sn)
        null_q95 = sn[int(.95 * len(sn))]
    else:
        tail = null_med = null_q95 = math.nan
    loo_values = [v for _, v in loo]
    result = {
        "input_sha256": PIN,
        "counts": counts,
        "observed": {"dates": len(dates), "groups": len(uneven), "calls": sum(len(g["calls"]) for g in uneven), "beta": obs, "date_bootstrap_999_seed2026_ci95": [lo, hi], "loo_date_beta_minmax": [min(loo_values), max(loo_values)], "date_beta_without_each": {d: v for d, v in loo}, "date_covariance_numerator": dict(date_num), "largest_abs_date_covariance": {"date": largest_date, "share_of_absolute": abs(date_num[largest_date]) / sum_abs_date_num}},
        "permutation": {"draws": PERM_N, "seed": PERM_SEED, "finite": len(null), "abstentions": abstain, "group_denominator_min_median_max": [min(null_ng), statistics.median(null_ng), max(null_ng)], "call_denominator_min_median_max": [min(null_nc), statistics.median(null_nc), max(null_nc)], "null_beta_median": null_med, "null_beta_q95": null_q95, "positive_tail_p": tail},
    }
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
