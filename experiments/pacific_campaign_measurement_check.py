#!/usr/bin/env python3
"""Independent rational recount of decisive S02 campaign audit quantities."""
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import median

EXPECTED = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
P = Path(sys.argv[1])
assert hashlib.sha256(P.read_bytes()).hexdigest() == EXPECTED
with P.open(encoding="utf-8-sig", newline="") as f:
    raw = list(csv.DictReader(f))
assert len(raw) == 24237
missing = lambda r, c: not r[c].strip() or r[c].strip().upper() == "#N/A"
usable = [r for r in raw if not any(missing(r, c) for c in
          ("clan_name", "coda_type", "date", "loc", "year", "nclicks"))
          and 3 <= int(r["nclicks"]) <= 10]
assert len(usable) == 22829
exact_sum = 0
for r in usable:
    n = int(r["nclicks"])
    values = [Decimal(r[f"ICI{i}"]) for i in range(1, n)]
    assert Decimal(r["duration"]).is_finite() and all(x.is_finite() for x in values)
    exact_sum += Fraction(Decimal(r["duration"])) == sum(map(Fraction, values))
assert exact_sum == len(usable)

dates = defaultdict(set)
for r in usable:
    dates[(r["clan_name"], r["coda_type"], r["nclicks"], r["loc"], r["year"])].add(r["date"])
cells = defaultdict(dict)
for (clan, typ, n, loc, year), ds in dates.items():
    if len(ds) >= 2:
        cells[(clan, typ, n)][(loc, year)] = ds
cells = {c: b for c, b in cells.items() if len(b) >= 2}
assert len(cells) == 177
assert len({b for blocks in cells.values() for b in blocks}) == 26
assert sum(len(blocks) for blocks in cells.values()) == 574

grid = [Decimal("0.001"), Decimal("0.0001"), Decimal("0.00001")]
# Independently gather daily means by metadata cell and location-year block.
daily = defaultdict(lambda: [[], [], [], [], [], []])
for r in usable:
    cell = (r["clan_name"], r["coda_type"], r["nclicks"])
    block = (r["loc"], r["year"])
    if cell not in cells or block not in cells[cell] or r["date"] not in cells[cell][block]:
        continue
    n = int(r["nclicks"])
    gaps = [Decimal(r[f"ICI{i}"]) for i in range(1, n)]
    residual = Fraction(Decimal(r["duration"])) - sum(map(Fraction, gaps))
    daily[(cell, block, r["date"])][0].append(residual)
    daily[(cell, block, r["date"])][1].append(abs(residual))
    daily[(cell, block, r["date"])][2].append(Fraction(residual == 0))
    for j, step in enumerate(grid, 3):
        daily[(cell, block, r["date"])][j].append(
            Fraction(sum(x > 0 and x % step == 0 for x in gaps), sum(x > 0 for x in gaps)))

def avg(v):
    return sum(v, Fraction(0)) / len(v)

names = ("signed_resid_s", "abs_resid_s", "exact_sum_rate", "grid_1ms", "grid_0.1ms", "grid_0.01ms")
block_dates = defaultdict(lambda: defaultdict(lambda: [[] for _ in names]))
for (cell, block, date), series in daily.items():
    for j, vals in enumerate(series):
        block_dates[cell][block][j].append(avg(vals))

def compare(j, omitted=None, cell=None):
    between, within, cmp = [], [], [0, 0, 0]
    selected = block_dates.values() if cell is None else (block_dates[cell],)
    for blocks in selected:
        bv, wv = [], []
        for block, series in blocks.items():
            ds = series[j]
            if block[0] != omitted and ds:
                bv.append(avg(ds))
                wv.extend(abs(ds[a] - ds[b]) for a in range(len(ds)) for b in range(a + 1, len(ds)))
        if len(bv) < 2:
            continue
        b = avg([abs(bv[a] - bv[b]) for a in range(len(bv)) for b in range(a + 1, len(bv))])
        w = avg(wv) if wv else Fraction(0)
        between.append(b)
        within.append(w)
        cmp[0 if b > w else 1 if b == w else 2] += 1
    ratios = [b / w for b, w in zip(between, within) if w]
    values = {"cells": len(between), "ratio_cells": len(ratios),
              "median_cell_ratio": median(ratios) if ratios else None}
    if between:
        medb, medw = median(between), median(within)
        upper_b = sorted(between)[len(between) // 2]
        upper_w = sorted(within)[len(within) // 2]
        values.update(
            median_between=medb, median_within=medw,
            median_difference=median(b - w for b, w in zip(between, within)),
            ratio_of_medians=medb / medw if medw else None,
            historical_ratio_of_upper_medians=upper_b / upper_w if upper_w else None,
        )
    return values, cmp


def labeled(values, keys):
    for key in keys:
        value = values.get(key)
        shown = f"{Decimal(value.numerator) / value.denominator:.6f}" if isinstance(value, Fraction) else value
        yield f"{key}={'NA' if shown is None else shown}"


by_block = defaultdict(list)
for (cell, block, date), series in daily.items():
    by_block[block].append((date, series[2:]))
for block, recovered in sorted(by_block.items()):
    dates = {date for date, _ in recovered}
    per_metric = tuple([x for chunk in col for x in chunk] for col in zip(*(s for _, s in recovered)))
    print("BLOCK", *block, len(per_metric[0]), len(dates), *(
        f"{Decimal(value.numerator) / value.denominator:.6f}" for value in map(avg, per_metric)
    ))

locations = sorted({block[0] for blocks in block_dates.values() for block in blocks})
for j, name in enumerate(names):
    whole, cmp = compare(j)
    print(name, *labeled(whole, ("cells", "median_difference", "median_between", "median_within",
                                "median_cell_ratio", "ratio_cells", "ratio_of_medians",
                                "historical_ratio_of_upper_medians")),
          "larger/equal/smaller=" + "/".join(map(str, cmp)))
    for loc in locations:
        subset, _ = compare(j, loc)
        print("LOO_LOCATION", name, loc, *labeled(subset, ("cells", "median_cell_ratio", "ratio_cells",
                                                         "ratio_of_medians", "historical_ratio_of_upper_medians")))

# Report the exact means in the three corrected 0.01 ms cells.
for cell in (("SH", "46", "4"), ("FP", "79", "7"), ("SH", "76", "7")):
    grid_dates = {block: series[-1] for block, series in block_dates[cell].items()}
    result, signs = compare(5, cell=cell)
    assert signs == [0, 1, 0]
    print("FINE TIE", *cell, f"between={result['median_between']}", f"within={result['median_within']}",
          *(f"{loc}/{year}={avg(shares)}" for (loc, year), shares in sorted(grid_dates.items())))

print("INDEPENDENT CHECK PASS", len(raw), len(usable), "exact_duration_sums", exact_sum,
      len(cells), len({b for x in cells.values() for b in x}), sum(len(x) for x in cells.values()))
