#!/usr/bin/env python3
"""Score the frozen typed-to-long tempo transfer rule; see plan.md."""
import csv
import hashlib
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date


NA = {"", "#N/A", "NA", "NaN", "nan"}
INPUT_SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def load(path):
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != INPUT_SHA256:
            raise SystemExit("input SHA-256 does not match S02 Pacific v2")
    rows = []
    audit = Counter()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            try:
                n = int(row["nclicks"])
                coda_type = row["coda_type"].strip()
                clan_value = row["clan_name"].strip()
                loc_value = row["loc"].strip()
                if 3 <= n <= 10:
                    audit["typed_clicks"] += 1
                    if coda_type in NA:
                        raise SystemExit("S02 boundary check failed: a 3–10-click call lacks coda_type")
                    audit["typed_missing_type"] += int(coda_type in NA)
                if 11 <= n <= 29:
                    audit["long_clicks"] += 1
                    if coda_type not in NA:
                        raise SystemExit("S02 boundary check failed: an 11–29-click call has coda_type")
                    audit["long_missing_clan"] += int(clan_value in NA)
                    audit["long_missing_loc"] += int(loc_value in NA)
                d = date.fromisoformat(row["date"])
                if d.isoformat() != row["date"] or int(row["year"]) != d.year:
                    continue
                gaps = [float(row[f"ICI{i}"]) for i in range(1, n)]
                if not all(math.isfinite(v) and v > 0 for v in gaps):
                    continue
                speed = math.log(math.fsum(gaps) / len(gaps))
            except (ValueError, KeyError, TypeError, ZeroDivisionError):
                continue
            clan, loc = clan_value, loc_value
            if clan in NA or loc in NA:
                continue
            if 3 <= n <= 10 and coda_type not in NA:
                kind = "typed"
            elif 11 <= n <= 29 and coda_type in NA:
                kind = "long"
            else:
                continue
            rows.append((loc, clan, d.isoformat(), n, speed, kind))
    return rows, audit


def fit(points, weights):
    sw = math.fsum(weights)
    mx = math.fsum(w * x for (x, y), w in zip(points, weights)) / sw
    my = math.fsum(w * y for (x, y), w in zip(points, weights)) / sw
    den = math.fsum(w * (x - mx) ** 2 for (x, y), w in zip(points, weights))
    if den == 0:
        raise ValueError("nonvarying click count in a fitted line")
    b = math.fsum(w * (x - mx) * (y - my) for (x, y), w in zip(points, weights)) / den
    return my - b * mx, b


def pred(line, n):
    return line[0] + line[1] * math.log(n)


def pct(v, q):
    v = sorted(v)
    x = (len(v) - 1) * q
    lo = int(x)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (x - lo)


def main(path, details_path=None):
    rows, audit = load(path)
    typed = defaultdict(list)
    longs = defaultdict(list)
    for loc, clan, d, n, y, kind in rows:
        if kind == "typed":
            typed[(loc, clan, d, n)].append(y)
        else:
            longs[(loc, d, clan)].append((n, y))
    cells = []
    excluded = Counter()
    for (loc, d, clan), targets in sorted(longs.items()):
        prior = {k: vs for k, vs in typed.items() if k[0] == loc and k[2] < d}
        history = defaultdict(list)
        for (_, c, pd, n), ys in prior.items():
            history[c].append((n, statistics.median(ys), len(ys), pd))
        def supported(c):
            xs = history[c]
            return len({z[3] for z in xs}) >= 2 and sum(z[2] for z in xs) >= 5 and len({z[0] for z in xs}) >= 3
        if not supported(clan) or not any(c != clan and supported(c) for c in history):
            excluded[(loc, clan)] += 1
            continue
        points = [(math.log(n), y) for n, y, _, _ in history[clan]]
        clan_line = fit(points, [1.0] * len(points))
        allpoints = [(math.log(n), y) for c in history for n, y, _, _ in history[c]]
        callweights = [count for c in history for n, y, count, _ in history[c]]
        flat_line = fit(allpoints, callweights)
        equal_line = fit(allpoints, [1.0] * len(allpoints))
        yobs = [y for _, y in targets]
        def mae(line):
            return statistics.median(abs(y - pred(line, n)) for n, y in targets)
        prior_counts = Counter()
        for (_, c, _, _), ys in prior.items():
            prior_counts[c] += len(ys)
        majority = sorted(prior_counts, key=lambda c: (-prior_counts[c], c))[0]
        cells.append({"loc": loc, "date": d, "clan": clan, "calls": len(targets),
                      "typed_mae": mae(clan_line), "freq_rate_mae": mae(flat_line),
                      "balanced_mae": mae(equal_line), "majority": int(majority == clan)})
    if not cells:
        raise SystemExit("No target cells met frozen prior-support rules")
    bydate = defaultdict(lambda: defaultdict(list))
    for c in cells:
        bydate[c["date"]][c["loc"]].append(c)
    dates = sorted(bydate)
    delta = {d: statistics.mean(statistics.mean(c["freq_rate_mae"] - c["typed_mae"] for c in cs) for cs in bydate[d].values()) for d in dates}
    delta_bal = {d: statistics.mean(statistics.mean(c["balanced_mae"] - c["typed_mae"] for c in cs) for cs in bydate[d].values()) for d in dates}
    main = statistics.mean(delta.values())
    bal = statistics.mean(delta_bal.values())
    rng = random.Random(33033)
    boot = [statistics.mean(delta[rng.choice(dates)] for _ in dates) for _ in range(10000)]
    gal_cells = [c for c in cells if c["loc"] == "GAL"]
    gal_date = defaultdict(list)
    for c in gal_cells:
        gal_date[c["date"]].append(c)
    gal = statistics.mean(statistics.mean(v["freq_rate_mae"] - v["typed_mae"] for v in cs) for cs in gal_date.values())
    majority_correct = sum(c["majority"] for c in cells)
    majority = majority_correct / len(cells)
    state = random.Random(33033).getstate()
    state_hash = hashlib.sha256(repr(state).encode("ascii")).hexdigest()
    print(f"catalogue_boundary typed_3_10={audit['typed_clicks']} with_type={audit['typed_clicks']-audit['typed_missing_type']} long_11_29={audit['long_clicks']} missing_type={audit['long_clicks']-audit['long_missing_type']} missing_clan={audit['long_missing_clan']} missing_area={audit['long_missing_loc']}")
    print(f"rows={len(rows)} raw_target_cells={len(longs)} excluded_for_prior_support={sum(excluded.values())} target_dates={len(dates)} target_cells={len(cells)} target_calls={sum(c['calls'] for c in cells)}")
    print(f"primary_mae_gain={main:.9f} date_bootstrap95=[{pct(boot,.025):.9f},{pct(boot,.975):.9f}]")
    print(f"frequency_balanced_gain={bal:.9f} GAL_gain={gal:.9f} majority_earlier_typed_same_area={majority_correct}/{len(cells)} ({majority:.9f})")
    print(f"bootstrap_rng=Python random.Random/MT19937 version=3 seed=33033 initial_state_sha256={state_hash} draw_order=lexicographically_sorted_dates")
    print("area cells/calls:", dict(sorted((loc, (sum(c['loc']==loc for c in cells), sum(c['calls'] for c in cells if c['loc']==loc))) for loc in {c['loc'] for c in cells})))
    print("clan cells/calls:", dict(sorted((clan, (sum(c['clan']==clan for c in cells), sum(c['calls'] for c in cells if c['clan']==clan))) for clan in {c['clan'] for c in cells})))
    if details_path:
        with open(details_path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(cells[0]))
            w.writeheader(); w.writerows(cells)
        print("cell diagnostics written to", details_path)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("usage: score.py INPUT.csv [CELL_DIAGNOSTICS.csv]")
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else None)
