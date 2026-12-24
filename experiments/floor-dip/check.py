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


R, M = 3600, 3600
expected = {"sw140": (55, [1.17155903, 2.12058274, -1.08887114, .72506431]),
            "sw143": (5, [.86186335, 8.21876382, .90273723, -3.98549629])}


def scores(rows, x, usable):
    w = .5 - .5*np.cos(2*np.pi*np.arange(1200)/1199)
    for row in rows:
        observed = []
        for t in row:
            if t not in usable or (p := height(x, t)) is None:
                continue
            e = []
            for k in (-60, -30, 10):
                y = x[t+60*k:t+60*(k+20)]
                f = abs(np.fft.fft((y-y.mean())*w))**2
                e.append([sum(f[10:40]), sum(f[180:280])])
            if np.min(e) > 0:
                observed.append((p[0], np.array(e)))
        if observed:
            a, first = max(observed, key=lambda q: q[0])
            b, other = min(observed, key=lambda q: q[0])
            if a >= b*10**.3:
                ratios = first/other
                yield list(10*np.log10(ratios[2]/ratios[1])) + list(10*np.log10(ratios[1]/ratios[0]))


if __name__ == "__main__":
    check()
