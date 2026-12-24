"""Forecast five intervals at the first mark back. See plan.md."""
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import file_digest
from math import comb, isfinite, log, sqrt
from statistics import mean
from typing import NamedTuple

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
PAIRS = [
    ("sw14_119a", "sw14_119b", 1870.17, 33410, 31550),
    ("sw15_061b", "sw15_061c", 3833.84, 26770, 21830),
    ("sw15_078a", "sw15_078b", 1224.22, 35540, None),
    ("sw15_090a", "sw15_090b", 1449.72, None, 32450),
    ("sw18_140a", "sw18_140b", 2093.46, None, None),
    ("sw21_215a", "sw21_215b", 13570.05, None, None),
]


class Case(NamedTuple):
    tag: str  # B
    row: int  # data row, counting from 1
    x: tuple
    cue: float
    y: float

    @property
    def date(self):
        return self.tag[:-1]


def read(path):
    tags = {tag: {} for pair in PAIRS for tag in pair[:2]}
    with open(path, "rb") as f:
        if file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Check S429C version")
    with open(path) as f:
        next(f)
        for row, line in enumerate(f, 1):
            _, s, name, z = line.split()
            tag = name.strip('"')
            if tag in tags:
                tags[tag].setdefault(float(s), (float(z) if z != "NA" else float("nan"), row))
    return tags


def track(marks, limit, offset):
    return tuple(zip(*[(t + offset, *marks[t]) for t in sorted(marks)
                        if limit is None or t < limit]))


def pace(times, end):
    if end < 5:
        return None
    gaps = sorted(times[i] - times[i-1] for i in range(end-4, end+1))
    if .25 <= gaps[0] and gaps[-1] <= 1.5:
        return log(gaps[2])


def copies(a, b, strict, width=.004):
    delays = sorted(x-y for x in a for y in b if abs(x-y) <= 3)
    n = max(3 if strict else 4, -(-min(len(a), len(b)) // (10 if strict else 5)))
    return any(y-x <= width for x, y in zip(delays, delays[n-1:]))


def decision(A, B, i, strict):
    a, az, _ = A
    b, bz, _ = B
    p, t = b[i-1:i+1]
    b0, b1 = pace(b, i-6), pace(b, i-1)
    if None in (b0, b1):
        return "B"
    j, k = bisect_right(a, p)-1, bisect_right(a, t-2)-1
    if j < 10 or p-a[j] > 1.5 or t-2-a[k] > 1.5 or a[k-5] <= p:
        return "A extent"
    a0, a1, a2 = pace(a, j-5), pace(a, j), pace(a, k)
    if None in (a0, a1, a2):
        return "A pace"
    if not all(isfinite(d) and d >= 100 for d in (bz[i-1], bz[i], az[j], az[k])):
        return "depth"
    if copies(a[bisect_right(a, p-20):j+1], b[bisect_right(b, p-20):i], strict):
        return "prior copy"
    x = (b0, b1, log(t-p), bz[i], bz[i]-bz[i-1], a0, a1, az[k], az[k]-az[j])
    return x, a2-a1


def follow(a, b, i, strict):
    t = b[i]
    if i+5 >= len(b):
        return "short"
    target = pace(b, i+5)
    if target is None:
        return "irregular"
    if copies(*(v[bisect_left(v, t-3):bisect_right(v, t+10.5)] for v in (a,b)), strict):
        return "later copy"
    return target


def collect(tags, shift=0, strict=False):
    issued, cases, flow = {}, [], Counter()
    for left, right, delta, stop1, stop2 in PAIRS:
        l = track(tags[left], stop1, 0)
        r = track(tags[right], stop2, delta+shift)
        for tag, A, B in ((left,r,l), (right,l,r)):
            a, b = A[0], B[0]
            for i in range(1, len(b)):
                if not 6 <= b[i]-b[i-1] <= 60:
                    continue
                flow["breaks"] += 1
                result = decision(A, B, i, strict)
                if isinstance(result, str):
                    flow[result] += 1
                    continue
                prefix = tuple(v[:bisect_right(a,b[i])] for v in A)
                assert decision(prefix, tuple(v[:i+1] for v in B), i, strict) == result
                x, cue = result
                row = B[2][i]
                issued[tag,row] = result
                y = follow(a, b, i, strict)
                sign = "+" if cue > 0 else "<="
                if isinstance(y, str):
                    flow[sign+y] += 1
                else:
                    flow[sign+"scored"] += 1
                    cases.append(Case(tag, row, x, cue, y-x[1]))
    return issued, cases, dict(flow)


def fit(train, size):
    """Solve centered ridge normal equations by elimination."""
    def inputs(c):
        return (c.x + (c.cue,))[:size]

    cols = list(zip(*map(inputs, train)))
    avg = list(map(mean, cols))
    sd = [sqrt(mean((v-m)**2 for v in col)) or 1 for col,m in zip(cols,avg)]
    intercept = mean(c.y for c in train)

    def standard(c):
        return [(v-m)/s for v,m,s in zip(inputs(c),avg,sd)]

    def dot(u,v):
        return sum(x*y for x,y in zip(u,v))

    z = list(zip(*map(standard, train)))
    y = [c.y-intercept for c in train]
    matrix = [[dot(u,v) for v in z] + [dot(u,y)] for u in z]
    for i, row in enumerate(matrix):
        row[i] += 10
    for i, row in enumerate(matrix):
        scale = row[i]
        matrix[i] = [v/scale for v in row]
        for j, other in enumerate(matrix):
            if j != i:
                matrix[j] = [v-other[i]*w for v,w in zip(other,matrix[i])]
    weights = [row[-1] for row in matrix]
    return lambda c: intercept + dot(standard(c),weights)


def score(cases, detail=False):
    by_date = {}
    cues = defaultdict(list)
    for c in cases:
        cues[c.tag].append(c.cue)
    for day in sorted({c.date for c in cases}):
        train = [c for c in cases if c.date != day]
        own, shared, fitted = (fit(train, n) for n in (5,9,10))
        rows = []
        for c in cases:
            if c.date != day:
                continue
            e = shared(c)-c.y
            errors = (-c.y, own(c)-c.y, e, e+.1*c.cue, e+.1*(c.x[6]-c.x[5]), fitted(c)-c.y)
            others = cues[c.tag].copy()
            others.remove(c.cue)
            rotated = mean((e+.1*v)**2 for v in others or [c.cue])
            rows.append([v*v for v in errors] + [rotated, 2*e*c.cue, c.cue**2])
            if detail:
                # Preserve binary64 values for the per-return comparison.
                print("case", c.tag, c.row, c.cue, c.y, *errors)
        by_date[day] = (len(rows), list(map(mean, zip(*rows))))
    return by_date, list(map(mean, zip(*(loss for n, loss in by_date.values()))))


def fmt(values):
    return [f"{v:.9f}" for v in values]


def main(path, detail):
    tags = read(path)
    print("case B row cue y errors(persist B shared fixed earlier fitted)")
    print("losses: persist B shared fixed earlier fitted rotated linear quadratic")
    for shift, strict in [(0,False), (-1,False), (1,False), (0,True)]:
        issued, cases, flow = collect(tags, shift, strict)
        print("shift", shift, "strict", strict, "issued", len(issued), "scored", len(cases), flow)
        nominal = shift == 0 and not strict
        days, total = score(cases, detail and nominal)
        print("mean", *fmt(total))
        keys = {(c.tag,c.row) for c in cases}
        if not nominal:
            common = issued.keys() & original.keys()
            print("issued lost/new, changed inputs, scored lost/new",
                  len(original)-len(common), len(issued)-len(common),
                  sum(issued[k] != original[k] for k in common),
                  len(scored-keys), len(keys-scored))
            continue
        original, scored = issued, keys
        for day, (n, loss) in days.items():
            print(day, n, *fmt(loss))
        gains = [v[2]-v[3] for n,v in days.values() if v[2] != v[3]]
        wins, n = sum(g > 0 for g in gains), len(gains)
        print("wins", wins, n, "tail", sum(comb(n,k) for k in range(wins,n+1))/2**n)
        for day in days:
            _, loss = score([c for c in cases if c.date != day])
            print("omit", day, *fmt(loss[2:4]))


if __name__ == "__main__":
    main(sys.argv[1], "--cases" in sys.argv)
