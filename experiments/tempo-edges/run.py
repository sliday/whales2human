"""Count pairs of forms within recording pairs. Workbook reader adapted from #1899."""
import csv
import random
from fractions import Fraction as Q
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



def observations(path, source, counts, inventory):
    if source == "S782M":
        if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
        ):
            raise ValueError("Check the Mediterranean CSV")
        with path.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                counts["rows"] += 1
                try:
                    d = date(*(int(r[k]) for k in ("year", "month", "day")))
                except ValueError:
                    counts["date"] += 1
                    continue
                inventory.add(d)
                yield d, r["loc"], r["grpvar"], r["file"], r["codatype"], r["nclicks"], r
    else:
        for r in read(path):
            counts["rows"] += 1
            key = Decimal(r.get("codaNUM2018") or 0)
            if key % 1 or not 1 <= key <= 4930:
                counts["outside_keys"] += 1
                continue
            serial = Decimal(r.get("Date") or 0)
            d = date(1899, 12, 30) + timedelta(days=int(serial))
            if serial % 1 or not 2005 <= d.year <= 2012:
                counts["date"] += 1
                continue
            inventory.add(d)
            label = r.get("ELKI2name", "").split()
            token = label[-1] if label and label[-1].upper() != "NOISE" else ""
            yield d, "Dominica", r.get("Unit"), r.get("REC"), token, r.get("nClicks"), r


def catalogue(path, source):
    counts, inventory = Counter(), set()
    pool = defaultdict(list)
    for d, area, group, rec, kind, size, row in observations(path, source, counts, inventory):
        n = Decimal(size or 0)
        if n % 1 or not 3 <= n <= 10:
            counts["length"] += 1
            continue
        if not all((area, group, rec, kind)):
            counts["metadata_or_label"] += 1
            continue
        gaps = tuple(Decimal(row.get(f"ICI{j}") or 0) for j in range(1, int(n)))
        if not all(g.is_finite() and g > 0 for g in gaps):
            counts["gaps"] += 1
            continue
        if source == "S82R":
            gaps = tuple(g.quantize(Decimal("0.0000001")) for g in gaps)
            if min(gaps) == 0:
                counts["zero"] += 1
                continue
        pool[d, area, gaps].append((group, rec, (kind, int(n))))
    visits = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for (d, area, gaps), records in pool.items():
        if len(records) != 1:
            counts["duplicates"] += len(records)
            continue
        (group, rec, form), = records
        metrics = (sum(gaps), gaps[0], gaps[-1], sum(gaps[1:-1]))
        visits[d, area, group][rec][form].append(metrics)
        counts["calls"] += 1
        counts["clicks"] += form[1]
    print(source, counts, "dates", len(inventory), "visits", len(visits),
          "files", sum(map(len, visits.values())))
    return visits, sorted(inventory)


def compare(visits):
    # One record per elementary comparison. Two cross-end directions kept separately.
    cases = {}
    for visit, files in sorted(visits.items()):
        for left, right in combinations(sorted(files), 2):
            a, b = files[left], files[right]
            signs = {}
            for form in sorted(a.keys() & b.keys()):
                x, y = [list(map(median, zip(*rows))) for rows in (a[form], b[form])]
                signs[form] = [(i > j)-(i < j) for i, j in zip(x, y)]
            for u, v in combinations(signs, 2):
                x, y = signs[u], signs[v]
                cases[visit, left, right, u, v] = tuple(
                    Q(1+x[i]*y[j], 2) for i, j in ((0, 0), (1, 1), (2, 2), (1, 2), (2, 1), (3, 3)))
    return cases


def averages(rows):
    return tuple(map(mean, zip(*rows)))


def select(cases, panel):
    return {k: v for k, v in cases.items()
            if panel == "all" or (panel == "different" and k[3][1] != k[4][1])
            or (panel == "interior" and min(k[3][1], k[4][1]) >= 4)}


def summarize(source, panel, cases, visits, dates, details):
    sub = select(cases, panel)
    pairs = defaultdict(list)
    used, units = set(), set()
    for (visit, left, right, u, v), (whole, start, end, x, y, middle) in sub.items():
        row = (whole, start, end, (x+y)/2, end-start)
        if panel == "interior":
            row += (middle,)
        pairs[visit, left, right].append(row)
        used.update((visit, f, k) for f in (left, right) for k in (u, v))
        units.add(visit)
    day_pairs = defaultdict(list)
    for (visit, _, _), sample in pairs.items():
        day_pairs[visit[0]].append(averages(sample))
    days = {d: averages(group) for d, group in day_pairs.items()}
    print(source, panel, "dates", len(days), "visits", len(units),
          "recordings", len({(v, f) for v, f, k in used}),
          "pairs", len(pairs), "excluded", sum(len(f)*(len(f)-1)//2 for f in visits.values())-len(pairs),
          "form pairs", len(sub), "calls", sum(len(visits[v][f][k]) for v, f, k in used),
          "clicks", sum(k[1]*len(visits[v][f][k]) for v, f, k in used))
    print("crossed directions", Counter(float(s) for row in sub.values() for s in row[3:5]))
    print("whole first last cross last-first", "interior" if panel=="interior" else "")
    def values(v):
        return " ".join(f"{float(x):.9f}" for x in v)
    if details:
        for d in dates:
            print(source, panel, d, len(day_pairs.get(d, [])), values(days[d]) if d in days else "-")
    if len(days) < 2:
        raise ValueError("Insufficient dates")
    primary = averages(days.values())
    print("DATES", values(primary))
    print("PAIRS", values(averages([v for group in day_pairs.values() for v in group])))
    print("FORMS", values(averages([v for group in pairs.values() for v in group])))
    drops = [averages([v for day, v in days.items() if day != omitted]) for omitted in days]
    lo, hi = tuple(map(min, zip(*drops))), tuple(map(max, zip(*drops)))
    print("cross days above tied below", *(sum(((v[3] > .5)-(v[3] < .5)) == k
                                               for v in days.values()) for k in (1, 0, -1)),
          "one pair", sum(len(x) == 1 for x in day_pairs.values()))
    print("LOW", values(lo))
    print("HIGH", values(hi))
    if panel == "all":
        expected = (1153, 6435) if source == "S782M" else (458, 5890)
        if (len(sub), round(10000*primary[0])) != expected:
            raise ValueError("Parent replay failed")
    # Descriptive sensitivity added after the planned scores. Draw complete dates.
    if panel in ("all", "interior"):
        for i, label in [(3, "cross"), (4, "last-first"), (5, "interior")]:
            if i >= len(primary):
                continue
            rng = random.Random(1882)
            x = [float(days[d][i]) for d in sorted(days)]
            boot = sorted(sum(rng.choices(x, k=len(x)))/len(x) for _ in range(10000))
            print("post hoc date resampling", label, boot[249], boot[9749])
    return len(days), primary, lo, hi


def verdict(results):
    common = first = last = True
    for all_rows, diff, core in results:
        n, scores, low, _ = all_rows
        if n < 10 or diff[0] < 5 or core[0] < 5:
            return "insufficient dates"
        common &= (scores[3] >= Q(55, 100) and min(low[3], diff[2][3], core[2][5]) > Q(1, 2)
                   and min(diff[1][3], core[1][5]) > Q(1, 2))
        _, (_, a, b, x, _, inner), floor, upper = core
        def edge(p, q):
            return (p >= Q(55, 100) and p-max(q, x, inner) >= Q(5, 100)
                    and max(x, inner) <= Q(1, 2))
        first &= edge(a, b) and upper[4] < 0
        last &= edge(b, a) and floor[4] > 0
    return dict(common=common, first_only=first, last_only=last)


if __name__ == "__main__":
    results = []
    for src, path in zip(("S782M", "S82R"), sys.argv[1:3], strict=True):
        visits, dates = catalogue(Path(path), src)
        cases = compare(visits)
        results.append([summarize(src, k, cases, visits, dates, "--dates" in sys.argv)
                        for k in ("all", "different", "interior")])
    print(verdict(results))
