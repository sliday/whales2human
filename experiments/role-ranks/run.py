"""Rebuild the role-labelled samples from the pinned external inputs."""
from collections import Counter, defaultdict, namedtuple
import csv
from datetime import date, timedelta
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean, median
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import xlrd


def verified(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check input version of {path.name}")
    return path


tags = {2014: "sw106a sw114b sw119a", 2015: "sw061b sw078a sw085a sw090a sw091b sw097a sw100b",
        2016: "sw103a sw115b sw133a sw134a", 2018: "sw140b sw143a"}
days = {t: date(y, 1, 1) + timedelta(days=int(t[2:5])-1) for y, s in tags.items() for t in s.split()}
Call = namedtuple("Call", "day unit rec row role start span n shape label")
root = Path(sys.argv[1])
stats = defaultdict(Counter)
pool = defaultdict(list)


def tick(x):
    return round(D(str(x))*10**7)


def enter(src, day, unit, rec, index, role, start, n, gaps, label=""):
    if not (3 <= n <= 10 and unit and rec) or (src == "S19A" and not label):
        stats[src]["metadata or count"] += 1
        return
    g = [tick(x) for x in gaps]
    if len(g) != n-1 or min(g) <= 0:
        stats[src]["gaps"] += 1
        return
    shape = tuple(2*x >= 3*median(g[:j]+g[j+1:]) for j, x in enumerate(g))
    call = Call(day, unit, rec, index, role, start, sum(g), n, shape, label)
    pool[src, day, tuple(g)].append(call)


def tags_and_sheets():
    src = "S19A"
    table = verified(root/src/"roles.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with table.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            stats[src]["rows"] += 1
            t = r["Tag"]
            if t not in days:
                stats[src]["off panel"] += 1
                continue
            w = int(r["Whale"] or 0)
            ok = (w == 1 and r["Focal"] == "1.0") or (w > 1 and r["Focal"] == "0.0")
            n = int(r["nClicks"])
            enter(src, days[t], r["Unit"], r["REC"], i, w if ok else 0, tick(r["TsTo"]), n,
                  (r.get("ICI"+str(j)) or 0 for j in range(1, n)), r["guy_coda_type"])
    src = "S04"
    manifest = Path("experiments/inputs.sha256").read_text(encoding="utf-8")
    rows = sorted(s for s in manifest.splitlines() if "  S04/" in s and s.endswith(".xls"))
    digest = sha256(("\n".join(rows) + "\n").encode()).hexdigest()
    if len(rows) != 27 or digest != "31d2cf60bea1a9126b5db85d24fadb79bc371c70f48be9350a849ca5fc216f8a":
        raise ValueError("Check the S04 workbook list")
    sheets = [s.split() for s in rows]
    for h, name in sheets:
        path = verified(root/name, h)
        rec = path.stem
        t = rec[:6]
        clip = int(rec.split("_")[-1])
        ws = xlrd.open_workbook(str(path)).sheet_by_name("Sheet1")
        stats[src]["rows"] += ws.nrows-1
        if t not in days or clip in ({7, 8, 27, 28, 30, 31, 33, 36, 38} if t == "sw140b" else {8}):
            stats[src]["off panel"] += ws.nrows-1
            continue
        stats[src]["sheets"] += 1
        for i in range(1, ws.nrows):
            count, focal, _, _, *cells = ws.row_values(i)
            n = int(count)
            times = [D(str(x)) for x in cells[:n]]
            assert n == count and len(times) == n
            enter(src, days[t], t, rec, i+1, {0: 2, 1: 1}.get(focal, 0), tick(times[0]), n,
                  (b-a for a, b in zip(times, times[1:])))


def clean():
    result = []
    for (src, day, gaps), group in pool.items():
        call = group[0]
        if len(group) != 1:
            stats[src]["duplicates"] += len(group)
        elif not call.role:
            stats[src]["unassigned"] += 1
        else:
            stats[src]["calls"] += 1
            stats[src]["clicks"] += call.n
            result.append(call)
    for src, counts in stats.items():
        print(src, counts, "dates", len({d for s, d, g in pool if s == src}))
    return sorted(result)

def historical():
    src = "S82R"
    path = verified(root/src/"Results.xlsx", "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29")
    with ZipFile(path) as book:
        strings = ["".join(node.itertext()) for node in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        with book.open("xl/worksheets/sheet1.xml") as f:
            for _, element in ET.iterparse(f):
                if not element.tag.endswith("}row"):
                    continue
                cells = {}
                for x in element:
                    v = x.findtext("{*}v")
                    if v is not None:
                        cells[x.get("r").rstrip("0123456789")] = strings[int(v)] if x.get("t") == "s" else v
                i = int(element.get("r"))
                element.clear()
                if i == 1:
                    titles = cells
                    continue
                r = {titles[k]: v for k, v in cells.items() if k in titles}
                key = D(r.get("codaNUM2018") or 0)
                if key % 1 or not 1 <= key <= 4930:
                    stats[src]["other keys"] += 1
                    continue
                stats[src]["rows"] += 1
                serial = D(r["Date"])
                d = date(1899, 12, 30) + timedelta(days=int(serial))
                assert serial % 1 == 0 and 2005 <= d.year <= 2012
                code = r.get("IDN", "")
                n = int(r["nClicks"])
                enter(src, d, r.get("Unit"), r.get("REC"), i, int(code) if code.isdecimal() else 0,
                      None, n, (r.get("ICI"+str(j)) or 0 for j in range(1, n)))

def compare(calls, center, forms, guard):
    sessions = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(list))))
    for c in calls:
        old = c.day.year < 2014
        if forms == "parent" and (old or c.day.year == 2018 or c.rec.startswith("sw133a")):
            continue
        role = c.role if old else min(2, c.role)
        shape = {"parent": c.label, "relative": c.shape, "count": None}[forms]
        sessions[c.day, c.unit][c.rec][role][c.n, shape].append(c)
    dayscores = defaultdict(list)
    used = set()
    tests = Counter()
    for (d, unit), files in sorted(sessions.items()):
        for a, b in combinations(sorted(files), 2):
            tests["possible"] += 1
            both = sorted(files[a].keys() & files[b].keys())
            roles = product(both, repeat=2) if d.year < 2014 else [(1, 2)]
            scores = []

            def changes(role):
                left, right = files[a][role], files[b][role]
                for k in sorted(left.keys() & right.keys()):
                    diff = center(c.span for c in left[k])-center(c.span for c in right[k])
                    yield k, diff, left[k]+right[k]

            for x, y in roles:
                if x == y:
                    continue
                for (u, p, cx), (v, q, cy) in product(changes(x), changes(y)):
                    if u == v or (guard and u[0] == v[0]):
                        continue
                    score = 0.5 if not p*q else int(p*q > 0)
                    scores.append(score)
                    used.update(cx+cy)
                    if "--cases" in sys.argv:
                        print("case", d, a, b, x, y, u, v, p, q, score)
            if scores:
                dayscores[d].append(scores)
    print(forms, center.__name__, "guard", int(guard), tests, "used", len(used), sum(c.n for c in used))
    for region, include in [("all", lambda y: True), ("older", lambda y: y < 2014),
                            ("tags", lambda y: 2014 <= y <= 2016), ("May", lambda y: y == 2018),
                            ("added years", lambda y: y < 2014 or y == 2018)]:
        daily, pairs, raw = [], [], []
        for d, lists in dayscores.items():
            if not include(d.year):
                continue
            means = [mean(ls) for ls in lists]
            daily.append(mean(means))
            pairs.extend(means)
            raw.extend(z for ls in lists for z in ls)
            if region == "all" and center == median and forms == "relative":
                print("day", d, len(lists), sum(map(len, lists)), "%.9f" % daily[-1])
        if not daily:
            print(region, "empty")
            continue
        omit = [mean(daily[:j]+daily[j+1:]) for j in range(len(daily)) if len(daily) > 1]
        print(region, len(daily), len(pairs), len(raw), Counter(raw),
              *("%.9f" % x for x in (mean(daily), mean(pairs), mean(raw))),
              "omit", min(omit, default=None), max(omit, default=None))


tags_and_sheets()
historical()
calls = clean()
for center in (median, mean):
    for guard in (False, True):
        compare(calls, center, "relative", guard)
compare(calls, median, "count", False)
compare(calls, median, "parent", False)
