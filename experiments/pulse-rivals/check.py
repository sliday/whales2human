"""Separate rational-time reconstruction. No imports from the primary scorer."""
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import xlrd
import numpy as np
import openpyxl
import soundfile as sf

HERE = Path(__file__).resolve().parents[1]


def digest(p, expected):
    if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
        raise ValueError(p.name)


def parsed(x):
    try:
        return Fraction(str(x))
    except ValueError:
        return None


def raw_rows(folder):
    rows = {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        if "S04/" not in line:
            continue
        sha, ref = line.split()
        path = folder / Path(ref).name
        digest(path, sha)
        table = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for j in range(1, table.nrows):
            cells = [z.value for z in table.row(j)]
            t = tuple(parsed(v) for v in cells[4:] if v != "")
            if not (2 <= len(t) <= 40 and parsed(cells[0]) == len(t) and None not in t
                    and tuple(sorted(set(t))) == t):
                print("invalid May count or times", path.stem, j+1, len(t))
                continue
            rows[path.stem, j+1] = parsed(cells[1]), t
    assert len({f for f, _ in rows}) == 27
    dup = set()
    for a, b in combinations(sorted(rows), 2):
        if a[0][:5] != b[0][:5] or a[0][:6] == b[0][:6]:
            continue
        u, v = rows[a][1], rows[b][1]
        if len(u) == len(v) and all(abs((u[k]-v[k])-(u[k-1]-v[k-1])) < Fraction(1, 500)
                                   for k in range(1, len(u))):
            dup.add(b)
    print("cross-tag pairs removed", len(dup))
    return rows, dup


def measure(x, mark, sign):
    center = round(mark*60000)
    if center < 630 or center+630 > len(x) or np.max(abs(x[center-630:center+630])) >= .999:
        return None
    ref = x[center-30:center+30]
    target = ref-ref.mean()
    vals = []
    for lag in range(121, 601):
        i = center+sign*lag
        w = x[i-30:i+30]
        vals.append(abs(sum(target*(w-w.mean()))))
    if max(vals) <= 0:
        return None
    return Fraction(vals.index(max(vals))+121, 60000)


def audio(folder):
    raw, dup = raw_rows(folder)
    hashes = {Path(n).stem: h for h, n in map(str.split, (HERE/"may-audio.sha256").read_text().splitlines())}
    labels = Counter()
    for f in sorted({k[0] for k in raw}):
        audio_file = folder / (f+".flac")
        digest(audio_file, hashes[f])
        x, hz = sf.read(audio_file)
        assert x.ndim == 1 and hz == 60000
        all_marks = sorted((t, key, role) for key, (role, ts) in raw.items() if key[0] == f for t in ts)
        for i, (a, row_a, lead) in enumerate(all_marks):
            if row_a in dup or lead not in (0, 1):
                continue
            for j in range(i+1, len(all_marks)):
                b, row_b, tail = all_marks[j]
                if b-a > Fraction(1, 100):
                    break
                if row_b in dup or tail != 1-lead or b-a <= Fraction(1, 500):
                    continue
                if any(a-Fraction(1,100) <= z[0] <= b+Fraction(1,100)
                       for k, z in enumerate(all_marks) if k not in (i, j)):
                    continue
                delays = [measure(x, stamp, d) for d in [1, -1] for stamp in (a, b)]
                if None in delays:
                    print("ineligible windows", f, row_a[1], row_b[1])
                    continue
                result = tuple(int(abs(u-(b-a)) <= Fraction(1,10000)) for u in delays)
                labels[result] += 1
                print(f, row_a[1], row_b[1], int(lead), "hit flags", result)
    print("paired totals", labels)
    assert labels == {(0,0,0,0): 5, (0,0,1,0): 1}


def catalog(path):
    digest(path, "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e")
    names = defaultdict(set)
    recordings = defaultdict(list)
    doc = openpyxl.load_workbook(path, data_only=True, read_only=True)
    for sheet in doc:
        for n, r in enumerate(sheet.values):
            if n == 0:
                continue
            key = r[3].strip()
            date = r[2].date()
            names[key].add((date, r[1], sheet.title))
            if date.year in (2022, 2023) and r[1] == "systematic recordings":
                t = parsed(r[4])
                if t is not None:
                    recordings[key].append(t)
    doc.close()
    gaps, used = [], set()
    total = 0
    for ident, seq in recordings.items():
        if len(names[ident]) != 1:
            continue
        used.add(next(iter(names[ident]))[0])
        total += len(seq)
        seq.sort()
        previous = seq[0]
        for t in seq[1:]:
            if t > previous:
                gaps.append(t-previous)
            previous = t
    print("systematic dates", len(used), "rows", total, "min ms", float(min(gaps)*1000))
    assert total == 65536 and len(used) == 34 and min(gaps) > Fraction(1, 100)


if __name__ == "__main__":
    audio(Path(sys.argv[1]))
    catalog(Path(sys.argv[2]))
