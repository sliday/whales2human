"""Independent integer-tick and ordered-call check for the two pinned releases."""
import csv
import hashlib
import random
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import date, timedelta
from fractions import Fraction
from itertools import combinations, permutations
from pathlib import Path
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
                day = date(1899, 12, 30) + timedelta(days=int(self.row["AX"]))
                assert 2005 <= day.year <= 2012 and self.row["AU"] and self.row["B"]
                self.data.append((day, "Dominica", gaps, self.row["AU"], self.row["B"], (name, n)))


def dominica(path):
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
    return sheet.data


def mediterranean(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
    ):
        raise SystemExit("Expected the original med.csv release")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        index = {key: j for j, key in enumerate(next(reader))}
        for row in reader:
            def value(key):
                return row[index[key]]

            n = int(value("nclicks"))
            day = date(*(int(value(k)) for k in ("year", "month", "day")))
            if not 3 <= n <= 10:
                continue
            intervals = [Fraction(value(f"ICI{i}")) * 10**9 for i in range(1, n)]
            assert all(v.denominator == 1 for v in intervals)
            if min(intervals) > 0:
                assert all(value(key) for key in ("loc", "grpvar", "file", "codatype"))
                yield (day, value("loc"), tuple(map(int, intervals)), value("grpvar"),
                       value("file"), (value("codatype"), n))


def draws(left, right):
    """Given two distinct left calls, count admissible right partners by rank."""
    if len(left) > len(right):
        right_wins, left_wins, clean, n = draws(right, left)
        return left_wins, right_wins, clean, n
    b = sorted(right)
    size = len(b)
    smaller = {u: bisect_left(b, u) for u in left}
    larger = {u: size - bisect_right(b, u) for u in left}
    unequal = {u: smaller[u] + larger[u] for u in left}
    win = lose = no_tie = total = 0
    for u, v in permutations(left, 2):
        # Remove choices of the same right call twice, counting equal-valued
        # calls at different indices separately.
        win += larger[u]*larger[v] - larger[max(u, v)]
        lose += smaller[u]*smaller[v] - smaller[min(u, v)]
        both = unequal[u] if u == v else unequal[u] + unequal[v] - size
        no_tie += unequal[u]*unequal[v] - both
        total += size * (size - 1)
    return win, lose, no_tie, total


def toy():
    for a in ([1, 1, 2], [2, 3], [1, 4, 4, 5]):
        for b in ([2, 2], [1, 3, 4], [1, 1, 2, 3]):
            direct = [(i < x and j < y, i > x and j > y, i != x and j != y, 1)
                      for i, j in permutations(a, 2) for x, y in permutations(b, 2)]
            assert draws(a, b) == tuple(map(sum, zip(*direct)))


def recount(data, guard):
    freq = Counter(row[:3] for row in data)
    library = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for day, area, gaps, group, rec, form in data:
        if freq[day, area, gaps] == 1:
            library[day, area, group][form][rec].append(sum(gaps))
    by_pair = defaultdict(list)
    for visit, labels in library.items():
        for x, y in combinations(labels, 2):
            if guard and x[1] == y[1]:
                continue
            recs = [r for r in labels[x] if r in labels[y]
                    and min(len(labels[x][r]), len(labels[y][r])) > 1]
            for a, b in combinations(sorted(recs), 2):
                l, r, s, n = draws(labels[x][a], labels[x][b])
                f, g, t, k = draws(labels[y][a], labels[y][b])
                # C + O counts all draws consistent within both forms.
                consistent = (l+r)*(f+g)
                effect = (l-r)*(f-g)
                c, o = (consistent+effect)//2, (consistent-effect)//2
                row = (c, o, n*k - s*t, s*t - consistent)
                assert min(row) >= 0 and sum(row) == n*k
                by_pair[visit, a, b].append((x, y, row))
    sizes = Counter(v[0] for v, _, _ in by_pair)
    allocations = sum(sum(row) for cases in by_pair.values() for x, y, row in cases)
    comparisons = sum(map(len, by_pair.values()))
    weights = [len(sizes), len(by_pair), comparisons, allocations]
    weighted = [[Fraction() for _ in range(4)] for _ in range(4)]
    terms = []
    for ((day, *_), a, b), cases in by_pair.items():
        for x, y, row in cases:
            den = sum(row)
            divisors = [den*len(cases)*sizes[day], den*len(cases), den, 1]
            for i, (count, divisor) in enumerate(zip(weights, divisors)):
                for j, value in enumerate(row):
                    weighted[i][j] += Fraction(value, divisor * count)
            e = Fraction(row[0]-row[1], divisors[0]*len(sizes))
            terms.append(((day, x), (day, y), float(e)))
    assert all(sum(panel) == 1 for panel in weighted)
    keys = sorted({key for x, y, _ in terms for key in (x, y)})
    generator = random.Random(1882)
    observed = float(weighted[0][0] - weighted[0][1])
    hits = 0
    for _ in range(9999):
        signs = {k: 2*generator.getrandbits(1)-1 for k in keys}
        null = sum(signs[i]*signs[j]*coef for i, j, coef in terms)
        if null + 1e-12 >= observed:
            hits += 1
    rounded = tuple(tuple(round(float(v), 10) for v in panel) for panel in weighted)
    return tuple(weights), rounded, (hits+1)/10000


# Published fingerprints. Rows are date, recording pair, comparison, allocation.
EXPECTED = [
    ((19, 76, 156, 525411269664), (
        (0.2261608984, 0.1485782330, 0.0197435201, 0.6055173485),
        (0.2480977986, 0.1758772037, 0.0216027192, 0.5544222786),
        (0.2437820167, 0.1847221677, 0.0179856689, 0.5535101466),
        (0.1551898137, 0.1127938173, 0.0315483737, 0.7004679953),
    ), 0.0767),
    ((17, 67, 130, 9631759680), (
        (0.2178452552, 0.1493152537, 0.0213618070, 0.6114776841),
        (0.2481769055, 0.1858806482, 0.0209634965, 0.5449789497),
        (0.2501070689, 0.1908743074, 0.0168222378, 0.5421963859),
        (0.1472495190, 0.1798661762, 0.0066825629, 0.6662017419),
    ), 0.0999),
    ((30, 106, 238, 171539304848), (
        (0.2114379764, 0.1805976929, 0.0011123171, 0.6068520136),
        (0.2129176187, 0.1523938329, 0.0043925052, 0.6302960433),
        (0.1837511334, 0.1532964606, 0.0044881621, 0.6584642438),
        (0.1375991243, 0.1146956481, 0.0119892344, 0.7357159933),
    ), 0.2848),
    ((21, 38, 104, 3472254336), (
        (0.2149094808, 0.2065481888, 0.0019307634, 0.5766115670),
        (0.1961314395, 0.1892324321, 0.0048715470, 0.6097645815),
        (0.1773250619, 0.1801994078, 0.0018991425, 0.6405763879),
        (0.2917294858, 0.0659680225, 0.0348386530, 0.6074638387),
    ), 0.4506),
]


if __name__ == "__main__":
    toy()
    for index, read in enumerate((dominica, mediterranean)):
        rows = list(read(Path(sys.argv[index+1])))
        for guard in (False, True):
            result = recount(rows, guard)
            print(read.__name__, "different counts" if guard else "all", result)
            if result != EXPECTED[index*2 + int(guard)]:
                raise ValueError("Coverage, probability or randomization mismatch")
    print("All checks passed")
