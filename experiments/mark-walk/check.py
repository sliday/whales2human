"""Second calculation from the same source files, without importing the scorer."""
import hashlib
import itertools
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd


def corpus():
    root = Path(__file__).resolve().parents[1]
    entries = defaultdict(dict)
    for path in (root / "may-audio.sha256", root / "inputs.sha256"):
        for line in path.read_text().splitlines():
            if "  S04/" in line:
                sha, rel = line.split()
                f = Path(sys.argv[1], Path(rel).name)
                if hashlib.sha256(f.read_bytes()).hexdigest() != sha:
                    raise ValueError(rel)
                entries[f.stem][f.suffix] = f
    assert len(entries) == 27
    for ident, d in sorted(entries.items()):
        s = xlrd.open_workbook(str(d[".xls"])).sheet_by_index(0)
        x, hz = sf.read(d[".flac"], dtype="float64")
        assert hz == 60000 and x.ndim == 1
        rows = [[round(z.value*hz) for z in s.row(n)[4:] if z.value != ""] for n in range(1, s.nrows)]
        times = sorted(itertools.chain.from_iterable(rows))
        usable = set()
        for a, b, c in zip([-10000]+times, times, times[1:]+[len(x)+10000]):
            if min(c-b, b-a) > R and M <= b <= len(x)-M:
                usable.add(b)
        yield ident, rows, x, usable


def check():
    by_day = defaultdict(list)
    for name, rows, x, usable in corpus():
        recs = list(scores(rows, x, usable))
        print(name, len(recs), "first score below or equal zero", sum(r[0] <= 0 for r in recs))
        by_day[name[:5]].extend(recs)
    for day, rows in sorted(by_day.items()):
        score = [statistics.median(c) for c in zip(*rows)]
        print(day, len(rows), score)
        assert len(rows) == expected[day][0]
        np.testing.assert_allclose(score, expected[day][1], atol=1e-6)


def height(x, t):
    raw = x[t-120:t+121]
    if max(abs(raw)) >= .999:
        return
    v = abs(raw - np.average(raw))
    peak = max(v)
    if peak > 0:
        return peak, list(v).index(peak), v


R, M = 480, 121
expected = {"sw140": (320, [-8.333333, -16.666667, 0, 16.666667]),
            "sw143": (30, [0, -8.333333, -8.333333, 0])}


def scores(rows, x, usable):
    groups = defaultdict(list)
    for row in rows:
        for j, t in enumerate(row):
            if t not in usable or (p := height(x, t)) is None:
                continue
            amp, k, v = p
            if 30 <= k <= 210:
                below = [z for z in range(k-30, k) if v[z]*2 < amp]
                if below:
                    groups[j, len(row)].append((t, amp, k-120, below[-1]+1-120))
    for g in groups.values():
        it = iter(sorted(g))
        for a, b in zip(it, it):
            if 60000 <= b[0]-a[0] <= 3600000 and max(a[1], b[1]) >= 10**.3*min(a[1], b[1]):
                steps = [(b[z]-a[z])*50/3 for z in (2, 3)]
                yield [v if b[1] > a[1] else -v for v in steps] + steps


if __name__ == "__main__":
    check()
