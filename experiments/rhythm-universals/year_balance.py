"""Year-block robustness audit of T-1762's Pacific final-gap rank."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

WANT = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
LENGTHS = (5, 6, 7, 8)


def date_kind(raw):
    if not raw:
        return "blank"
    if len(raw) == 4 and raw.isdigit():
        return "year-only"
    if len(raw) != 10:
        return "incomplete"
    try:
        parsed = datetime.strptime(raw, "%Y-%m-%d")
    except ValueError:
        return "invalid-full"
    return "full" if parsed.strftime("%Y-%m-%d") == raw else "invalid-full"


def read_rows(path):
    raw = Path(path).read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != WANT:
        raise SystemExit(f"unexpected S02 SHA-256: {got}")
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            clan = (row.get("clan_name") or "").strip()
            try:
                n = int((row.get("nclicks") or "").strip())
            except ValueError:
                continue
            if not clan or clan == "#N/A" or n not in LENGTHS:
                continue
            intervals = []
            good = True
            for index in range(1, n):
                value = (row.get(f"ICI{index}") or "").strip()
                try:
                    number = Decimal(value)
                except InvalidOperation:
                    good = False
                    break
                if not number.is_finite() or number <= 0:
                    good = False
                    break
                intervals.append(number)
            if not good:
                continue
            kind = date_kind((row.get("date") or "").strip())
            if kind == "full":
                date = (row["loc"] or "") + row["date"].strip()
                year = row["date"].strip()[:4]
            elif kind == "year-only":
                year = row["date"].strip()
                date = (row["loc"] or "") + year + "-PARTIAL"
            else:
                year, date = "", ""
            source_year = (row.get("year") or "").strip()
            mismatch = bool(year and source_year and source_year != year)
            maxima = max(intervals)
            max_positions = [i for i, item in enumerate(intervals) if item == maxima]
            yield {
                "n": n,
                "clan": clan,
                "year": year,
                "date": date,
                "kind": kind,
                "mismatch": mismatch,
                "strict": 1 if max_positions == [n - 2] else 0,
                "fractional": Decimal(1) / Decimal(len(max_positions)) if n - 2 in max_positions else Decimal(0),
                "tied": len(max_positions) > 1,
            }


def summarize(rows, hit_key):
    by_clan_date = defaultdict(list)
    for row in rows:
        by_clan_date[(row["clan"], row["year"], row["date"], row["n"])].append(Decimal(row[hit_key]))
    cells = {}
    totals = Counter()
    for (clan, year, date, n), values in by_clan_date.items():
        cells[(clan, year, date, n)] = sum(values) / Decimal(len(values))
        totals[(clan, n)] += len(values)

    output = {}
    for n in LENGTHS:
        chance = Decimal(1) / Decimal(n - 1)
        eligible_clans = {clan for (clan, size_n), count in totals.items() if size_n == n and count >= 20}
        clan_dates = defaultdict(list)
        for (clan, year, date, size_n), fraction in cells.items():
            if size_n == n and clan in eligible_clans:
                clan_dates[(clan, year, date)].append(fraction)

        # Existing reference: each date equally weighted inside each clan, clans equal.
        clan_values = defaultdict(list)
        annual_clans = defaultdict(lambda: defaultdict(list))
        annual_counts = Counter()
        annual_date_counts = Counter()
        for (clan, year, date), fractions in clan_dates.items():
            value = sum(fractions) / Decimal(len(fractions))
            clan_values[clan].append(value)
            annual_clans[year][clan].append(value)
            annual_counts[year] += sum(len(by_clan_date[(clan, year, date, n)]) for _ in [0])
            annual_date_counts[year] += 1
        reference = sum(sum(v) / Decimal(len(v)) for v in clan_values.values()) / Decimal(len(clan_values)) if clan_values else Decimal(0)

        annual = {}
        annual_clan_counts = {}
        for year, clans in annual_clans.items():
            clan_means = [sum(v) / Decimal(len(v)) for v in clans.values()]
            annual[year] = sum(clan_means) / Decimal(len(clan_means)) - chance
            annual_clan_counts[year] = len(clans)
        ordered = sorted(annual.items(), key=lambda item: (-item[1], item[0]))
        min_drop = None
        for drop in range(max(0, len(ordered) - 1)):
            left = ordered[drop:]
            mean = sum(v for _, v in left) / Decimal(len(left))
            if mean <= 0:
                min_drop = drop
                break
        loo = [sum(v for y2, v in annual.items() if y2 != y) / Decimal(len(annual) - 1)
               for y in annual if len(annual) >= 2]
        output[n] = {
            "chance": chance,
            "reference": reference,
            "annual": annual,
            "annual_clans": annual_clan_counts,
            "eligible_clans": len(clan_values),
            "annual_counts": annual_counts,
            "annual_dates": annual_date_counts,
            "year_balanced": sum(annual.values()) / Decimal(len(annual)) if annual else Decimal(0),
            "min_drop": min_drop,
            "loo_min": min(loo) if loo else None,
            "loo_max": max(loo) if loo else None,
        }
    return output


def show(label, rows, hit_key):
    result = summarize(rows, hit_key)
    print(f"\n{label}")
    for n, item in result.items():
        drop = str(item["min_drop"]) if item["min_drop"] is not None else "not overturned with >=2 years"
        loo_min = "NA" if item["loo_min"] is None else f"{item['loo_min']:+.6f}"
        loo_max = "NA" if item["loo_max"] is None else f"{item['loo_max']:+.6f}"
        print(f"{n} clicks chance={item['chance']:.6f} reference={item['reference']:.6f} "
              f"year_delta={item['year_balanced']:+.6f} clans={item['eligible_clans']} "
              f"years={len(item['annual'])} adversarial_drop={drop} loo=[{loo_min},{loo_max}]")
        print(" year delta clans dates codas")
        for year, delta in sorted(item["annual"].items()):
            print(f" {year} {delta:+.6f} {item['annual_clans'][year]} "
                  f"{item['annual_dates'][year]} {item['annual_counts'][year]}")
    return result


def main(path):
    all_rows = list(read_rows(path))
    inventory = Counter()
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            inventory["source_rows"] += 1
            try:
                n = int((row.get("nclicks") or "").strip())
            except ValueError:
                continue
            if n not in LENGTHS:
                continue
            inventory["clicks_5_to_8"] += 1
            clan = (row.get("clan_name") or "").strip()
            if not clan or clan == "#N/A":
                inventory["missing_clan_5_to_8"] += 1
                continue
            intervals = []
            for index in range(1, n):
                try:
                    value = Decimal((row.get(f"ICI{index}") or "").strip())
                except InvalidOperation:
                    inventory["bad_intervals_5_to_8"] += 1
                    break
                if not value.is_finite() or value <= 0:
                    inventory["bad_intervals_5_to_8"] += 1
                    break
                intervals.append(value)
            else:
                inventory[f"date_{date_kind((row.get('date') or '').strip())}"] += 1
    primary = [r for r in all_rows if r["kind"] == "full"]
    counters = Counter(r["kind"] for r in all_rows)
    mismatches = sum(r["mismatch"] for r in primary)
    print(f"S02 SHA-256 {WANT}; inventory={dict(sorted(inventory.items()))}; scored candidates={len(all_rows)}")
    print("date classes (same candidate screen): " + ", ".join(f"{key}={counters[key]}" for key in ("full", "year-only", "blank", "incomplete", "invalid-full")))
    print(f"full-date year-field disagreements={mismatches}")
    for n in LENGTHS:
        tied = sum(row["n"] == n and row["tied"] for row in primary)
        n_total = sum(row["n"] == n for row in primary)
        print(f"{n} clicks exact-max tied rows={tied}/{n_total}")
    show("PRIMARY: complete dates, strict unique terminal maximum", primary, "strict")
    show("TIE SENSITIVITY: complete dates, fractional credit for tied maxima", primary, "fractional")
    partial = [r for r in all_rows if r["kind"] in ("full", "year-only")]
    show("PARTIAL-DATE SENSITIVITY: year-only rows one bucket per loc and year", partial, "strict")
    matching = [r for r in primary if not r["mismatch"]]
    show("YEAR-MISMATCH SENSITIVITY: exclude full-date/year-field disagreements", matching, "strict")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -I experiments/rhythm-universals/year_balance.py S02.csv")
    main(sys.argv[1])
