"""Same-day recording ranks. The workbook reader is adapted from #1899."""
import csv
import hashlib
import random
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from statistics import mean, median
from zipfile import ZipFile

PICKS = {2014: "sw106a sw114b sw119a", 2015: "sw061b sw078a sw085a sw090a sw091b sw097a sw100b",
         2016: "sw103a sw115b sw133b sw134a"}
TAGS = {t: date(y, 1, 1)+timedelta(days=int(t[2:5])-1) for y, s in PICKS.items() for t in s.split()}
MED = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
TAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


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



def load(root, panel):
    if panel == "historical":
        rows = read(root/"S82R/Results.xlsx")
    else:
        name, digest = (("S782M/med.csv", MED) if panel == "Med" else ("S19A/roles.csv", TAG))
        path = root/name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        with path.open(encoding="utf-8-sig", newline="") as src:
            rows = list(csv.DictReader(src))
    copies = defaultdict(list)
    dates = set()
    stats = Counter()
    for row in rows:
        stats["rows"] += 1
        if panel == "Med":
            area, group, rec, label = (row[k] for k in ("loc", "grpvar", "file", "codatype"))
            try:
                d = date(*(int(row[k]) for k in ("year", "month", "day")))
            except ValueError:
                stats["invalid day"] += 1
                continue
        elif panel == "historical":
            key = Decimal(row.get("codaNUM2018") or 0)
            if key % 1 or not 1 <= key <= 4930:
                stats["off panel"] += 1
                continue
            num = Decimal(row["Date"])
            d = date(1899, 12, 30)+timedelta(days=int(num))
            assert not num % 1 and 2005 <= d.year <= 2012
            area, group, rec = "Dominica", row["Unit"], row["REC"]
            codes = row.get("ELKI2name", "").split()
            label = codes[-1] if codes and codes[-1].upper() != "NOISE" else ""
        else:
            area = row["Tag"]
            if area not in TAGS:
                stats["off panel"] += 1
                continue
            d = TAGS[area]
            group, rec, label = (row[k] for k in ("Unit", "REC", "guy_coda_type"))
        dates.add(d)
        if not all((area, group, rec, label)):
            stats["metadata"] += 1
            continue
        count = Decimal(row["nclicks" if panel == "Med" else "nClicks"])
        if count % 1 or not 3 <= count <= 10:
            stats["length"] += 1
            continue
        n = int(count)
        gaps = tuple(Decimal(row.get(f"ICI{j}") or 0) for j in range(1, n))
        if panel != "Med":
            gaps = tuple(x.quantize(Decimal("0.0000001")) for x in gaps)
        if not all(x.is_finite() and x > 0 for x in gaps):
            stats["invalid"] += 1
            continue
        copies[d, area, gaps].append((group, rec, (label, n)))
    visits = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for (d, area, gaps), hits in copies.items():
        if len(hits) != 1:
            stats["duplicate"] += len(hits)
            continue
        group, rec, form = hits[0]
        visits[d, area, group][rec][form].append(sum(gaps))
        stats["calls"] += 1
        stats["clicks"] += len(gaps)+1
    print(panel, stats, "groups", len(visits), "recordings", sum(map(len, visits.values())),
          "file pairs", sum(len(x)*(len(x)-1)//2 for x in visits.values()), "dates", len(dates))
    return visits, dates


def trim(x):
    k = len(x)//5
    return mean(sorted(x)[k:len(x)-k])


def measure(visits, center, guard):
    scores, selected = defaultdict(list), set()
    for visit, library in sorted(visits.items()):
        values = {f: {k: center(x) for k, x in forms.items()} for f, forms in library.items()}
        for a, b in combinations(sorted(values), 2):
            forms = sorted(values[a].keys() & values[b].keys())
            diff = {x: values[a][x]-values[b][x] for x in forms}
            for x, y in combinations(forms, 2):
                if guard and x[1] == y[1]:
                    continue
                sign = diff[x]*diff[y]
                v = 0.5 if not sign else int(sign > 0)
                scores[visit, a, b].append(v)
                selected.update((visit, f, z) for z in (x, y) for f in (a, b))
                if "--cases" in sys.argv:
                    print("case", visit, a, b, x, y, v)
    cells = [visits[g][f][z] for g, f, z in selected]
    print("contributing calls", sum(map(len, cells)), "clicks",
          sum(len(visits[g][f][z])*z[1] for g, f, z in selected))
    return scores


def daily(scores):
    # Numerator and denominator on a single date for each weighting.
    files, pairs, flat = (defaultdict(list) for _ in range(3))
    for (visit, a, b), vals in scores.items():
        p = mean(vals)
        pairs[visit[0]].append(p)
        flat[visit[0]].extend(vals)
        for f in (a, b):
            files[visit, f].append(p)
    rec = defaultdict(list)
    for (visit, f), values in files.items():
        rec[visit[0]].append(mean(values))
    return {d: [(mean(pairs[d]), 1), (sum(rec[d]), len(rec[d])),
                (sum(pairs[d]), len(pairs[d])), (sum(v), len(v)), (mean(v), 1)]
            for d, v in sorted(flat.items())}


def ratio(items):
    return sum(a for a, b in items)/sum(b for a, b in items)


def analyze(scores, inventory, verbose, later):
    rows = daily(scores)
    points = Counter(x for vals in scores.values() for x in vals)
    print("dates", len(rows), "pairs", len(scores), "comparisons", points.total(),
          "agree opposite tied", points[1], points[0], points[0.5])
    if not rows:
        return
    if verbose:
        for d in sorted(inventory):
            print("day", d, *(f"{a:.6f}/{b}" for a, b in rows.get(d, [])))
        for single in (True, False):
            sub = [z[0][0] for z in rows.values() if (z[2][1] == 1) == single]
            print("singleton" if single else "multiple", len(sub), mean(sub) if sub else "-")
        if later:
            blocks = defaultdict(list)
            for d, z in rows.items():
                k = str(d)
                if k != "2015-04-01":
                    blocks[{"2015-04-10": "2015-04-07", "2016-05-13": "2016-05-12"}.get(k, k)].append(z[0][0])
            if blocks:
                print("nearby blocks", len(blocks), mean(mean(v) for v in blocks.values()))
    n = len(rows)
    rng = random.Random(1882)
    weights = ["date", "recording", "pair", "comparison", "date-flat"]
    columns = list(zip(*rows.values()))
    boot = [[] for _ in weights]
    if verbose:
        for _ in range(10000):
            sample = [rng.randrange(n) for j in range(n)]
            for series, record in zip(columns, boot):
                record.append(ratio([series[i] for i in sample]))
    for name, values, sims in zip(weights, columns, boot):
        est = ratio(values)
        w = [b for _, b in values]
        effective = sum(w)**2/sum(v*v for v in w)
        line = [name, sum(w), f"{est:.9f}", "effective", f"{effective:.3f}"]
        if n > 1:
            lo = sorted((ratio(values[:i]+values[i+1:]), d) for i, d in enumerate(rows))
            line.extend(["omit", *lo[0], *lo[-1]])
        if sims:
            sims.sort()
            line.extend(["resample", sims[249], sims[9749]])
        print(*line)


if __name__ == "__main__":
    for panel in ("later", "Med", "historical"):
        visits, inventory = load(Path(sys.argv[1]), panel)
        for center in (median, mean, trim):
            for guard in (False, True):
                print("panel", panel, center.__name__, int(guard))
                cases = measure(visits, center, guard)
                analyze(cases, inventory, center == median, panel == "later")
