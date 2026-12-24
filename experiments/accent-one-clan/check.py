"""Second program, standard library only, no shared code. Usage: python3 -I experiments/accent-one-clan/check.py S28V.xlsx

It takes every way to deal the dates of a family into halves as families.py does (first, third ... against second, fourth ...)
and gives the mean of 300 random deals of its own generator.
"""
import hashlib
import itertools
import math
import random
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict

raw = open(sys.argv[1], "rb").read()
digest = hashlib.sha256(raw).hexdigest()
print("SHA-256", digest)
if digest != "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8":
    sys.exit("unexpected S28V version")
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
box = zipfile.ZipFile(sys.argv[1])
shared = ["".join(t.text or "" for t in e.iter(NS + "t")) for e in ET.fromstring(box.read("xl/sharedStrings.xml"))]
links = {e.get("Id"): e.get("Target") for e in ET.fromstring(box.read("xl/_rels/workbook.xml.rels"))}
sheet = next(links[e.get(REL)] for e in ET.fromstring(box.read("xl/workbook.xml")).iter(NS + "sheet") if e.get("name") == "FULL")


def column(ref):
    n = 0
    for ch in ref:
        if ch.isalpha():
            n = 26 * n + ord(ch) - 64
    return n


rows, head = [], None
for _, e in ET.iterparse(box.open("xl/" + sheet.lstrip("/").removeprefix("xl/"))):
    if e.tag != NS + "row":
        continue
    cells = {}
    for c in e:
        v = c.find(NS + "v")
        if v is not None and v.text is not None:
            cells[column(c.get("r"))] = shared[int(v.text)] if c.get("t") == "s" else v.text
        elif c.get("t") == "inlineStr":
            cells[column(c.get("r"))] = "".join(t.text or "" for t in c.iter(NS + "t"))
    e.clear()
    if head is None:
        head = {name: k for k, name in cells.items()}
    else:
        rows.append(cells)
SEVEN = ["5", "15", "16", "4", "K", "P", "X"]
NEW = ["21", "22", "6", "H", "3", "EE"]
calls = defaultdict(list)
for r in rows:
    unit = r.get(head["FVUnit"], "")
    unit = unit[:-2] if unit.endswith(".0") else unit
    n = int(float(r.get(head["NumClicks"], 0)))
    if unit not in SEVEN + NEW or not 4 <= n <= 10:
        continue
    gaps = [float(r.get(head[f"ICI{i}"], 0)) for i in range(1, n)]
    if min(gaps) > 0:
        day = tuple(int(float(r[head[k]])) for k in ("Year", "Month", "Day"))
        calls[unit, day, n].append(math.log(sum(gaps) / len(gaps)))
everyone = {k: sum(v) / len(v) for k, v in calls.items() if len(v) >= 3}
value = {k: v for k, v in everyone.items() if k[0] in SEVEN}
print("calls", sum(len(calls[k]) for k in value), "dates", len({k[:2] for k in value}))
days = {u: sorted({k[1] for k in value if k[0] == u}) for u in SEVEN}


def half(chosen):
    out = {}
    for n in range(4, 11):
        got = {}
        for u in SEVEN:
            v = [value[u, d, n] for d in chosen[u] if (u, d, n) in value]
            if v:
                got[u] = sum(v) / len(v)
        mean = sum(got.values()) / len(got) if got else 0
        for u, v in got.items():
            out[u, n] = v - mean
    return out


orders = list(itertools.permutations(SEVEN))
total = dict.fromkeys(orders, 0.0)
random.seed(20261224)
DEALS = 300
for _ in range(DEALS):
    one, two = {}, {}
    for u in SEVEN:
        d = random.sample(days[u], len(days[u]))
        one[u], two[u] = d[::2], d[1::2]
    a, b = half(one), half(two)
    # sums for every pair (family in half A, family in half B)
    part = {}
    for u in SEVEN:
        for w in SEVEN:
            xy = xx = yy = 0.0
            for i in range(4, 11):
                for j in range(4, 11):
                    if i != j and (u, i) in a and (w, j) in b:
                        xy, xx, yy = xy + a[u, i] * b[w, j], xx + a[u, i] ** 2, yy + b[w, j] ** 2
            part[u, w] = xy, xx, yy
    for o in orders:
        s = [sum(part[u, w][k] for u, w in zip(SEVEN, o)) for k in range(3)]
        total[o] += s[0] / math.sqrt(s[1] * s[2])
true = total[tuple(SEVEN)]
print(f"speed r {true / DEALS:+.2f}, one-sided p {sum(v >= true - 1e-9 for v in total.values()) / len(orders):.4f}")
keep = [o for o in orders if set(o[:3]) == {"5", "15", "16"}]
print(f"orders that keep 5, 15 and 16 together: {len(keep)}, links {min(total[o] for o in keep) / DEALS:+.2f} to {max(total[o] for o in keep) / DEALS:+.2f}")
print(f"highest link of the other {len(orders) - len(keep)} orders: {max(v for o, v in total.items() if o not in keep) / DEALS:+.2f}")
print(f"share of the {len(keep)} orders with a link at least as high as the true one: {sum(total[o] >= true - 1e-9 for o in keep) / len(keep):.2f}")

def level(names, n):
    """Mean of the family means, each the mean of its dates."""
    fam = []
    for u in names:
        v = [m for (w, _, k), m in value.items() if w == u and k == n]
        if v:
            fam.append(sum(v) / len(v))
    return sum(fam) / len(fam)


for u in NEW:
    top = bottom = 0.0
    for (w, _, n), m in everyone.items():
        if w == u and n <= 8:
            fast, slow = level(SEVEN[:3], n), level(SEVEN[3:], n)
            top, bottom = top + m - fast, bottom + slow - fast
    print(f"place of {u}: {2 * top / bottom - 1:+.2f}")
