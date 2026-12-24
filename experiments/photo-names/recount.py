#!/usr/bin/env python3
"""Second count of the planned score from the words of plan.md, without names.py and without openpyxl.
Same agent, other code: raw worksheet XML, exact name shuffles by random order of labels.
Run with -I: recount.py IPI_dataset.xlsx PHOTOS.xlsx [1e-9: "within 0.1 ms" includes 0.1, or -1e-9: it does not]"""
import datetime as dt, random, re, statistics as st, sys, zipfile
import xml.etree.ElementTree as ET
from math import exp

EDGE = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-9   # intervals have two decimals, so many lie exactly 0.1 ms from the mode
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def sheets(path):
    z = zipfile.ZipFile(path)
    text = ["".join(t.text or "" for t in s.iter("{%s}t" % NS["m"])) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    rel = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    for s in ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", NS):
        t = rel[s.get(REL)].lstrip("/")
        rows = []
        for _, e in ET.iterparse(z.open(t if t.startswith("xl/") else "xl/" + t)):
            if e.tag.endswith("}row"):
                row = {}
                for c in e:
                    v = c.find("m:v", NS)
                    if v is not None and v.text:
                        row[re.match(r"[A-Z]+", c.get("r"))[0]] = text[int(v.text)] if c.get("t") == "s" else v.text
                rows.append(row); e.clear()
        yield s.get("name"), rows


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


files = {}
for fam, rows in sheets(sys.argv[1]):
    for r in rows[1:]:
        if r.get("A") in ("2015", "2016") and r.get("B") == "1st clicks":
            files.setdefault((fam, r["D"].strip()), []).append((f(r.get("E")), f(r.get("F"))))
_, ph = next(sheets(sys.argv[2]))
col = {v: k for k, v in ph[0].items()}
tails = []
for r in ph[1:]:
    if "F" in r.get(col["Part"], "").upper():
        t = dt.datetime(1899, 12, 30) + dt.timedelta(days=float(r[col["DateTime"]]))
        tails.append((t, r.get(col["IDN"], ""), r.get(col["Adults"], "")))

data = []
for (fam, name), v in files.items():
    m = re.search(r"_(20\d{6})_(\d{6})", name)
    t = dt.datetime.strptime(m[1] + m[2], "%Y%m%d%H%M%S") - dt.timedelta(hours=3) if m else dt.datetime.strptime("20" + name.split("_")[1], "%Y%m%d%H%M%S")
    near = [((x[0] - t).total_seconds(), x[1], x[2]) for x in tails if abs((x[0] - t).total_seconds()) <= 240.5]
    if len({x[1] for x in near}) != 1 or not near[0][1].isdigit() or {x[2] for x in near} != {"1"}:
        continue
    if not 29.5 <= min(a for a, _ in v if a is not None) - max(x[0] for x in near) <= 420.5:
        continue
    x = [b for _, b in v if b is not None and 2 <= b <= 6]
    if len(x) < 20:
        continue
    grid = [2 + .005 * i for i in range(801)]
    mode = max(grid, key=lambda g: sum(exp(-((g - b) / .05) ** 2 / 2) for b in x))
    if sum(abs(b - mode) <= .1 + EDGE for b in x) >= .4 * len(x):
        data.append((fam, near[0][1], t.date(), mode))


def score(lab):
    day, err = {}, []
    for i, (fam, who, d, m) in enumerate(data):
        ref = {}
        for j, (g, _, e, n) in enumerate(data):
            if g == fam and e != d:
                ref.setdefault(lab[j], []).append(n)
        if lab[i] in ref and len(ref) > 1:
            dist = {w: abs(m - st.median(v)) for w, v in ref.items()}
            best = [w for w in dist if dist[w] <= min(dist.values()) + 1e-9]
            day.setdefault((fam, who, d), []).append((lab[i] in best) / len(best)); err.append(dist[lab[i]])
    return st.mean(st.mean(v) for v in day.values()), len(day), len(err), st.median(err)


true = [r[1] for r in data]
obs = score(true)
print("within 0.1 ms includes 0.1" if EDGE > 0 else "within 0.1 ms leaves 0.1 out")
print("named and past the gate", len(data), "| scored", obs[2], "| whale-days", obs[1], "| right %.3f" % obs[0], "| middle error %.4f" % obs[3])
random.seed(3); up = 0; n = 2000
grp = {}
for r in data:
    grp.setdefault((r[0], r[2].year), {}).setdefault((r[1], r[2]), None)
for _ in range(n):
    new = {}
    for g, bl in grp.items():
        names = [b[0] for b in bl]; random.shuffle(names)
        new.update({(g[0],) + b: w for b, w in zip(bl, names)})
    up += score([new[r[0], r[1], r[2]] for r in data])[0] >= obs[0] - 1e-12
print("p %.4f" % ((up + 1) / (n + 1)))
