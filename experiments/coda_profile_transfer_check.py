"""Independent positional-reader recount of coda-profile transfer."""
import csv
from collections import defaultdict
from datetime import date
from hashlib import sha256
from math import isfinite, log
from pathlib import Path
from random import Random
from statistics import mean, median
import json
import sys

EXPECTED = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
CLANS = ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")


def analyze(filename):
    path = Path(filename)
    if sha256(path.read_bytes()).hexdigest() != EXPECTED:
        raise SystemExit("S02 checksum mismatch")
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        pos = {name: header.index(name) for name in ("clan_name", "loc", "year", "date", "coda_type", "nclicks")}
        ints = [header.index("ICI" + str(i)) for i in range(1, 31)]
        catalog, seen, counts = defaultdict(list), set(), defaultdict(int)
        for number, row in enumerate(reader, 2):
            counts["input"] += 1
            try:
                day = date.fromisoformat(row[pos["date"]])
                n = int(row[pos["nclicks"]])
                yr = int(row[pos["year"]])
            except (ValueError, IndexError):
                counts["bad_date_count"] += 1
                continue
            clan, loc, kind = (row[pos[k]].strip() for k in ("clan_name", "loc", "coda_type"))
            if day.year != yr or clan not in CLANS or loc in ("", "NA", "#N/A", "NaN") or kind in ("", "NA", "#N/A", "NaN"):
                counts["context"] += 1
                continue
            if n < 3 or n > 10:
                counts["count"] += 1
                continue
            try:
                gaps = [float(row[i]) for i in ints[:n-1]]
            except (ValueError, IndexError):
                counts["interval"] += 1
                continue
            if len(gaps) != n-1 or any(not isfinite(v) or v <= 0 for v in gaps):
                counts["interval"] += 1
                continue
            signature = (day.isoformat(), loc, clan, kind, n, tuple(gaps))
            if signature in seen:
                counts["repeat"] += 1
                continue
            seen.add(signature)
            count = len(gaps)
            xbar = (count + 1) / 2
            ybar = sum(log(v) for v in gaps) / count
            numerator = sum((j + 1 - xbar) * (log(v) - ybar) for j, v in enumerate(gaps))
            denominator = sum((j + 1 - xbar) ** 2 for j in range(count))
            catalog[(day.isoformat(), loc, clan, kind, n)].append(numerator / denominator)
            counts["kept"] += 1
    cells = {k: median(v) for k, v in catalog.items()}

    def forecast(key, mode):
        d, loc, clan, kind, n = key
        groups = defaultdict(lambda: defaultdict(list))
        donor_years, donor_clans = set(), set()
        for (od, oloc, oclan, okind, on), val in cells.items():
            if oclan == clan or od[:4] == d[:4] or on != n or (mode == "exact" and okind != kind):
                continue
            groups[(od, oclan)][oloc].append(val)
            donor_years.add(od[:4]); donor_clans.add(oclan)
        if mode == "exact" and (len(donor_clans) < 3 or len(donor_years) < 2):
            return None
        if mode == "pool":
            raw_contexts = defaultdict(list)
            for (od, oloc, oc, ok, on), values in catalog.items():
                if oc != clan and od[:4] != d[:4] and on == n:
                    raw_contexts[(od, oc, oloc)].extend(values)
            clan_dates = defaultdict(list)
            for (od, oc, oloc), values in raw_contexts.items():
                clan_dates[(od, oc)].append((oloc, median(values)))
            by_clan = defaultdict(list)
            for (od, oc), places in clan_dates.items():
                by_clan[oc].append(mean(v for _,v in places))
            return mean(mean(v) for v in by_clan.values()) if by_clan else None
        per_clan = defaultdict(list)
        for (od, oc), locations in groups.items():
            if mode == "average":
                per_clan[oc].append(mean(mean(vals) for vals in locations.values()))
            else:
                per_clan[oc].append(mean(median(vals) for vals in locations.values()))
        return mean(mean(v) for v in per_clan.values()) if per_clan else None

    rows = []
    for key, truth in cells.items():
        forecasts = (forecast(key, "exact"), forecast(key, "median"), forecast(key, "average"), forecast(key, "pool"))
        if all(v is not None for v in forecasts):
            rows.append((key, truth, *forecasts))
    by_date = defaultdict(list)
    for row in rows:
        by_date[row[0][0]].append(row[1:])
    losses = {"exact_form": [], "count_only": [], "zero": []}
    datevals = {}
    for d, values in by_date.items():
        trip = (mean(abs(row[0]-row[1]) for row in values), mean(abs(row[0]-row[2]) for row in values), mean(abs(row[0]) for row in values))
        datevals[d] = trip
    for i, name in enumerate(losses):
        losses[name] = mean(v[i] for v in datevals.values()) if datevals else None
    yrs = sorted({d[:4] for d in datevals})
    rnd, samples = Random(52052), [[], []]
    per_year = {y: [mean(datevals[d][i] for d in datevals if d[:4] == y) for i in range(3)] for y in yrs}
    date_gain = {d: [datevals[d][1]-datevals[d][0], datevals[d][2]-datevals[d][0]] for d in datevals}
    year_ci = [[], []]
    for _ in range(10000):
        drawn = [rnd.choice(yrs) for _ in yrs] if yrs else []
        if drawn:
            expanded = [d for y in drawn for d in datevals if d[:4] == y]
            for j, idx in enumerate((1, 2)):
                samples[j].append(mean(date_gain[d][j] for d in expanded))
                year_ci[j].append(mean(per_year[y][idx] - per_year[y][0] for y in drawn))
    intervals = [[sorted(s)[249], sorted(s)[9749]] if s else [None, None] for s in samples]
    old_intervals = [[sorted(s)[249], sorted(s)[9749]] if s else [None, None] for s in year_ci]
    avg_loss = mean(mean(abs(y-a) for y,_,_,a,_ in by_date[d]) for d in by_date)
    sign = lambda v: (v > 0) - (v < 0)
    sign_match = mean(sign(row[1]) == sign(row[2]) for row in rows)
    wins = {"exact_wins": sum(abs(row[1]-row[2]) < abs(row[1]-row[3]) for row in rows), "ties": sum(abs(row[1]-row[2]) == abs(row[1]-row[3]) for row in rows), "exact_losses": sum(abs(row[1]-row[2]) > abs(row[1]-row[3]) for row in rows)}
    pooled_forecast_loss = mean(mean(abs(y-pool) for y,_,_,_,pool in by_date[d]) for d in by_date)
    return {"counts": dict(counts), "score": {"eligible_cells": len(rows), "dates": len(by_date), "years": len(yrs), "clans": len({r[0][2] for r in rows}), "loss_mae_equal_date": losses, "count_only_mean_form_cells_per_context_sensitivity": avg_loss, "count_only_pooled_unique_vectors_sensitivity": pooled_forecast_loss, "count_pair_wins": wins, "exact_sign_agreement": sign_match, "gain_ci95_year_resampling_equal_date_weight": {"count_only_minus_exact": intervals[0], "zero_minus_exact": intervals[1]}, "gain_ci95_year_resampling_equal_year_sensitivity": {"count_only_minus_exact": old_intervals[0], "zero_minus_exact": old_intervals[1]}}}


if __name__ == "__main__":
    print(json.dumps(analyze(sys.argv[1]), indent=2, sort_keys=True))
