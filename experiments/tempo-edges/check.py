"""Rebuild the ranks by form using integer ticks and SAX, adapted from #1882 and #1899."""
import hashlib
import csv
from datetime import date, timedelta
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
            day = date(1899, 12, 30) + timedelta(days=int(self.row["AX"]))
            if min(gaps) > 0 and self.row["B"] and self.row["AU"] and 2005 <= day.year <= 2012:
                self.data.append((day, "Dominica", gaps, self.row["AU"], self.row["B"], (name, n)))


def twice_median(values):
    x = sorted(values)
    mid = len(x) // 2
    return x[mid] + x[-mid-1]



def med(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
    ):
        raise ValueError("Unexpected med.csv")
    out = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        data = csv.reader(stream)
        head = next(data)
        for cells in data:
            row = dict(zip(head, cells))
            n = int(row["nclicks"])
            if n not in range(3, 11) or not all(row[field] for field in ("loc", "grpvar", "file", "codatype")):
                continue
            day = date(int(row["year"]), int(row["month"]), int(row["day"]))
            x = tuple(Fraction(row["ICI"+str(i)])*10**9 for i in range(1, n))
            if any(g.denominator != 1 for g in x):
                raise ValueError("Fractional nanosecond")
            if min(x) > 0:
                out.append((day, row["loc"], tuple(map(int, x)), row["grpvar"],
                            row["file"], (row["codatype"], n)))
    return out


def caribbean(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
    ):
        raise ValueError("Unexpected Results.xlsx")
    with ZipFile(path) as package:
        strings = Strings()
        with package.open("xl/sharedStrings.xml") as xml:
            parse(xml, strings)
        sheet = Sheet(strings.values)
        with package.open("xl/worksheets/sheet1.xml") as xml:
            parse(xml, sheet)
    return sheet.data


def recalculate(records):
    counts = Counter(r[:3] for r in records)
    book = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for day, area, gaps, unit, name, form in records:
        if counts[day, area, gaps] == 1:
            book[day, area, unit][form][name].append(gaps)
    out = {}
    for visit, types in book.items():
        for u, v in combinations(sorted(types), 2):
            for a, b in combinations(sorted(types[u].keys() & types[v].keys()), 2):
                def shifts(form):
                    def values(file):
                        rows = [(sum(g), g[0], g[-1], sum(g)-g[0]-g[-1]) for g in types[form][file]]
                        return [twice_median(z) for z in zip(*rows)]
                    return [x-y for x, y in zip(values(a), values(b))]
                left, right = shifts(u), shifts(v)
                def concordance(i, j):
                    product = left[i]*right[j]
                    return Fraction(1, 2) if product == 0 else int(product > 0)
                out[visit, a, b, u, v] = (concordance(0, 0), concordance(1, 1), concordance(2, 2),
                                           concordance(1, 2), concordance(2, 1), concordance(3, 3))
    return out


def recount(data, mode):
    # Reconstruct the three estimates directly as sums over weighted form pairs.
    cases = {}
    for k, (whole, first, last, a, b, middle) in data.items():
        n, m = k[-2][1], k[-1][1]
        if (mode == "different" and n == m) or (mode == "interior" and min(n, m) < 4):
            continue
        cases[k] = (whole, first, last, Fraction(a+b, 2), last-first)
        if mode == "interior":
            cases[k] += (middle,)
    pair_sizes = Counter(key[:3] for key in cases)
    days = Counter(key[0][0] for key in pair_sizes)
    totals = defaultdict(Counter)
    for key, row in cases.items():
        d = key[0][0]
        for i, value in enumerate(row):
            totals["forms"][i] += Fraction(value, len(cases))
            totals["pairs"][i] += Fraction(value, len(pair_sizes)*pair_sizes[key[:3]])
            totals[d][i] += Fraction(value, days[d]*pair_sizes[key[:3]])
    for i in range(len(row)):
        s = sum(totals[d][i] for d in days)
        deleted = [(s-totals[d][i])/(len(days)-1) for d in days]
        totals["dates"][i] = s/len(days)
        totals["low"][i] = min(deleted)
        totals["high"][i] = max(deleted)
    print(mode, len(days), len(pair_sizes), len(cases))
    for key in ("dates", "pairs", "forms", "low", "high"):
        print(key.upper(), " ".join(f"{float(totals[key][i]):.9f}" for i in range(len(row))))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from run import catalogue, compare
    for name, read, file in zip(("S782M", "S82R"), (med, caribbean), sys.argv[1:], strict=True):
        independent = recalculate(read(Path(file)))
        visits, _ = catalogue(Path(file), name)
        if independent != compare(visits):
            raise ValueError("Comparison key or score differs")
        print(name, len(independent), "comparison keys and scores agree")
        for mode in ("all", "different", "interior"):
            recount(independent, mode)
