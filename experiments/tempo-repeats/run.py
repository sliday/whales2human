"""Disjoint allocation probabilities across two archived coda tables."""
import csv
import hashlib
import random
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from operator import gt, lt, ne
from pathlib import Path
from statistics import mean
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


def classify(rows):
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
        gaps = tuple(x.quantize(Decimal("0.0000001")) for x in gaps)
        if min(gaps) <= 0:
            totals["rounded zero"] += 1
            continue
        label = row.get("ELKI2name", "").split()
        if not label or label[-1].upper() == "NOISE":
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


def mediterranean(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
        raise SystemExit("Wrong release")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    counts = Counter(rows=len(rows))
    inventory = set()

    groups = defaultdict(list)
    for row in rows:
        n = int(row["nclicks"])
        if not (3 <= n <= 10):
            counts["length"] += 1
            continue
        try:
            day = date(*(int(row[name]) for name in ("year", "month", "day")))
        except ValueError:
            counts["date"] += 1
            continue
        inventory.add(day)
        if not all(row[name] for name in ("loc", "grpvar", "file", "codatype")):
            counts["metadata"] += 1
            continue
        gaps = tuple(Decimal(row[f"ICI{j}"] or "NaN") for j in range(1, n))
        if not all(g.is_finite() and g > 0 for g in gaps):
            counts["intervals"] += 1
            continue
        groups[day, row["loc"], gaps].append(row)

    visits = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for (day, area, gaps), group in groups.items():
        if len(group) != 1:
            counts["duplicates"] += len(group)
            continue
        row = group[0]
        visits[day, area, row["grpvar"]][row["file"]][row["codatype"], len(gaps)+1].append(sum(gaps))
        counts["calls"] += 1
        counts["clicks"] += len(gaps)+1
    counts["dates"] = len(inventory)
    counts["visits"] = len(visits)
    counts["files in visit"] = sum(map(len, visits.values()))
    print("Screen", counts)
    return visits, sorted(inventory)


def disjoint(a, b, relation):
    """Count ordered pairs of qualifying edges without a shared endpoint."""
    rows = [0] * len(a)
    columns = [0] * len(b)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if relation(x, y):
                rows[i] += 1
                columns[j] += 1
    k = sum(rows)
    # Subtract row collisions and column collisions. Identical edges lost twice.
    return k*k - sum(r*r for r in rows) - sum(c*c for c in columns) + k


def counts(a, b):
    m, k = len(a), len(b)
    return (disjoint(a, b, lt), disjoint(a, b, gt), disjoint(a, b, ne),
            m*(m-1)*k*(k-1))


def outcomes(x, y):
    f, g, u, m = x
    h, j, v, n = y
    same = f*h + g*j
    opposite = f*j + g*h
    tied = m*n - u*v
    reversal = u*v - same - opposite
    assert min(same, opposite, tied, reversal) >= 0
    return (Q(same, m*n), Q(opposite, m*n), Q(tied, m*n), Q(reversal, m*n)), m*n


def combine(rows):
    return tuple(mean(col) for col in zip(*rows))


def display(row):
    return " ".join(f"{float(v):.10f}" for v in (*row, row[0]-row[1]))


def sign_test(daily, terms):
    # Each coefficient is an E contribution, already weighted within its date.
    keys = sorted({(d, form) for d, x, y in terms for form in (x, y)})
    index = {key: i for i, key in enumerate(keys)}
    weights = [(index[d, x], index[d, y], float(v / len(daily)))
               for (d, x, y), v in terms.items() if v]
    rng = random.Random(1882)
    threshold = float(mean(v[0] - v[1] for v in daily.values())) - 1e-12
    hits = 0
    for _ in range(9999):
        bits = [rng.getrandbits(1) for _ in keys]
        score = sum(v if bits[i] == bits[j] else -v for i, j, v in weights)
        hits += score >= threshold
    return (1 + hits) / 10000


def evaluate(visits, dates, guard, bootstrap_seed):
    print("Different counts" if guard else "All")
    used = set()
    totals = Counter()
    by_day = defaultdict(list)
    raw_terms = defaultdict(list)
    elementary = []
    sums = [0] * 4
    for visit, recordings in sorted(visits.items()):
        day = visit[0]
        for a, b in combinations(sorted(recordings), 2):
            left, right = recordings[a], recordings[b]
            forms = sorted(left.keys() & right.keys())
            forms = [f for f in forms if min(len(left[f]), len(right[f])) >= 2]
            stats = {f: counts(left[f], right[f]) for f in forms} if len(forms) >= 2 else {}
            cases = []
            for x, y in combinations(forms, 2):
                if guard and x[1] == y[1]:
                    continue
                row, n = outcomes(stats[x], stats[y])
                cases.append((x, y, row))
                used.update((visit, file, form) for file in (a, b) for form in (x, y))
                totals["allocations"] += n
                for i, value in enumerate(row):
                    sums[i] += n * value
                elementary.append(row)
                if "--cases" in sys.argv:
                    print("case", visit, a, b, x, y, n, display(row))
            if not cases:
                totals["excluded recording pairs"] += 1
                continue
            totals["recording pairs"] += 1
            by_day[day].append(combine(row for x, y, row in cases))
            for x, y, row in cases:
                raw_terms[day].append((x, y, (row[0]-row[1])/len(cases)))
    totals["visits"] = len({v for v, a, x in used})
    totals["recordings in visit"] = len({(v, a) for v, a, x in used})
    totals["calls"] = sum(len(visits[v][a][x]) for v, a, x in used)
    totals["clicks"] = sum(x[1] * len(visits[v][a][x]) for v, a, x in used)
    totals["form comparisons"] = len(elementary)
    totals["dates"] = len(by_day)
    print(totals)
    daily = {d: combine(pairs) for d, pairs in by_day.items()}
    print("date pairs form_comparisons C O tie reversal E")
    for d in dates:
        print(d, len(by_day.get(d, [])), len(raw_terms.get(d, [])),
              display(daily[d]) if d in daily else "-")
    if not daily:
        return 0, None, None, None, None
    estimate = combine(daily.values())
    effects = [c-o for c, o, *_ in daily.values()]
    rng = random.Random(bootstrap_seed)
    boot = sorted(
        sum(rng.choices(effects, k=len(effects))) / len(effects)
        for _ in range(20_000)
    )
    low, high = boot[500], boot[19_499]
    single_pair_dates = sum(len(pairs) == 1 for pairs in by_day.values())
    print("Date bootstrap added after scoring", "20,000 draws",
          "95% percentile E, points", f"{float(low*100):.2f}",
          f"{float(high*100):.2f}", "one-pair dates",
          f"{single_pair_dates}/{len(daily)}")
    print("Weighted by date", display(estimate))
    print("Weighted by recording pair", display(combine(v for group in by_day.values() for v in group)))
    print("Weighted by comparison", display(combine(elementary)))
    print("Weighted by allocation", display([v/totals["allocations"] for v in sums]))
    pos, neg = sum(v > 0 for v in effects), sum(v < 0 for v in effects)
    n = pos + neg
    tail = sum(comb(n, i) for i in range(pos, n + 1)) / (2**n)
    print("positive/negative/zero", pos, neg, len(daily)-n, "sign tail", tail)
    terms = Counter()
    for d, items in raw_terms.items():
        for x, y, coef in items:
            terms[d, x, y] += coef / len(by_day[d])
    p = sign_test(daily, terms)
    print("date-form randomization p", p)
    low = None
    if len(daily) > 1:
        columns = [*zip(*daily.values()), effects]
        for label, values in zip(["C", "O", "tie", "reversal", "E"], columns):
            total = sum(values)
            drop = [(total-v) / (len(values)-1) for v in values]
            print("omit date", label, float(min(drop)), float(max(drop)))
            if label == "E":
                low = min(drop)
    return len(daily), estimate[0], mean(effects), p, low


def decide(panels):
    if any(m[0] < 10 or g[0] < 5 for m, g in panels):
        return "Insufficient support"
    if any(m[1] < Q(1, 5) or m[2] < Q(1, 20) or g[2] <= 0 for m, g in panels):
        return "Failed"
    if all(m[3] <= .05 and m[4] > 0 and g[4] > 0 for m, g in panels):
        return "Candidate"
    return "Unresolved"


if __name__ == "__main__":
    results = []
    sources = [("S82R", lambda path: classify(read(path))), ("S782M", mediterranean)]
    for index, (name, load) in enumerate(sources, 1):
        print(name)
        grouped, inventory = load(Path(sys.argv[index]))
        results.append([
            evaluate(grouped, inventory, g, 192500 + 2*(index-1) + int(g))
            for g in (False, True)
        ])
    print("Joint decision", decide(results))
