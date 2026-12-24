"""Independent form-first recount. The SAX workbook reader follows #1899."""
import csv
from datetime import date, timedelta
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean
from xml.sax import parse
from xml.sax.handler import ContentHandler
from zipfile import ZipFile


class Strings(ContentHandler):
    def __init__(self):
        super().__init__()
        self.values = []

    def startElement(self, name, attrs):
        if name == "si":
            self.value = []

    def characters(self, token):
        if hasattr(self, "value"):
            self.value.append(token)

    def endElement(self, name):
        if name == "si":
            self.values.append("".join(self.value))
            del self.value


class Sheet(ContentHandler):
    """Read A key, B recording, C count, E:M gaps, AT type, AU unit and AX date."""
    def __init__(self, lookup):
        super().__init__()
        self.lookup = lookup
        self.data = []
        self.buffer = None

    def startElement(self, name, attrs):
        if name == "row":
            self.row = {}
        elif name == "c":
            self.column = attrs["r"].rstrip("0123456789")
            self.indexed = attrs.get("t") == "s"
        elif name == "v":
            self.buffer = []

    def characters(self, token):
        if self.buffer is not None:
            self.buffer.append(token)

    def endElement(self, name):
        if name == "v":
            v = "".join(self.buffer)
            self.row[self.column] = self.lookup[int(v)] if self.indexed else v
            self.buffer = None
        if name == "row":
            if self.row.get("A") == "codaNUM2018":
                assert [self.row[k] for k in ("AT", "AU", "AX")] == ["ELKI2name", "Unit", "Date"]
                return
            if not 1 <= int(self.row.get("A", 0)) <= 4930:
                return
            n = int(self.row["C"])
            name = self.row["AT"].split()[-1]
            if n not in range(3, 11) or name.casefold() == "noise":
                return
            gaps = tuple(round(Fraction(self.row[k])*10**7) for k in "EFGHIJKLM"[:n-1])
            if min(gaps) > 0:
                self.data.append((int(self.row["AX"]), gaps, self.row["AU"], self.row["B"], (name, n)))


def content(name, digest):
    path = Path(sys.argv[1])/name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    return path


def sources():
    later = content("S19A/roles.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    data = []
    with later.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    tags = Counter(row["Tag"] for row in rows)
    preferred = {}
    for tag in sorted(tags, key=lambda t: (-tags[t], t)):
        preferred.setdefault(tag[:5], tag)
    assert len(preferred) == 14
    for r in rows:
        tag = r["Tag"]
        if tag != preferred[tag[:5]]:
            continue
        d = date(int(r["Date"][-4:]), 1, 1)+timedelta(days=int(tag[2:5])-1)
        n = int(r["nClicks"])
        if 3 <= n <= 10 and r["guy_coda_type"] and r["REC"] and r["Unit"]:
            gaps = tuple(round(Fraction(r[f"ICI{k}"])*10**7) for k in range(1, n))
            if min(gaps) > 0:
                data.append((d, tag, r["Unit"], r["REC"], (r["guy_coda_type"], n), gaps))
    yield "later", data

    med = content("S782M/med.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71")
    data = []
    with med.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            n = int(r["nclicks"])
            if n not in range(3, 11) or not all(r[k] for k in ("loc", "grpvar", "file", "codatype")):
                continue
            try:
                d = date(int(r["year"]), int(r["month"]), int(r["day"]))
                gaps = tuple(Fraction(r[f"ICI{j}"]) for j in range(1, n))
            except ValueError:
                continue
            if min(gaps) > 0:
                data.append((d, r["loc"], r["grpvar"], r["file"], (r["codatype"], n), gaps))
    yield "Med", data

    excel = content("S82R/Results.xlsx", "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29")
    with ZipFile(excel) as z:
        texts = Strings()
        parse(z.open("xl/sharedStrings.xml"), texts)
        cells = Sheet(texts.values)
        parse(z.open("xl/worksheets/sheet1.xml"), cells)
    yield "historical", [(date(1899, 12, 30)+timedelta(days=d), "Dominica", u, f, form, gaps)
                         for d, gaps, u, f, form in cells.data]


def center(values, kind):
    a = sorted(values)
    k = len(a)//2
    if kind == "median":
        return Fraction(a[k]+a[-1-k], 2)
    if kind == "trim" and len(a) >= 5:
        a = a[len(a)//5:-(len(a)//5)]
    return Fraction(sum(a), len(a))


def solve(data, kind, guard):
    copies = Counter((d, region, gaps) for d, region, _, _, _, gaps in data)
    cells = defaultdict(lambda: defaultdict(list))
    for d, region, u, rec, label, gaps in data:
        if copies[d, region, gaps] == 1:
            cells[(d, region, u), label][rec].append(sum(gaps))
    signs = defaultdict(dict)
    for (visit, label), files in cells.items():
        for a, b in combinations(sorted(files), 2):
            delta = center(files[a], kind)-center(files[b], kind)
            signs[visit, a, b][label] = (delta > 0)-(delta < 0)
    ledger = {}
    for (v, a, b), direction in sorted(signs.items()):
        for x, y in combinations(sorted(direction), 2):
            if guard and x[1] == y[1]:
                continue
            score = Fraction(1+direction[x]*direction[y], 2)
            ledger[v, a, b, x, y] = score
            if "--cases" in sys.argv:
                print("case", v, a, b, x, y, float(score) if score == Fraction(1, 2) else int(score))
    per_pair, per_day = defaultdict(list), defaultdict(list)
    for (v, a, b, x, y), z in ledger.items():
        per_pair[v, a, b].append(z)
        per_day[v[0]].append(z)
    by_tag, balanced = defaultdict(list), defaultdict(list)
    for (v, a, b), values in per_pair.items():
        for rec in (a, b):
            by_tag[v, rec].append(mean(values))
        balanced[v[0]].append(mean(values))
    groups = [balanced, by_tag, per_pair, {"all": list(ledger.values())}, per_day]
    print(kind, int(guard), len(per_day), len(per_pair), len(ledger),
          *(f"{float(mean(mean(v) for v in g.values())):.9f}" for g in groups))


for name, records in sources():
    print(name)
    for method in ("median", "mean", "trim"):
        for different in (False, True):
            solve(records, method, different)
