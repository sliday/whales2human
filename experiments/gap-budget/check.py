"""Second calculation from the same source files, without importing the scorer."""
import hashlib
import itertools
import math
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


R, M = 480, 180
expected = {"sw140": (131, [-.20645654, .56604808]), "sw143": (7, [.04827926, .26248534])}


def scores(rows, x, usable):
    energy = {}
    for t in usable:
        v = x[t-180:t+180]
        if max(abs(v)) < .999 and v.var() > 0:
            energy[t] = v.var()
    for row in rows:
        q = [(b-a, a, b) for a, b in zip(row[1:-2], row[2:-1]) if a in energy and b in energy and 3000 <= b-a <= 36000]
        choices = []
        for a, b in itertools.combinations(q, 2):
            short, long = sorted((a, b))
            if a[2] < b[1] and 4*long[0] >= 5*short[0]:
                choices.append((long[0]/short[0], long, short))
        if choices:
            _, long, short = max(choices, key=lambda r: r[0])
            after = energy[long[2]]/energy[short[2]]
            before = energy[long[1]]/energy[short[1]]
            yield 10*math.log10(after/before), 10*math.log10(after)


if __name__ == "__main__":
    check()
