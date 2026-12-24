"""Independent SAX and integer-tick check for the pinned S82R workbook."""
import hashlib
import random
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


def twice_median(values):
    x = sorted(values)
    mid = len(x) // 2
    return x[mid] + x[-mid-1]


def check(data, different_count):
    freq = Counter((d, g) for d, g, *_ in data)
    library = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for d, g, u, r, f in data:
        if freq[d, g] == 1:
            library[d, u][f][r].append(sum(g))
    pair_scores = defaultdict(list)
    signs = Counter()
    for (day, unit), forms in library.items():
        for a, b in combinations(forms, 2):
            if different_count and a[1] == b[1]:
                continue
            both = sorted(forms[a].keys() & forms[b].keys())
            for left, right in combinations(both, 2):
                x = twice_median(forms[a][left]) - twice_median(forms[a][right])
                y = twice_median(forms[b][left]) - twice_median(forms[b][right])
                sign = (x*y > 0) - (x*y < 0)
                signs[sign] += 1
                pair_scores[day, unit, left, right].append(Fraction(1+sign, 2))
    by_day = defaultdict(list)
    for key, scores in pair_scores.items():
        by_day[key[0]].append(mean(scores))
    daily = [mean(by_day[d]) for d in sorted(by_day)]
    gain = round(float(mean(daily)), 9)
    observed = (len(daily), len(pair_scores), signs[1], signs[-1], signs[0], gain)
    print("Across counts" if different_count else "Main", observed)
    expected = (29, 124, 220, 188, 4, 0.574804699) if different_count else (
        29, 130, 244, 210, 4, 0.589015365)
    if observed != expected:
        raise ValueError("Does not reproduce the original count or date mean")
    # Post hoc descriptive interval, no decision threshold.
    rng = random.Random(1882)
    values = list(map(float, daily))
    boot = sorted(sum(rng.choices(values, k=len(values))) / len(values) for _ in range(10000))
    print("Date resampling", boot[249], boot[9749], "singleton dates", sum(len(v) == 1 for v in by_day.values()))


path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != (
    "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
):
    raise SystemExit("Expected the original Results.xlsx release")
with ZipFile(path) as package:
    strings = Strings()
    with package.open("xl/sharedStrings.xml") as xml:
        parse(xml, strings)
    sheet = Sheet(strings.values)
    with package.open("xl/worksheets/sheet1.xml") as xml:
        parse(xml, sheet)
for guard in (False, True):
    check(sheet.data, guard)
