"""Recount clocks, alarms and B scores without importing the scorer."""

import math
import statistics
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd


def first_end(j, peaks, limit, veto=()):
    for k in range(j + 6, min(limit, j + 46)):
        if (
            k not in veto
            and abs(peaks[k] - peaks[j]) <= 12
            and peaks[k] - statistics.median(peaks[k - 100 : k]) > 12
        ):
            return k + 1
    return math.inf


def check(root, report):
    scores = defaultdict(dict)
    clocks, forecasts = {}, {}
    for line in report.read_text().splitlines():
        if line.startswith(("frame ", "clock ", "forecast ")):
            kind, name, index, *rest = line.split()
            key = name, int(index)
            if kind == "frame":
                scores[name][int(index)] = float(rest[0])
            elif kind == "clock":
                clocks[key] = rest
            else:
                forecasts[key] = list(map(float, rest))
    assert len(clocks) == len(forecasts) > 0
    for date in ("140", "143"):
        tally = Counter()
        changes = []
        for f in sorted({f for f, _ in clocks if f[2:5] == date}):
            table = xlrd.open_workbook(str(root / (f + ".xls"))).sheets()[0]
            marks = [[], []]
            for i in range(1, table.nrows):
                times = sorted(
                    100 * Fraction(x) for x in table.row_values(i, 4) if x != ""
                )
                marks[int(table.cell_value(i, 1))].append(times)
            pcm, _ = sf.read(root / (f + ".flac"), dtype="int16")
            n = len(pcm) // 600
            blocks = pcm[: n * 600].reshape(n, 600).astype(np.int32)
            maxima = np.max(abs(np.diff(blocks)), axis=1) / 32768
            peaks = [10 * math.log10(v * v + 1e-14) for v in maxima]
            events = sorted((j, first_end(j, peaks, n)) for j in scores[f])
            b = sorted(row[0] for row in marks[1])
            for t in range(300, n - 19, 20):
                last = max((x for x in b if x < t), default=-math.inf)
                if not 100 <= t - last <= 800:
                    continue
                a = [row for row in marks[0] if t - 80 <= row[0] < t - 20]
                targets = [x for x in b if t <= x < t + 20]
                candidates = [(j, end) for j, end in events if t - 80 <= j < t - 20]
                earliest = min((end for _, end in candidates), default=math.inf)
                ready = [j for j, _ in candidates if first_end(j, peaks, t) <= t]
                m, y, state, first, raw, confirmed = clocks.pop((f, t))
                assert (int(m), int(y), float(first)) == (
                    bool(a),
                    bool(targets),
                    earliest,
                )
                assert (float(raw) >= 0.01) == bool(candidates)
                assert (float(confirmed) >= 0.01) == bool(ready) == (earliest <= t)
                if ready:
                    assert max(scores[f][j] for j in ready) == float(confirmed)
                label = (
                    "ready"
                    if ready
                    else "late"
                    if math.isfinite(earliest)
                    else "failed"
                    if candidates
                    else "none"
                )
                assert label == state
                tally[label, bool(a), bool(targets)] += 1
                outcome, base, original, new = forecasts.pop((f, t))
                assert outcome == bool(targets)

                def loss(z, y=outcome):
                    return math.log1p(math.exp(z * (1 - 2 * y)))

                changes.append([loss(base) - loss(original), loss(base) - loss(new)])
                if targets and label == "late":
                    delta = earliest - targets[0]
                    for offset in (-3, 0):
                        start = int(targets[0]) + offset
                        veto = range(start, start + 3)
                        alternative = min(
                            first_end(j, peaks, n, veto) for j, _ in candidates
                        )
                        tally["survives", offset] += int(math.isfinite(alternative))
                    for shift in (-1, 0, 1):
                        tally[
                            "end minus shifted B",
                            shift,
                            int(delta > shift) - int(delta < shift),
                        ] += 1
                    print(
                        f,
                        t,
                        "ms after B",
                        round(float(delta) * 10, 3),
                        "B in frame",
                        0 < delta <= 1,
                        "A2 in frame",
                        any(earliest - 1 <= r[1] < earliest for r in a),
                    )
        print(date, len(changes), 1000 * np.mean(changes, axis=0), tally)
    assert not clocks and not forecasts


if __name__ == "__main__":
    check(Path(sys.argv[1]) / "S04", Path(sys.argv[2]))
