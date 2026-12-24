#!/usr/bin/env python3
"""Score the frozen S01 between-unit overlap comparison."""
import argparse
import csv
import datetime as dt
from decimal import Decimal
import hashlib
import itertools
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path


S01_SHA256 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
LATER_DATES = frozenset(("2015-04-01", "2015-04-07", "2015-04-10",
                         "2016-04-24", "2016-05-12", "2016-05-13"))


def date_key(value):
    value = value.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return dt.datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"unparsed date: {value!r}")


def load(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != S01_SHA256:
        raise SystemExit("unexpected S01 SHA-256")
    rows = []
    seen = set()
    duplicates = 0
    with open(path, newline="", encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            try:
                gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, 5))
                day = date_key(row["Date"])
            except (KeyError, ValueError):
                continue
            unit = row["Unit"].strip()
            label = row["CodaType"].strip()
            key = row["codaNUM2018"].strip()
            if (row["Clan"].strip() != "EC1" or len(unit) != 1
                    or unit == "" or row["nClicks"].strip() != "5"
                    or not label or "NOISE" in label.upper()
                    or not all(math.isfinite(x) and x > 0 for x in gaps)):
                continue
            # The source's unknown unit code is ZZZ; the one-letter condition excludes it.
            if key in seen:
                duplicates += 1
                continue
            seen.add(key)
            rows.append({"day": day, "unit": unit, "label": label, "id": key,
                         "gaps": tuple(Decimal(row[f"ICI{i}"]) for i in range(1, 5)),
                         "x": tuple(math.log(x) for x in gaps)})
    return rows, duplicates


def rank(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        midrank = (i + 1 + j) / 2.0
        for k in range(i, j):
            result[order[k]] = midrank
        i = j
    return result


def corr(a, b):
    ra, rb = rank(a), rank(b)
    ma, mb = statistics.mean(ra), statistics.mean(rb)
    num = sum((x-ma)*(y-mb) for x, y in zip(ra, rb))
    da = sum((x-ma)**2 for x in ra)
    db = sum((y-mb)**2 for y in rb)
    return num / math.sqrt(da * db) if da and db else float("nan")


def metrics(rows, units, scale):
    labels = {u: set() for u in units}
    cols = [[[] for _ in range(4)] for _ in units]
    pos = {u: i for i, u in enumerate(units)}
    for row in rows:
        i = pos[row["unit"]]
        labels[row["unit"]].add(row["label"])
        for j in range(4):
            cols[i][j].append(row["x"][j])
    centers = {u: tuple(statistics.median(cols[pos[u]][j]) for j in range(4)) for u in units}
    pairs, js, sims = [], [], []
    for i, u in enumerate(units):
        for v in units[i+1:]:
            a, b = labels[u], labels[v]
            union = len(a | b)
            jaccard = len(a & b) / union if union else 0.0
            dist = math.sqrt(sum(((centers[u][k]-centers[v][k]) / scale[k])**2 for k in range(4)))
            pairs.append((u, v, jaccard, -dist))
            js.append(jaccard)
            sims.append(-dist)
    return pairs, js, sims, corr(js, sims)


def copy_candidates(rows):
    by_day = defaultdict(list)
    for row in rows:
        by_day[row["day"]].append(row)
    edge_counts, removed = Counter(), set()
    example = False
    tolerance = Decimal("0.002")
    for date, group in by_day.items():
        if len({row["unit"] for row in group}) < 2:
            continue
        for a, b in itertools.combinations(group, 2):
            if a["unit"] != b["unit"] and all(
                    abs(x - y) <= tolerance for x, y in zip(a["gaps"], b["gaps"])):
                edge_counts[date] += 1
                removed.update((a["id"], b["id"]))
                example |= {a["id"], b["id"]} == {"6969", "7268"}
    return removed, edge_counts, example


def evaluate(rows, duplicates, details_dir=None):
    units = sorted({r["unit"] for r in rows})
    overall = [r["x"] for r in rows]
    scales = []
    for j in range(4):
        col = [x[j] for x in overall]
        q1, _, q3 = statistics.quantiles(col, n=4, method="inclusive")
        spread = q3-q1
        if spread == 0:
            spread = statistics.pstdev(col)
        if spread == 0:
            raise SystemExit("not estimable: zero ICI spread")
        scales.append(spread)
    pairs, _, _, observed = metrics(rows, units, scales)
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[row["day"]].append(i)
    mixed = [ix for ix in groups.values() if len({rows[i]["unit"] for i in ix}) > 1]
    movable = sum(map(len, mixed))
    rng = random.Random(91091)
    null = []
    for _ in range(9999):
        permuted = [dict(r) for r in rows]
        for indices in mixed:
            original = [rows[i]["unit"] for i in indices]
            shuffled = original[:]
            while shuffled == original:
                rng.shuffle(shuffled)
            for i, unit in zip(indices, shuffled):
                permuted[i]["unit"] = unit
        null.append(metrics(permuted, units, scales)[-1])
    p = (1 + sum(x >= observed for x in null)) / 10000
    leave = []
    for omitted in units:
        ps = [p for p in pairs if omitted not in p[:2]]
        leave.append((omitted, corr([p[2] for p in ps], [p[3] for p in ps])))
    if details_dir:
        outdir = Path(details_dir)
        if not outdir.is_dir():
            raise SystemExit("details directory must already exist")
        with (outdir / "between-unit-overlap-pairs.csv").open(
                "w", newline="", encoding="utf-8") as out:
            w = csv.writer(out)
            w.writerow(("unit_a", "unit_b", "type_jaccard", "negative_scaled_median_log_ici_distance"))
            w.writerows(pairs)
        with (outdir / "between-unit-overlap-null.csv").open(
                "w", newline="", encoding="utf-8") as out:
            w = csv.writer(out)
            w.writerow(("permutation", "rho"))
            w.writerows(enumerate(null, 1))
    print(f"rows={len(rows)} units={len(units)} dates={len(groups)} pairs={len(pairs)} duplicates={duplicates}")
    print(f"mixable_dates={len(mixed)} movable_rows={movable}")
    if len(units) < 8 or len(pairs) < 28 or len(mixed) < 8:
        print("insufficient frozen support")
    print(f"rho={observed:.8f} p_one_sided={p:.6f} null_ge={sum(x >= observed for x in null)}")
    print("leave_one_unit_rho=" + ", ".join(f"{u}:{r:.6f}" for u, r in leave))


def review(rows, duplicates):
    years = Counter(row["day"][:4] for row in rows)
    later = Counter(row["day"] for row in rows if row["day"] in LATER_DATES)
    removed, edges, example = copy_candidates(rows)
    date_counts = Counter(row["day"] for row in rows)
    print(f"years={min(years)}–{max(years)} rows_2014_to_2016="
          f"{sum(count for year, count in years.items() if '2014' <= year <= '2016')}")
    print("later_date_rows=" + ", ".join(f"{d}:{later[d]}" for d in sorted(LATER_DATES)))
    print("copy_candidate_pairs=" + ", ".join(f"{d}:{n}" for d, n in sorted(edges.items())))
    print(f"candidate_pairs={sum(edges.values())} unique_rows={len(removed)} "
          f"example_6969_7268={example}")
    print("original_movable_rows_on_copy_candidate_dates=" +
          str(sum(date_counts[day] for day in edges)))
    for name, retained in (
        ("exclude_candidate_copies", [row for row in rows if row["id"] not in removed]),
        ("exclude_six_reused_dates", [row for row in rows if row["day"] not in LATER_DATES]),
    ):
        print(f"{name} excluded={len(rows) - len(retained)}")
        evaluate(retained, duplicates)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--details-dir", help="write pair and null CSVs into this existing directory")
    output.add_argument("--review", action="store_true", help="run the two post-score omissions")
    args = parser.parse_args()
    rows, duplicates = load(args.input)
    if args.review:
        review(rows, duplicates)
    else:
        evaluate(rows, duplicates, args.details_dir)


if __name__ == "__main__":
    main()
