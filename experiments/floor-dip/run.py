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
            if t < 3600 or t + 3600 > len(audio):
                continue
            if np.searchsorted(pool, t+R, "right") - np.searchsorted(pool, t-R) != 1:
                continue
            v = measure(audio, t)
            if v is not None:
                good[t] = v
        records = list(pairs(rows, good))
        print(name, "rows", len(rows), "marks", len(pool), "eligible_marks", len(good),
              "comparisons", len(records), "both_dips", sum(max(r[:2]) <= -1 for r in records))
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


R, N = 3600, 4


def measure(x, t):
    pos = peak(x, t)
    if pos is None:
        return
    i, dev = pos
    windows = np.stack([x[t+a:t+a+1200] for a in (-3600, -1800, 600)])
    s = np.fft.rfft((windows - windows.mean(1, keepdims=True))*np.hanning(1200))
    energy = np.array([np.sum(abs(s[:, a:b])**2, axis=1) for a, b in ((10, 40), (180, 280))])
    if np.all(energy > 0):
        return dev[i], np.diff(10*np.log10(energy), axis=1)


def pairs(rows, good):
    for i, row in enumerate(rows, 2):
        choices = [t for t in row if t in good]
        if not choices:
            continue
        hi = max(choices, key=lambda t: good[t][0])
        lo = min(choices, key=lambda t: good[t][0])
        if 20*np.log10(good[hi][0]/good[lo][0]) >= 6:
            delta = good[hi][1] - good[lo][1]
            yield (*delta[:, 1], *delta[:, 0], i, row.index(hi)+1, row.index(lo)+1)


if __name__ == "__main__":
    main()
