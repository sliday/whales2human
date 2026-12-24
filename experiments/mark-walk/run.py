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
            if t < 121 or t + 121 > len(audio):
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



def peak(x, t):
    p = x[t-120:t+121]
    if np.max(abs(p)) >= .999:
        return None
    z = abs(p - p.mean())
    i = int(z.argmax())
    if z[i] > 0:
        return i, z


R, N = 480, 4


def measure(x, t):
    pos = peak(x, t)
    if pos is None:
        return
    i, dev = pos
    if abs(i-120) > 90:
        return
    for j in range(i-1, i-31, -1):
        if dev[j] < dev[i]/2:
            return dev[i], np.array([i-120, j+1-120])*1e6/60000


def pairs(rows, good):
    groups = defaultdict(list)
    for i, row in enumerate(rows, 2):
        for k, t in enumerate(row, 1):
            if t in good:
                groups[len(row), k].append((t, i))
    for (_, k), candidates in groups.items():
        seq = sorted(candidates)
        for (t, i), (u, j) in zip(seq[::2], seq[1::2]):
            if 60000 <= u-t <= 3600000:
                ratio = 20*np.log10(good[u][0]/good[t][0])
                if abs(ratio) >= 6:
                    shift = good[u][1] - good[t][1]
                    yield (*(np.sign(ratio)*shift), *shift, i, j, k)


if __name__ == "__main__":
    main()
