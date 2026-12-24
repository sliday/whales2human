"""Recount T-1822 backwards from each A and relax every time comparison."""

import sys
from hashlib import sha256
from itertools import product
from math import fsum, sqrt
from pathlib import Path

import soundfile
import xlrd


# Maximum stage reached by any prior B for this A. No return links.
def candidates(rows, a, samples, slack):
    start, end = rows[a][1][0], rows[a][1][-1]
    others = [(role, t[0], t[-1]) for j, (role, t) in rows.items() if j != a]
    prior = [
        p
        for p, (b, t) in rows.items()
        if b
        and len(t) == 5
        and t[0] < start + slack
        and end - 10000000 - slack <= t[-1] < end + slack
    ]
    if not prior:
        return "window", []
    remaining = []
    for p in prior:
        t = rows[p][1]
        if not any(
            not b
            and s > t[0] + slack
            and t[-1] + slack < u <= t[-1] + 10000000 - slack
            and u <= end - slack
            for b, s, u in others
        ):
            remaining.append(p)
    if not remaining:
        return "earlier/tied", []
    if 3 * (end + 250000 - slack) >= 50 * samples:
        return "edge", []
    possible = [
        p
        for p in remaining
        if not any(
            b and j != p and rows[p][1][0] + slack <= t[0] <= end + 250000 - slack
            for j, (b, t) in rows.items()
        )
    ]
    if not possible:
        return "B blocker", []
    if any(not b and start + slack <= s <= end + 250000 - slack for b, s, _ in others):
        return "A blocker", []
    return "issued", possible


def peaks(signal, times, shift):
    passes = clipped = 0
    for t in times:
        j = round(t * 60000) + shift
        if 1200 <= j < len(signal) - 60:
            top = max(map(abs, signal[j - 60 : j + 61]))
            rms = sqrt(fsum(x * x for x in signal[j - 1200 : j - 300]) / 900)
            passes += int(top > 0 and top >= 5 * rms)
            clipped += int(top >= 0.99)
    return passes, clipped


def equalize(rows, samples):
    # Synthetic endpoints only, outside the primary sample. Half µs is exact.
    trial = dict(rows)
    durations = []
    for i, delta in [(16, 657.5), (8, -657.5)]:
        role, original = rows[i]
        t = original.copy()
        t[0] += delta
        t[-1] -= delta
        assert t == sorted(set(t))
        assert (2 * (t[2] - t[0]) >= 3 * (t[4] - t[2])) == (i == 16)
        trial[i] = role, t
        durations.append(t[-1] - t[0])
    assert durations[0] == durations[1]
    for i in [16, 8]:
        assert (
            candidates(rows, i, samples, 0)
            == candidates(trial, i, samples, 0)
            == ("issued", [i - 1])
        )
    print("140a.3 synthetic tie with unchanged eligibility and classes", 16, 8)


def check(folder):
    pins = {}
    for file in ("inputs.sha256", "may-audio.sha256"):
        for line in (
            (Path(__file__).resolve().parents[1] / file).read_text().splitlines()
        ):
            if "S04/" in line:
                h, name = line.split()
                pins[name[4:]] = h
    for tag, numbers in [
        ("140b", [11, 12, 13, 14, 25]),
        ("143a", [1, 2, 3, 4, 5, 6, 7, 9]),
        ("140a", [2, 3, 15, 16]),
    ]:
        acoustic = []
        for n in numbers:
            stem = f"sw{tag}_Coda_{n}"
            book, flac = [folder / (stem + ext) for ext in (".xls", ".flac")]
            for f in (book, flac):
                if sha256(f.read_bytes()).hexdigest() != pins[f.name]:
                    raise ValueError(f.name)
            wave, rate = soundfile.read(flac)
            assert rate == 60000
            sheet = xlrd.open_workbook(str(book)).sheet_by_index(0)
            rows = {}
            for i in range(1, sheet.nrows):
                size = int(sheet.cell_value(i, 0))
                role = sheet.cell_value(i, 1)
                times = [sheet.cell_value(i, j) for j in range(4, 4 + size)]
                ticks = [round(x * 1e6) for x in times]
                assert (
                    role in [0, 1]
                    and len(set(ticks)) == size
                    and ticks == sorted(ticks)
                )
                rows[i + 1] = role, ticks
                if size == 5 and not role:
                    acoustic.append(
                        (*peaks(wave, times, 0), peaks(wave, times, 1800)[0])
                    )
                    if (tag, n, i + 1) in {
                        ("140a", 3, 16),
                        ("140a", 3, 8),
                        ("140b", 25, 49),
                    }:
                        print(stem, i + 1, "original peaks", acoustic[-1][0])
            if tag == "140a" and n == 3:
                equalize(rows, len(wave))
            ordinary, compressed = {}, {}
            for i, (b, t) in rows.items():
                if b or len(t) != 5:
                    continue
                left, right = t[2] - t[0], t[4] - t[2]
                m = 2 * left - 3 * right
                (compressed if m >= 0 else ordinary)[i] = left + right
                stage, exact = candidates(rows, i, len(wave), 0)
                _, loose = candidates(rows, i, len(wave), 2000)
                if exact or loose or (tag == "140b" and n == 25 and m < 0):
                    print(
                        stem,
                        i,
                        "C" if m >= 0 else "O",
                        stage,
                        exact,
                        loose,
                        "ambiguous" if abs(m) <= 10000 else "stable",
                    )
            inv = [
                (x, y)
                for x, y in product(compressed, ordinary)
                if compressed[x] < ordinary[y]
            ]
            if inv:
                print(
                    stem,
                    "inversions",
                    len(inv),
                    "C",
                    sorted({x for x, y in inv}),
                    "O",
                    sorted({y for x, y in inv}),
                )
        print(
            tag,
            "peaks/clipped/decoy",
            *map(sum, zip(*acoustic)),
            "all five",
            sum(x == 5 for x, _, _ in acoustic),
            sum(y == 5 for _, _, y in acoustic),
        )


if __name__ == "__main__":
    check(Path(sys.argv[1]))
