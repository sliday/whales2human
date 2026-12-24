"""Annotated cuts in the recorded May release. All clocks stay local."""
import hashlib
import statistics
import sys
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

import xlrd
import numpy as np
import openpyxl
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]


def number(z):
    try:
        v = Decimal(str(z).strip())
        return v if v.is_finite() else None
    except InvalidOperation:
        return None


def integer(z):
    v = number(z)
    return int(v) if v is not None and v == int(v) else None


def manifest(name):
    return {Path(f).name: sha for sha, f in map(str.split, (ROOT/name).read_text().splitlines())
            if f.startswith(("S04/", "S05/"))}


def verify(path, hashes):
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[path.name]:
        raise ValueError(path.name)


def may(folder):
    hashes = manifest("inputs.sha256")
    files = sorted(name for name in hashes if name.endswith(".xls"))
    assert len(files) == 27
    data = defaultdict(dict)
    earlier = defaultdict(list)
    duplicates = set()
    counts = Counter()
    for f in files:
        path = folder / f
        verify(path, hashes)
        stem = path.stem
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for index in range(1, sheet.nrows):
            cells = sheet.row_values(index)
            n, role = integer(cells[0]), integer(cells[1])
            times = [number(x) for x in cells[4:] if x != ""]
            counts["rows"] += 1
            if n != len(times) or not 2 <= n <= 40 or None in times:
                counts["structure"] += 1
                continue
            gaps = tuple(b-a for a, b in zip(times, times[1:]))
            if min(gaps) <= 0:
                counts["structure"] += 1
                continue
            prev = earlier[stem[:5], n]
            if any(tag != stem[:6] and max(abs(x-y) for x, y in zip(gaps, other)) < Decimal(".002")
                   for tag, other in prev):
                duplicates.add((stem, index+1))
            prev.append((stem[:6], gaps))
            data[stem][index+1] = (role, times)
            counts["unlabeled"] += role not in (0, 1)
    print("S04", counts, "later copies", sorted(duplicates))
    return data, duplicates


PIN = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"
MAX = Decimal(".010")
MIN = Decimal(".002")


def isolated(items, counts):
    seq = sorted(items)
    for k, (a, b) in enumerate(zip(seq, seq[1:])):
        delta = b[0]-a[0]
        if delta > MAX:
            continue
        if delta <= MIN:
            counts["too close"] += 1
            continue
        if (k and a[0]-seq[k-1][0] <= MAX) or (k+2 < len(seq) and seq[k+2][0]-b[0] <= MAX):
            counts["third"] += 1
            continue
        yield a, b, delta*1000


def match(a, b, gap):
    return (int(abs(a-gap) <= Decimal(".1")), int(abs(b-gap) <= Decimal(".1")))


def lags(x, stamp):
    t = round(stamp*60000)
    if t < 630 or t+630 > len(x) or max(abs(x[t-630:t+630])) >= .999:
        return
    template = x[t-30:t+30]
    if template.var() == 0:
        return
    offsets = np.arange(121, 601)
    w = np.lib.stride_tricks.sliding_window_view(x[t-630:t+630], 60)
    result = []
    for sign in (1, -1):
        shifted = w[600+sign*offsets]
        values = abs((shifted-shifted.mean(1, keepdims=True)) @ (template-template.mean()))
        if not values.max():
            return
        result.append(Decimal(int(offsets[values.argmax()]))/60)
    return result


def waveform(folder):
    data, copies = may(folder)
    files = manifest("may-audio.sha256")
    screen = Counter()
    by_day, by_role = defaultdict(list), defaultdict(list)
    for stem, rows in sorted(data.items()):
        p = folder / (stem+".flac")
        verify(p, files)
        x, rate = sf.read(p)
        assert rate == 60000 and x.ndim == 1
        marks = [(t, r, j, role) for r, (role, times) in rows.items() for j, t in enumerate(times, 1)]
        screen["marks"] += len(marks)
        for a, b, gap in isolated(marks, screen):
            if (stem, a[1]) in copies or (stem, b[1]) in copies or {a[3], b[3]} != {0, 1}:
                screen["label or duplicate"] += 1
                continue
            u, v = lags(x, a[0]), lags(x, b[0])
            if u is None or v is None:
                screen["invalid waveform"] += 1
                continue
            hits = [match(left, right, gap) for left, right in zip(u, v)]
            by_day[stem[:5]].append(hits)
            by_role[a[3]].append(hits)
            print("audio case", stem, a[1:], b[1:], hits)
    print("waveform screens", screen)
    tabulate(by_day, ["forward", "backward"])
    for label, items in sorted(by_role.items()):
        print("earlier Focal", label, [Counter(c) for c in zip(*items)])


def estimates(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("S120 hash")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    names = defaultdict(set)
    data = defaultdict(list)
    screen = Counter()
    for sheet in book:
        for j, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), 2):
            year, protocol, day, name, toa, *reading = row
            assert year == day.year
            name = name.strip()
            key = (sheet.title, day.date().isoformat(), protocol, name)
            names[name].add(key)
            if year in (2022, 2023) and protocol == "systematic recordings":
                screen["all"] += 1
                data[key].append((number(toa), j, reading))
    book.close()
    by_day, included = defaultdict(list), Counter()
    low = None
    for (sheet, day, protocol, name), rows in sorted(data.items()):
        if len(names[name]) != 1:
            screen["repeated name"] += len(rows)
            continue
        seq = sorted(r for r in rows if r[0] is not None)
        included[day] += len(seq)
        screen["recordings"] += 1
        screen["nonfinite"] += len(rows)-len(seq)
        for a, b in zip(seq, seq[1:]):
            if a[0] < b[0] and (low is None or b[0]-a[0] < low):
                low = b[0]-a[0]
        for a, b, gap in isolated(seq, screen):
            vals = [(number(x), number(y)) for x, y in zip(a[2], b[2])]
            assert len(vals) == 3
            if not all(x and x > 0 for pair in vals for x in pair):
                screen["missing IPI"] += 1
                continue
            hits = [match(v, w, gap) for v, w in vals]
            by_day[day].append(hits)
            if "--cases" in sys.argv:
                print("IPI case", sheet, day, a[1], b[1], hits)
    print("estimate screens", screen, "minimum ms", low*1000 if low is not None else None)
    print("all dates", len(included), sum(included.values()), sorted(included.items()))
    tabulate(by_day, ["phase", "cepstrum", "autocorrelation"])


def tabulate(by_day, titles):
    for j, title in enumerate(titles):
        diffs, total = [], Counter()
        for day, cases in sorted(by_day.items()):
            counts = Counter(v[j] for v in cases)
            diffs.append((counts[1, 0]-counts[0, 1])/len(cases))
            print(title, day, len(cases), counts, diffs[-1])
            total.update(counts)
        print(title, "all", sum(total.values()), total, "dates", len(diffs),
              "effect", statistics.mean(diffs) if diffs else None)
        if len(diffs) > 1:
            omit = [statistics.mean(diffs[:i]+diffs[i+1:]) for i in range(len(diffs))]
            print("deletion range", min(omit), max(omit))


if __name__ == "__main__":
    waveform(Path(sys.argv[1]))
    estimates(Path(sys.argv[2]))
