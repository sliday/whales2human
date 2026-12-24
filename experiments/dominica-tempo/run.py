"""Apply the frozen recording-rank comparison to the historical allcodas rows."""
import hashlib
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from statistics import mean, median
from zipfile import ZipFile


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
    ):
        raise SystemExit("Expected the S82R workbook in the plan")
    with ZipFile(path) as source:
        names = ET.fromstring(source.read("xl/sharedStrings.xml"))
        strings = ["".join(x.itertext()) for x in names]
        with source.open("xl/worksheets/sheet1.xml") as xml:
            for _, element in ET.iterparse(xml):
                if not element.tag.endswith("}row"):
                    continue
                row = {}
                for cell in element:
                    value = cell.findtext("{*}v")
                    if value is None:
                        continue
                    key = cell.get("r").rstrip("0123456789")
                    row[key] = strings[int(value)] if cell.get("t") == "s" else value
                if element.get("r") != "1":
                    yield {titles[key]: v for key, v in row.items() if key in titles}
                else:
                    titles = row
                element.clear()


def classify(rows, exact=False, omit699=False):
    visits = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    groups = defaultdict(list)
    totals = Counter()
    inventory = set()
    for row in rows:
        key = Decimal(row.get("codaNUM2018") or 0)
        if key % 1 or not 1 <= key <= 4930:
            totals["other keys"] += 1
            continue
        day_no = Decimal(row.get("Date") or 0)
        day = date(1899, 12, 30) + timedelta(days=int(day_no))
        if day_no % 1 or not 2005 <= day.year <= 2012 or not row.get("REC") or not row.get("Unit"):
            totals["invalid metadata"] += 1
            continue
        inventory.add(day)
        count = Decimal(row["nClicks"])
        if count % 1 or not 3 <= count <= 10:
            totals["length"] += 1
            continue
        n = int(count)
        gaps = tuple(Decimal(row.get(f"ICI{j}") or 0) for j in range(1, n))
        if not all(x.is_finite() and x > 0 for x in gaps):
            totals["nonpositive"] += 1
            continue
        if not exact:
            gaps = tuple(x.quantize(Decimal("0.0000001")) for x in gaps)
            if min(gaps) <= 0:
                totals["rounded zero"] += 1
                continue
        label = row.get("ELKI2name", "").split()
        if not label or label[-1].upper() == "NOISE" or (omit699 and label[-1] == "699"):
            totals["rejections"] += 1
            continue
        groups[day, gaps].append((row["Unit"], row["REC"], label[-1], n))
    for (day, gaps), rows_for_key in groups.items():
        if len(rows_for_key) > 1:
            totals["all repeated copies"] += len(rows_for_key)
            continue
        unit, recording, label, n = rows_for_key[0]
        visits[day, unit][recording][label, n].append(sum(gaps))
        totals["calls"] += 1
        totals["clicks"] += n
    totals["dates"] = len(inventory)
    totals["date-unit"] = len(visits)
    totals["files in date-unit"] = sum(map(len, visits.values()))
    print("Screen", totals)
    return visits, sorted(inventory)


def compare(visits, guard, details=False):
    results = defaultdict(list)
    stats = Counter()
    used = set()
    for (day, unit), files in sorted(visits.items()):
        for left, right in combinations(sorted(files), 2):
            a, b = files[left], files[right]
            forms = sorted(a.keys() & b.keys())
            diff = {f: median(a[f]) - median(b[f]) for f in forms}
            points = []
            for x, y in combinations(forms, 2):
                if guard and x[1] == y[1]:
                    continue
                product = diff[x] * diff[y]
                score = 1 if product > 0 else 0 if product < 0 else 0.5
                points.append(score)
                stats[{0: "opposite", 1: "agree", 0.5: "tie"}[score]] += 1
                used.update(((day, unit), file, form) for file in (left, right) for form in (x, y))
                if details:
                    print("case", day, unit, left, right, x, y, score)
            if not points:
                stats["excluded pairs"] += 1
                continue
            stats["eligible pairs"] += 1
            results[day].append((unit, mean(points)))
    stats["calls"] = sum(len(visits[v][f][k]) for v, f, k in used)
    stats["clicks"] = sum(k[1]*len(visits[v][f][k]) for v, f, k in used)
    stats["date-unit"] = len({v for v, f, k in used})
    stats["recordings in date-unit"] = len({(v, f) for v, f, k in used})
    n = stats["agree"] + stats["opposite"] + stats["tie"]
    print("Guard" if guard else "All", stats)
    if n:
        print("Pooled", (stats["agree"] + stats["tie"] / 2) / n)
    return results


def daily(results, omitted_unit=None):
    out = {}
    for day, items in results.items():
        values = [value for unit, value in items if unit != omitted_unit]
        if values:
            out[day] = mean(values)
    return out


def summarize(results):
    scores = daily(results)
    if not scores:
        print("No eligible dates")
        return 0, None, None
    estimate = mean(scores.values())
    print("Dates", len(scores), "mean", f"{estimate:.9f}", "above/tied/below",
          Counter("above" if x > .5 else "below" if x < .5 else "tied" for x in scores.values()))
    units = sorted({u for items in results.values() for u, _ in items})
    for unit in units:
        rest = daily(results, unit)
        print("Omit unit", unit, len(rest), mean(rest.values()) if rest else "-")
    if len(scores) == 1:
        return 1, estimate, None
    deletions = [(mean(v for d, v in scores.items() if d != day), day.isoformat()) for day in scores]
    print("Omit date", min(deletions), max(deletions))
    return len(scores), estimate, min(deletions)[0]


def replay(rows, setting):
    print(setting)
    visits, dates = classify(rows, exact=setting == "Stored decimals", omit699=setting == "Drop 699")
    first, guard = [compare(visits, g, "--cases" in sys.argv) for g in (False, True)]
    if setting == "Primary":
        print("date file_pairs score other_count_pairs score")
        a, b = daily(first), daily(guard)
        for d in dates:
            print(d, len(first.get(d, [])), a.get(d, "-"), len(guard.get(d, [])), b.get(d, "-"))
    n, main, main_min = summarize(first)
    m, control, control_min = summarize(guard)
    if n < 10 or m < 5:
        print("Insufficient support")
    elif main < .55 or control <= .5:
        print("Failed")
    elif min(main_min, control_min) > .5:
        print("Candidate")
    else:
        print("Unresolved under date deletion")


if __name__ == "__main__":
    data = list(read(Path(sys.argv[1])))
    for scenario in ("Primary", "Stored decimals", "Drop 699"):
        replay(data, scenario)
