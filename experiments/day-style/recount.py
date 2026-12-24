"""Recount of the main number of plan.md, written from its text and sharing no code with day_style.py.

  python3 -I recount.py PACIFIC.csv CARIBBEAN.xlsx MEDITERRANEAN.csv
"""
import csv, datetime as dt, math, random, sys
import xml.etree.ElementTree as ET
import zipfile

calls = []                                             # sea, group, day number, year, gaps


def add(sea, group, date, n, cells):
    g = [float(c or 0) for c in cells]
    if 3 <= n <= 10 and all(x > 0 for x in g[:n - 1]) and all(x <= 0 for x in g[n - 1:]):
        calls.append((sea, group, date, g[:n - 1]))


for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    if r["clan_name"] != "#N/A" and len(r["date"]) == 10:
        add("P", r["clan_name"] + "|" + r["loc"], dt.date(*map(int, r["date"].split("-"))), int(r["nclicks"]), [r["ICI%d" % i] for i in range(1, 31)])

z = zipfile.ZipFile(sys.argv[2])
N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
words = ["".join(t.text or "" for t in si.iter(N + "t")) for si in ET.parse(z.open("xl/sharedStrings.xml")).getroot()]
names = None
for row in ET.parse(z.open("xl/worksheets/sheet2.xml")).getroot().iter(N + "row"):
    got = {}
    for c in row:
        v = c.find(N + "v")
        if v is not None:
            got["".join(ch for ch in c.get("r") if ch.isalpha())] = words[int(v.text)] if c.get("t") == "s" else v.text
    if names is None:
        names = got
        continue
    rec = {names[k]: v for k, v in got.items() if k in names}
    if rec.get("FVUnit", "UNK") != "UNK":
        add("C", rec["FVUnit"], dt.date(*(int(float(rec[k])) for k in ("Year", "Month", "Day"))), int(float(rec["NumClicks"])), [rec.get("ICI%d" % i) for i in range(1, 41)])

for r in csv.DictReader(open(sys.argv[3], encoding="utf-8-sig")):
    if r["loc"] == "HEL" and r["socunit"] and "UNK" not in r["socunit"] and r["dialectname"] != "NA":
        add("G", r["socunit"] + "|" + r["dialectname"], dt.date(int(r["year"]), int(r["month"]), int(r["day"])), int(r["nclicks"]), [r["ICI%d" % i] for i in range(1, 10)])

kept, day = {}, {}
for sea, group, date, g in calls:
    twins = kept.setdefault((sea, date, len(g)), [])
    if not any(max(abs(a - b) for a, b in zip(g, t)) <= .002 for t in twins):
        twins.append(g)
        day.setdefault((sea, group), {}).setdefault(date, {}).setdefault(len(g) + 1, []).append(math.log(g[-1] * (len(g) - 1) / sum(g[:-1])))

blocks = []
for (sea, group), by in day.items():
    run = None
    for date in sorted(by):
        new = run is None or ((date - run[-1][0]).days > 2 if sea == "P" else date.year != run[-1][0].year)
        if new:
            run = []
            blocks.append((sea, run))
        run.append((date, by[date]))

cells = []                                             # sea, length, list of [block, day, value]
for sea in "PCG":
    for n in range(3, 11):
        got = []
        for k, (s, run) in enumerate(blocks):
            have = [(j, sum(d[n]) / len(d[n]), len(d[n])) for j, (_, d) in enumerate(run) if s == sea and len(d.get(n, ())) >= 3]
            if len(have) > 1:
                m = sum(a for _, a, _ in have) / len(have)
                got.append([(k, j, (a - m) * c / (c + 4)) for j, a, c in have])
        if got:
            rms = math.sqrt(sum(v * v for t in got for _, _, v in t) / sum(map(len, got)))
            cells.append((n, [[(k, j, v / rms) for k, j, v in t] for t in got]))


def link(shuffle=None, near=False, seas="PCG"):
    val = {}
    for n, groups in cells:
        for t in groups:
            if blocks[t[0][0]][0] in seas:
                v = [x for _, _, x in t]
                if shuffle:
                    shuffle.shuffle(v)
                for (k, j, _), x in zip(t, v):
                    val.setdefault((k, j), {})[n] = x
    top = low = 0
    used = set()
    for key, d in val.items():
        for p in d:
            for q in d:
                if (q - p == 1) if near else (q - p >= 2):
                    top += d[p] * d[q]
                    low += (d[p] ** 2 + d[q] ** 2) / 2
                    used.add(key)
    return top / low, len(used), len({k for k, _ in used})


rng = random.Random(5)
for name, kw in (("all seas", {}), ("Pacific", {"seas": "P"}), ("Caribbean and Greece", {"seas": "CG"}), ("one click apart", {"near": True})):
    r, days, nb = link(**kw)
    p = (1 + sum(abs(link(rng, **kw)[0]) >= abs(r) - 1e-12 for _ in range(1999))) / 2000
    print(f"{name}: link {r:+.4f}, p {p:.4f}, days {days}, blocks {nb}")
