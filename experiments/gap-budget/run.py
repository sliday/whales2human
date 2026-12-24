"""Read all May cuts and worksheets before evaluating one within-recording contrast."""
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd


def inputs(folder):
    paths = defaultdict(dict)
    for fname in ("inputs.sha256", "may-audio.sha256"):
        for line in (Path(__file__).resolve().parents[1] / fname).read_text().splitlines():
            items = line.split()
            if len(items) == 2 and items[1].startswith("S04/"):
                p = folder / Path(items[1]).name
                if hashlib.sha256(p.read_bytes()).hexdigest() != items[0]:
                    raise ValueError(p.name)
                paths[p.stem][p.suffix] = p
    if len(paths) != 27:
        raise ValueError("incomplete file list")
    for name, files in sorted(paths.items()):
        audio, fs = sf.read(files[".flac"])
        assert fs == 60000 and audio.ndim == 1
        sheet = xlrd.open_workbook(str(files[".xls"])).sheet_by_index(0)
        rows = []
        for i in range(1, sheet.nrows):
            marks = [round(v*fs) for v in sheet.row_values(i)[4:] if v != ""]
            assert marks == sorted(marks)
            rows.append(marks)
        yield name, audio, rows


def main():
    results = defaultdict(list)
    for name, audio, rows in inputs(Path(sys.argv[1])):
        pool = np.sort(np.array([t for row in rows for t in row]))
        good = {}
        for t in pool:
            if t < 180 or t + 180 > len(audio):
                continue
            if np.searchsorted(pool, t+R, "right") - np.searchsorted(pool, t-R) != 1:
                continue
            v = measure(audio, t)
            if v is not None:
                good[t] = v
        records = list(pairs(rows, good))
        print(name, "rows", len(rows), "marks", len(pool), "eligible_marks", len(good),
              "comparisons", len(records), "primary_nonpositive", sum(r[0] <= 0 for r in records))
        if "--cases" in sys.argv:
            for row in records:
                print("case", name, *row)
        results[name[:5]].extend((name, record) for record in records)
    for day, items in sorted(results.items()):
        files = sorted({k for k, _ in items})
        v = np.array([r for _, r in items], dtype=float)
        print(day, "files", len(files), "pairs", len(items))
        if not items:
            continue
        print("medians", np.median(v[:, :N], axis=0))
        for cut in files:
            keep = [r[:N] for f, r in items if f != cut]
            if keep:
                print("omit", cut, np.median(keep, axis=0))
        for order in (0, 1):
            subset = v[v[:, 2] == order]
            print("long_first", order, len(subset), np.median(subset[:, :N], axis=0) if len(subset) else None)


R, N = 480, 2


def measure(x, t):
    w = x[t-180:t+180]
    e = np.sum((w-w.mean())**2)
    if e > 0 and np.max(abs(w)) < .999:
        return 10*np.log10(e)


def pairs(rows, good):
    for i, row in enumerate(rows, 2):
        eligible = [j for j in range(1, len(row)-2)
                    if 3000 <= row[j+1]-row[j] <= 36000 and row[j] in good and row[j+1] in good]
        best = None
        for a in eligible:
            for b in eligible:
                if b <= a+1:
                    continue
                da, db = row[a+1]-row[a], row[b+1]-row[b]
                ratio = max(da, db)/min(da, db)
                if ratio >= 1.25 and (best is None or ratio > best[0]):
                    best = ratio, a, b, da > db
        if best:
            _, a, b, first = best
            L, S = (a, b) if first else (b, a)
            start = good[row[L]] - good[row[S]]
            end = good[row[L+1]] - good[row[S+1]]
            yield (end-start, end, int(first), i, L+1, S+1)


if __name__ == "__main__":
    main()
