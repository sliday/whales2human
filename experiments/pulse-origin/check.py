"""Recount late targets from the j lists, sheet cells and ffmpeg's integer PCM."""

import math
import subprocess
import sys
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import median

import numpy as np
import xlrd


def read(stem):
    for suffix, manifest in [(".flac", "may-audio"), (".xls", "inputs")]:
        f = stem.with_suffix(suffix)
        sums = (
            Path(__file__).resolve().parents[1] / (manifest + ".sha256")
        ).read_text()
        assert sha256(f.read_bytes()).hexdigest() + "  S04/" + f.name in sums
    sheet = xlrd.open_workbook(str(stem) + ".xls").sheet_by_name("Sheet1")
    rows = [[], []]
    for i in range(1, sheet.nrows):
        rows[int(sheet.cell_value(i, 1))].append(
            sorted(
                Fraction(c.value) * 60000
                for c in sheet.row(i)[4:]
                if c.ctype == xlrd.XL_CELL_NUMBER
            )
        )
    audio = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(stem) + ".flac", "-f", "s16le", "-"]
    )
    return np.frombuffer(audio, dtype="<i2").astype(np.int64), rows


def power(step):
    return (step / 32768) ** 2 + 1e-14


def match(samples, peak, ts, before=False):
    """Before mode takes only the last millisecond strictly before each mark."""
    pattern = np.diff(samples[peak - 31 : peak + 30])
    assert len(pattern) == 60 and pattern.any()
    values = []
    for offset in (0, -360, -720) if before else (0, -360, 360):
        hits = []
        for mark in ts[1:]:
            p = peak + round(mark - ts[0]) + offset
            if before:
                end = math.ceil(mark) + offset
                d = np.diff(samples[end - 181 : end])
            else:
                d = np.diff(samples[p - 151 : p + 150])
            assert len(d) == (180 if before else 300)
            corr = np.correlate(d, pattern, "valid")
            squares = np.convolve(d * d, np.ones(60), "valid")
            squares[squares == 0] = np.inf
            hits.append(max(abs(corr) / np.sqrt((pattern @ pattern) * squares)))
        values.append(median(hits))
    return "/".join(f"{z:.3f}" for z in values) + (
        "*" if values[0] >= max(0.6, 0.1 + max(values[1:])) else ""
    )


def recount(samples, rows, t, js):
    a, b = rows
    target = min(ts for ts in b if 600 * t <= ts[0] < 600 * (t + 20))
    start = target[0]
    assert 60000 <= 600 * t - max(ts[0] for ts in b if ts[0] < 600 * t) <= 480000
    levels = {}
    for f in range(min(js) - 100, max(js) + 46):
        block = samples[600 * f : 600 * f + 600]
        levels[f] = power(max(abs(block[1:] - block[:-1])))
    factor = 10**1.2

    def accepts(j, k, p):
        base = sorted(levels[i] for i in range(k - 100, k))
        return (
            p > factor * math.sqrt(base[49] * base[50])
            and 1 / factor <= p / levels[j] <= factor
        )

    def scan(limit):
        for k in range(min(js) + 6, max(js) + 46):
            end = min(600 * k + 600, limit)
            if end <= 600 * k + 1:
                return None
            p = power(max(abs(np.diff(samples[600 * k : end]))))
            for j in js:
                if 6 <= k - j <= 45 and accepts(j, k, p):
                    return j, k
        return None

    j, k = scan(len(samples))
    assert k >= t
    peak = max(
        range(k * 600 + 1, k * 600 + 600),
        key=lambda i: abs(samples[i] - samples[i - 1]),
    )
    p = 0
    prefix = {}
    crossing = None
    for i in range(k * 600 + 1, k * 600 + 600):
        p = max(p, abs(samples[i] - samples[i - 1]))
        prefix[i] = accepts(j, k, power(p))
        if prefix[i] and crossing is None:
            crossing = i

    keeps = "".join(
        str(int(prefix.get(min(k * 600 + 599, math.ceil(start) + ms * 60 - 1), False)))
        for ms in [-10, -2, 0, 2, 10]
    )
    rescans = [int(scan(math.ceil(start) - shift) is not None) for shift in (120, 0)]
    a2 = [
        ts[1] - start
        for ts in a
        if len(ts) > 1 and 600 * (t - 80) <= ts[0] < 600 * (t - 20)
    ]
    print(
        t,
        "A1 in j",
        any(int(ts[0] // 600) == j for ts in a),
        "A2 ms",
        round(float(min(a2, key=abs) / 60), 3) if a2 else "-",
        "first ms",
        float((crossing - start) / 60),
        "A near",
        any(abs(crossing - m) <= 120 for ts in a for m in ts),
        "all prefixes",
        rescans,
        "rounded k",
        prefix.get(min(k * 600 + 599, round(start) - 1), False),
        "rounded any",
        scan(round(start)),
    )
    if rescans[1]:
        jj, kk = scan(math.ceil(start))
        step = 0
        for i in range(kk * 600 + 1, math.ceil(start)):
            step = max(step, abs(samples[i] - samples[i - 1]))
            if accepts(jj, kk, power(step)):
                print(
                    "rescanned",
                    kk,
                    "first ms",
                    float((i - start) / 60),
                    "before B recurrence",
                    match(samples, math.ceil(start) - 30, target, before=True),
                )
                break
    return [
        str(j),
        str(k),
        f"{float((peak - start) / 60):.3f}",
        keeps,
        match(samples, peak, target),
    ]


def main(root, report):
    previous = None
    checked = set()
    for line in report.read_text().splitlines():
        if line.startswith("late "):
            expected = line.split()
        if line.startswith("alarms "):
            _, name, t, *js = line.split()
            if name != previous:
                samples, rows = read(
                    root / "S04" / ("sw" + name.replace("_", "_Coda_"))
                )
                previous = name
            observed = recount(samples, rows, int(t), list(map(int, js)))
            assert expected[1] == t and observed == [
                expected[i] for i in (2, 3, 5, 6, 9)
            ], (expected, observed)
            checked.add((name, t))
    assert len(checked) == 12
    print("verified", len(checked))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
