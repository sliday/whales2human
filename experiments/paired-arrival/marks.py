"""Reconstruct the six published T-2126 windows without the forecasting code."""

import hashlib
from bisect import bisect_left, bisect_right
from decimal import Decimal
from itertools import pairwise
from math import isfinite
from statistics import linear_regression, pstdev

U = 1_000_000
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
CONTROL = ("sw19_248a", "sw19_248b")
# Tag A, its opening, tag B, its opening, microseconds to add to B, history window.
CASES = (
    ("sw15_061b", 2, "sw15_061c", 2, 3_833_840_000, False),
    ("sw15_061c", 6, "sw15_061b", 7, -3_833_840_000, False),
    ("sw15_090a", 2, "sw15_090b", 3, 1_449_720_000, False),
    ("sw15_091b", 3, "sw15_091a", 5, -2_011_470_000, False),
    ("sw18_140a", 8, "sw18_140b", 7, 2_093_460_000, False),
    ("sw03_253b", 2, "sw03_253c", 2, 1_781_360_000, True),
)


def verify(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong SHA-256 for {path.name}")


def read(path):
    verify(path, SHA)
    wanted = {tag for a, _, b, *_ in CASES for tag in (a, b)} | set(CONTROL)
    rows = {f'"{tag}"'.encode(): {} for tag in wanted}
    with path.open("rb") as stream:
        next(stream)
        for line in stream:
            _, t, key, z = line.split()
            if key in rows and b"NA" not in (t, z) and isfinite(float(t)) and isfinite(float(z)):
                rows[key].setdefault(round(Decimal(t.decode()) * U), float(z))
    return {tag: Track(tag, rows[f'"{tag}"'.encode()]) for tag in wanted}


class Track:
    def __init__(self, tag, depths):
        self.tag, self.z, self.t = tag, depths, sorted(depths)
        self.starts = [self.t[0]] + [y for x, y in pairwise(self.t) if y - x >= 300 * U]
        self.openings = [t for t in self.starts if self.qualifies(t)]

    def qualifies(self, start):
        marks = self.t[bisect_left(self.t, start) : bisect_right(self.t, start + 180 * U)]
        gaps = [y for x, y in pairwise(marks) if 200_000 <= y - x <= 3 * U]
        late = [y for y in marks if y > start + 120 * U]
        if len(gaps) < 30 or sum(y > start + 120 * U for y in gaps) < 10:
            return False
        return linear_regression([(y - start) / U for y in late], [self.z[y] for y in late]).slope >= 0.5

    def prefix(self, cutoff):
        return Track(self.tag, {t: self.z[t] for t in self.t if t <= cutoff})


def matches(a, b, start, onset, offset, history, delta=0):
    """Indices of matching six-mark windows up to B's decision, on the fixed clocks."""
    lo = bisect_left(a.t, start)
    hi = bisect_right(a.t, start + 180 * U)
    if history:
        lo = bisect_left(a.t, start + 600 * U)
        end = next((t for t in a.starts if t > start), start + 1200 * U)
        hi = bisect_left(a.t, min(start + 1200 * U, end))
    hits = set()
    stop = bisect_right(b.t, onset + 180 * U)
    for i in range(lo, hi - 5):
        gaps = [y - x for x, y in pairwise(a.t[i : i + 6])]
        if min(gaps) < 200_000 or max(gaps) > 3 * U or pstdev(gaps) <= 25_000:
            continue
        center = a.t[i] - offset + delta * U
        left = bisect_left(b.t, center - 2_500_000)
        right = min(stop - 5, bisect_right(b.t, center + 2_500_000))
        for j in range(left, right):
            if all(abs(b.t[j + k + 1] - b.t[j + k] - g) <= 2000 for k, g in enumerate(gaps)):
                hits.add((i, j))
    return hits


def runs(starts, n, step=None):
    """Join starts on the same index diagonal, measuring distance between starts."""
    step = n - 1 if step is None else step
    result = []
    previous = None
    for i, j in sorted(starts, key=lambda v: (v[0] - v[1], v[0])):
        seq = [(i + k, j + k) for k in range(n)]
        if previous and 0 < i - previous[0] == j - previous[1] <= step:
            result[-1].extend(seq[n - (i - previous[0]) :])
        else:
            result.append(seq)
        previous = i, j
    return sorted(result)
