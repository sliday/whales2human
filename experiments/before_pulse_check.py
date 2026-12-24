"""Second implementation. Integer sample differences, row credit in half units."""

import re
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np
import soundfile
import xlrd
from scipy.io import wavfile


def recordings(remote, may):
    paths = sorted((remote / "Remote").glob("CETI*.xls"))
    assert len(paths) == 33
    start = last = -100
    prefix = ""
    for p in paths:
        num = int(re.search(r"-(\d+)", p.stem).group(1))
        if num - last > 5 or p.stem[:6] != prefix:
            start = num
        prefix = p.stem[:6]
        last = num
        yield "Remote", f"{prefix}-{start:03d}", p
    clips = "140a:2,3,15,16 140b:11,12,13,14,25 143a:1,2,3,4,5,6,7,9"
    for entry in clips.split():
        name, ids = entry.split(":")
        for i in ids.split(","):
            stem = f"sw{name}_Coda_{i}"
            yield name[:3], stem, may / "S04" / (stem + ".xls")


def measure(p, is_remote, symmetric=False):
    if is_remote:
        rate, samples = wavfile.read(p.with_suffix(".WAV"), mmap=True)
        assert samples.dtype == np.int16
        if samples.ndim == 1:
            samples = samples[:, None]
    else:
        samples, rate = soundfile.read(
            str(p.with_suffix(".flac")), dtype="int16", always_2d=True
        )
    assert rate % 1000 == 0
    ms = rate // 1000
    # Channel sums have the same ordering as means, without float scaling.
    table = xlrd.open_workbook(str(p)).sheet_by_index(0)
    for num, row in enumerate(table.get_rows(), 1):
        if not is_remote and num == 1:
            continue
        ticks = [
            round(float(cell.value) * rate)
            for cell in row[0 if is_remote else 4 :]
            if cell.value != ""
        ]
        if (
            len(ticks) < 2
            or ticks[0] >= ticks[1]
            or min(ticks) < 0
            or max(ticks) >= len(samples)
            or ticks[0] < rate
        ):
            continue
        first, second = ticks[:2]
        rail = 0
        amplitudes = []
        cut_levels = []
        for time in (first, second):
            mono = samples[time - rate : time].sum(axis=1, dtype=np.int64)
            change = abs(mono[1:] - mono[:-1])
            for older in (0, 500):
                low, high = time - (older + 500) * ms, time - (older + 20) * ms
                snippet = samples[low:high]
                rail |= int(snippet.min() <= -32736 or snippet.max() >= 32736)
                diffs = change[(500 - older) * ms : (980 - older) * ms - 1]
                amplitudes.append(int(diffs.max()))
                if time == second and not older:
                    right = np.arange(low + 1, high)
                    midpoint = round((first + second) / 2)
                    offset = 15 if symmetric else 10
                    for start in (first - 10 * ms, midpoint - offset * ms):
                        stop = start + 30 * ms
                        if low <= start and stop <= high:
                            ok = (right < start) | (right > stop)
                            if ok.any():
                                cut_levels.append(int(max(diffs[ok])))
        a, c, b, d = amplitudes

        def award(x, y):
            return 1 + (y > x) - (y < x)

        values = [
            award(a, b),
            award(c, d),
            2 * rail,
            2 * int(not 20 * ms < second - first <= 500 * ms),
        ]
        if len(cut_levels) == 2:
            values.extend(award(a, level) for level in cut_levels)
        yield num, tuple(values), amplitudes


def check(remote, may, path, symmetric=False):
    expected = {}
    for line in path.read_text().splitlines():
        if line.startswith("row "):
            _, panel, block, name, k, *values = line.split()
            expected[panel, block, name, int(k)] = tuple(
                int(2 * float(v)) for v in values
            )
    groups = defaultdict(list)
    for panel, block, p in recordings(remote, may):
        for number, values, peaks in measure(p, panel == "Remote", symmetric):
            assert expected.pop((panel, block, p.stem, number)) == values, (
                p,
                number,
                values,
            )
            groups[panel, block].append(values)
            if p.stem == "CETI22-027" and number <= 5:
                print(p.stem, number, peaks)
    assert not expected
    for name in ("Remote", "140", "143"):
        data = [v for (k, _), v in groups.items() if k == name]
        rows = [r for group in data for r in group]
        print(
            name,
            len(rows),
            "equal",
            *[mean(mean(row[i] for row in g) for g in data) / 2 for i in (0, 1)],
        )
        cuts = [r for r in rows if len(r) == 6]
        print("cuts", len(cuts), *[mean(row[i] for row in cuts) / 2 for i in (0, 4, 5)])


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:4]), symmetric="--symmetric-midpoint" in sys.argv[4:])
